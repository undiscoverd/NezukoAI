import sounddevice as sd
import numpy as np
import queue
import threading
from faster_whisper import WhisperModel
from Core.brain import Brain

AI_NAME = "Nezuko"
MODEL_NAME = "llama3:8b-instruct-q4_K_M"
WHISPER_MODEL = "tiny"
SAMPLE_RATE = 16000
WAKE_WORD = "nezuko"
COMMAND_DURATION = 4

brain = Brain(MODEL_NAME, AI_NAME)

print(f"\n{AI_NAME} is online.")
print("Say 'Nezuko' to activate voice mode.")
print("Type to chat manually.\n")

whisper_model = WhisperModel(
    WHISPER_MODEL,
    device="cpu",
    compute_type="int8"
)

audio_queue = queue.Queue()
listening_enabled = True


def audio_callback(indata, frames, time, status):
    if status:
        print(status)
    audio_queue.put(indata.copy())


def transcribe(audio):
    segments, _ = whisper_model.transcribe(audio)
    text = ""
    for segment in segments:
        text += segment.text
    return text.strip()


def record_command(duration):
    print("🎤 Listening for command...")
    audio = sd.rec(
        int(duration * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32"
    )
    sd.wait()
    return audio.flatten()


def voice_listener():
    global listening_enabled

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        callback=audio_callback
    ):
        while True:
            if not listening_enabled:
                continue

            data = audio_queue.get()
            audio = data.flatten()

            segments, _ = whisper_model.transcribe(audio)

            for segment in segments:
                text = segment.text.lower().strip()

                if WAKE_WORD in text:
                    print("\n👂 Wake word detected!")
                    listening_enabled = False

                    command_audio = record_command(COMMAND_DURATION)
                    user_input = transcribe(command_audio)

                    if user_input:
                        print(f"\nYou: {user_input}")
                        brain.ask(user_input)

                    listening_enabled = True


def chat_mode():
    global listening_enabled

    while True:
        user_input = input()

        if user_input.lower() == "voice":
            listening_enabled = True
            print("🎤 Voice mode active.")
            continue

        if user_input.lower() == "mute":
            listening_enabled = False
            print("🔇 Voice mode muted.")
            continue

        if user_input.lower() == "exit":
            print("Shutting down Nezuko...")
            break

        brain.ask(user_input)


voice_thread = threading.Thread(target=voice_listener)
voice_thread.daemon = True
voice_thread.start()

chat_mode()
