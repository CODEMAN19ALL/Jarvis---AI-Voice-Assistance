import os
import base64
import io
import sounddevice as sd
import soundfile as sf
from pathlib import Path
from dotenv import load_dotenv
from google import genai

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

while True:
    input("Press Enter and talk ")
    text = listen()
    print("You:", text)
    answer = think(text)
    print("Jarvis:", answer)
    speak(answer)