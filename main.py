import os
import base64
import io
import numpy as np
import sounddevice as sd
import soundfile as sf
from pathlib import Path
from dotenv import load_dotenv
from google import genai
import speech_recognition as sr

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path = env_path, override = False)

if not (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")):
    raise RuntimeError(f"Missing GEMINI_API_KEY. Checked: {env_path}")

client  = genai.Client(
    http_options = {
        "api_version" : "v1beta"}
)
JARVIS = ("You are Jarvis, a dry British butler AI. "
          "Call me sir. Answer in two short sentences.")
last_id = None


def _record_wav_bytes(seconds: float = 5.0, sample_rate: int = 16000) -> bytes:
    """Record mono 16-bit WAV audio into memory using sounddevice."""
    print(f"Recording {seconds:.0f}s via sounddevice...")
    audio = sd.rec(int(seconds * sample_rate), samplerate=sample_rate, channels=1, dtype="int16")
    sd.wait()
    buf = io.BytesIO()
    sf.write(buf, audio, sample_rate, format="WAV", subtype="PCM_16")
    return buf.getvalue()
    # return buf.read()


def listen_with_sr(language: str = "en-US", fallback_seconds: float = 5.0) -> str | None:
    recognizer = sr.Recognizer()
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    audio_data = None
    try:
        with sr.Microphone() as source:
            print("Calibrating mic noise...")
            recognizer.adjust_for_ambient_noise(source, duration=0.6)
            print("Listening... speak now.")
            audio_data = recognizer.listen(source, timeout=5, phrase_time_limit=10)
    except (AttributeError, OSError, ModuleNotFoundError):
        wav_bytes = _record_wav_bytes(seconds=fallback_seconds)
        with sr.AudioFile(io.BytesIO(wav_bytes)) as source:
            audio_data = recognizer.record(source)
    except sr.WaitTimeoutError:
        print("No speech detected before timeout.")
        return None

    try:
        text = recognizer.recognize_google(audio_data, language=language)
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        print("Could not understand the audio.")
        return None
    except sr.RequestError as exc:
        print(f"Speech recognition request failed: {exc}")
        return None


def listen():
    audio = sd.rec(64000, samplerate = 16000, channels = 1)
    sd.wait()
    wav = io.BytesIO()
    sf.write(wav, audio, 16000, format = "WAV")
    data = base64.b64encode(wav.getvalue()).decode()
    r = client.interactions.create(
        model = "gemini-3.5-transcribe",
        input = [{
            "type" : "audio", 
            "data" : data,
            "mime_type" : "audio/wav"
            }]
    )
    return r.output_text

def think(text):
    global last_id
    r = client.interactions.create(
        model = "gemini-3.5-flash-lite", input = text,
        system_instruction  = JARVIS,
        previous_interaction_id = last_id
    )
    last_id = r.id
    return r.output_text

def speak(text):
    style = {
        "type" : "speech_metadata", 
        "style" : "calm, dry British butler"
        }
    r = client.interactions.create(
        model = "gemini-3.8-flash-tts",
        input = [{
            "type" : "text",
            "text" : text,
            "annotations" : [style]
            }],
        response_format = {"type" : "audio"},
        generation_config = {
            "speech_config" : [{"voice" : "Charon"}]
                             }
    )
    wav = base64.b64decode(r.output_audio.data)
    sound, rate = sf.read(io.BytesIO(wav))
    sd.play(sound, rate)
    sd.wait()

"""
while True:
    input("Press Enter and talk ")
    text = listen()
    print("You:", text)
    answer = think(text)
    print("Jarvis:", answer)
    speak(answer)"""

while True:
    user_text = listen_with_sr()
    if not user_text:
        user_text = input("Type a message (or 'exit' to quit): ").strip()

    if not user_text:
        continue
    if user_text.lower() in {"exit", "quit", "stop listening"}:
        break

    # Replace `ask_gemini` with whatever your existing Gemini/think function is named
    reply = think(user_text)
    print(f"Jarvis: {reply}")
    speak(reply)