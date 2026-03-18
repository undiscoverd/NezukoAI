class ConversationManager:
    def __init__(self, brain, memory):
        self.brain = brain
        self.memory = memory

    def handle(self, user_input):
        recent_memory = self.memory.retrieve_recent()
        context = "\n".join(
            [f"User: {u}\nAI: {r}" for u, r in recent_memory]
        )

        response = self.brain.think(user_input, context)

        self.memory.store(user_input, response)

        return response
