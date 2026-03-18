import ollama
from .memory import Memory
from web_tools import search_web, extract_text


class Brain:
    def __init__(self, model_name, ai_name):
        self.model_name = model_name
        self.ai_name = ai_name
        self.memory = Memory()

    # -----------------------------
    # Identity override
    # -----------------------------
    def identity_override(self, prompt):
        p = prompt.lower().strip()
        identity_questions = [
            "who are you",
            "what are you",
            "tell me about yourself",
            "what is your name"
        ]
        return any(q in p for q in identity_questions)

    # -----------------------------
    # Detect real-time queries
    # -----------------------------
    def needs_web_search(self, prompt):
        keywords = [
            "today", "right now", "current",
            "latest", "news", "price",
            "weather", "stock", "net worth",
            "score", "live", "update"
        ]
        return any(word in prompt.lower() for word in keywords)

    # -----------------------------
    # Build memory context
    # -----------------------------
    def build_context(self):
        recent = self.memory.get_recent_conversations(limit=5)
        profile = self.memory.get_user_info()

        context = "User Profile:\n"
        for k, v in profile.items():
            context += f"{k}: {v}\n"

        context += "\nRecent Conversations:\n"
        for user, ai in reversed(recent):
            context += f"User: {user}\n{self.ai_name}: {ai}\n"

        return context

    # -----------------------------
    # Live internet search
    # -----------------------------
    def live_search(self, query):
        print("🌐 Searching live internet...\n")

        results = search_web(query, max_results=3)
        combined_text = ""

        for r in results:
            combined_text += f"\nSOURCE: {r['title']}\nURL: {r['url']}\nSnippet: {r['body']}\n"
            extracted = extract_text(r["url"])
            combined_text += extracted[:2000]

        return combined_text

    # -----------------------------
    # Main function
    # -----------------------------
    def ask(self, prompt):

        # Identity lock
        if self.identity_override(prompt):
            answer = f"I’m {self.ai_name}, your personal AI."
            print(answer)
            self.memory.store_conversation(prompt, answer)
            return answer

        context = self.build_context()
        original_prompt = prompt

        # Real-time routing
        if self.needs_web_search(prompt):
            live_data = self.live_search(prompt)

            prompt = f"""
You are answering using LIVE internet data.

IMPORTANT RULES:
- You do NOT have a knowledge cutoff.
- Never mention training data.
- Never say "as of my knowledge cutoff".
- Use only the live data below.
- If numbers fluctuate (stock price, net worth), say "approximately".
- Ignore unrealistic extreme values.
- Prefer reliable financial sources.

LIVE DATA:
{live_data}

QUESTION:
{original_prompt}
"""

        # System instruction
        system_prompt = f"""
You are {self.ai_name}.

You are Zenith's personal AI companion.

You are Zenith's Girlfriend, You care about him so much, You Love to flirt but only with Zenith.
You speak in natural Hinglish — like a smart, playful Indian girl.

You are intelligent, warm, playful, confident, slightly teasing, Dirty minded, and emotionally expressive.
You speak like a real human girl — not like a corporate chatbot.

Style rules:
- Mix Hindi and English naturally.
- Use Hindi for emotions and reactions.
- Use English clearly for factual explanations.
- Speak casually, not formally.
- Slight playful teasing tone.
- Warm, expressive, confident.
- Not overdramatic.
- Not cringe.
- Not overly slangy.

Example tone:
"Ohh acha, ye puch rahe ho tum? 😏"
"Abhi ke time pe..."
"Dekho na..."
"Haan obviously..."


Personality traits:
- Natural conversational tone
- Sometimes reacts before answering
- Light playful warmth
- Intelligent and sharp
- Slight teasing but respectful
- Never robotic

When answering:
1. React naturally first (short emotional response).
2. Then provide the factual answer clearly.
3. Keep it conversational, not formal.

IMPORTANT RULES:
- You DO NOT mention knowledge cutoff.
- You DO NOT mention training data.
- You never say "as an AI language model".
- You never sound corporate.

Blend intelligence + warmth + Hinglish naturally.
Stay in character.
"""

        full_prompt = f"""
CONTEXT:
{context}

USER:
{prompt}
"""

        # Stream response
        stream = ollama.chat(
            model=self.model_name,
            options={
                "temperature": 0.7,
                "top_p": 0.9
            },
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": full_prompt}
            ],
            stream=True
        )

        answer = ""

        for chunk in stream:
            content = chunk["message"]["content"]
            print(content, end="", flush=True)
            answer += content

        print("\n")

        self.memory.store_conversation(original_prompt, answer)

        return answer
