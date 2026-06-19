import os
import datetime
import pyttsx3
import sounddevice as sd
import numpy as np
from scipy.io import wavfile
import speech_recognition as sr
from google import genai
from google.genai import types

# ==========================================
# 1. CONFIGURATION & INITIALIZATION
# ==========================================
API_KEY_STRING = "AQ.Ab8RN6Lr8PwXTBpI3epUGtxZRI--s8XzpQfUvLkvlA51kAcCrQ"
os.environ["GEMINI_API_KEY"] = API_KEY_STRING

SYSTEM_PROMPT = "You are an advanced AI chatbot with math calculations and memory. Answer accurately, friendly, and concisely."

client = genai.Client()
config = types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, temperature=0.7)
chat_session = client.chats.create(model="gemini-2.5-flash", config=config)

LOG_FILE = "conversation_log.txt"
TEMP_AUDIO = "temp_input.wav"
CURRENT_VOICE_INDEX = 0 

# ==========================================
# 2. FILE LOGGING & AUDIO UTILITIES
# ==========================================

def log_conversation(speaker, text):
    try:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{timestamp}] {speaker}: {text}\n")
    except Exception as e:
        print(f"Log Error: {e}")

def get_available_voices():
    try:
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        engine.stop()
        return voices
    except:
        return []

def speak_text(text):
    global CURRENT_VOICE_INDEX
    try:
        fresh_engine = pyttsx3.init()
        voices = fresh_engine.getProperty('voices')
        if voices and CURRENT_VOICE_INDEX < len(voices):
            fresh_engine.setProperty('voice', voices[CURRENT_VOICE_INDEX].id)
        fresh_engine.setProperty('rate', 170)
        fresh_engine.say(text)
        fresh_engine.runAndWait()
        fresh_engine.stop()
        del fresh_engine
    except Exception as e:
        print(f"Audio Error: {e}")

def record_and_transcribe(duration=5, fs=44100):
    print("Listening... Speak now...")
    try:
        recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='int16')
        sd.wait() 
        wavfile.write(TEMP_AUDIO, fs, recording)
        
        recognizer = sr.Recognizer()
        with sr.AudioFile(TEMP_AUDIO) as source:
            audio_data = recognizer.record(source)
            try:
                return recognizer.recognize_google(audio_data)
            except:
                print("BOT: Could not understand audio.")
                return None
    except Exception as e:
        print(f"Mic Error: {e}")
        return None
    finally:
        if os.path.exists(TEMP_AUDIO):
            try:
                os.remove(TEMP_AUDIO)
            except:
                pass

# ==========================================
# 3. INTERACTIVE CONVERSATION INTERFACE
# ==========================================
def main():
    global CURRENT_VOICE_INDEX
    
    print("=== GEMINI MULTI-MODAL CHATBOT ===")
    print("Voice Output: ENABLED")
    print("Voice Input: ENABLED")
    print(f"Logging: ACTIVE -> {LOG_FILE}")
    print("==================================")
    
    system_voices = get_available_voices()
    print("Available Voices:")
    for idx, v in enumerate(system_voices):
        print(f" [{idx}] {v.name}")
        
    print("\nInstructions:")
    print(" Enter 'v' for Voice input")
    print(" Enter 't' for Text input")
    print(" Enter 'settings' to switch voice")
    print(" Enter 'exit' to quit")
    print("==================================\n")

    while True:
        print("-" * 40)
        mode = input("Choose Mode [t / v / settings / exit]: ").strip().lower()

        if mode == 'exit':
            print("BOT: Goodbye!")
            speak_text("Goodbye!")
            break

        if mode == 'settings':
            if not system_voices:
                print("No voices found.")
                continue
            try:
                sel = int(input("Enter voice index ID number: "))
                if 0 <= sel < len(system_voices):
                    CURRENT_VOICE_INDEX = sel
                    print(f"Voice changed to: {system_voices[sel].name}")
                else:
                    print("Invalid choice.")
            except:
                print("Invalid entry.")
            continue

        user_message = ""

        if mode == 't':
            user_message = input("Type prompt: ").strip()
            if not user_message:
                continue
            print(f"USER: {user_message}")

        elif mode == 'v':
            user_message = record_and_transcribe(duration=5)
            if not user_message:
                continue
            print(f"USER: {user_message}")
        else:
            print("Invalid mode.")
            continue

        if user_message.lower() in ['quit', 'exit', 'goodbye']:
            print("BOT: Goodbye!")
            speak_text("Goodbye!")
            break

        log_conversation("USER", user_message)
        print("Bot processing...")
        
        try:
            response = chat_session.send_message(user_message)
            bot_reply = response.text
        except Exception as e:
            bot_reply = f"System Error: {e}"

        print(f"\nBOT: {bot_reply}\n")
        log_conversation("BOT", bot_reply)
        speak_text(bot_reply)

if __name__ == "__main__":
    main()