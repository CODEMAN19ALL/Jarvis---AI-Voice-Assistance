# Jarvis_Main

Voice-enabled Gemini assistant baseline (`Jarvis_Demo` workspace) built as a stepping stone toward a modular web application.

## Project Status & Architecture

- **Baseline (`main`):** Loads `GEMINI_API_KEY` via `python-dotenv`, initializes `google-genai`, runs the core assistant loop, and speaks responses.
- **Current branch (`feat/speech-recognition`):** Adds push-to-talk audio capture (`record_wav_ptt`), silence trimming (`_trim_silence`), and `SpeechRecognition` (`sr.AudioFile`) transcription via an in-memory `sounddevice` WAV fallback.
- **Web-app direction:** Keep microphone/speaker I/O isolated from Gemini reasoning and transcription helpers so a future backend (e.g., FastAPI/Flask) can reuse the core logic without `input()` or local `sd.InputStream` calls.

## Workspace Layout

```text
C:\Users\uwaom\Desktop\Jarvis_Demo\
├── Jarvis_Demo_New_Virtual_Env\
│   └── jarvis_demo_new_env\       # Python 3.14 virtual environment
└── Jarvis_Main\
    ├── .env                       # Local secrets (gitignored, never commit)
    ├── .env.example               # Template for required environment variables
    ├── .gitignore                 # Ignores .env, logs/, *.log, venv artifacts
    ├── main.py                    # Assistant entry point and voice loop
    ├── requirements.txt           # Snapshot of installed dependencies
    └── logs\                      # Local PowerShell transcripts (gitignored)
```

## Python 3.14 Environment Setup

1. Navigate to the repository:
   ```powershell
   cd C:\Users\uwaom\Desktop\Jarvis_Demo\Jarvis_Main
   ```
2. Activate the virtual environment:
   ```powershell
   & "C:\Users\uwaom\Desktop\Jarvis_Demo\Jarvis_Demo_New_Virtual_Env\jarvis_demo_new_env\Scripts\Activate.ps1"
   python --version
   ```
3. Install dependencies from `requirements.txt` if setting up a fresh clone:
   ```powershell
   python -m pip install -r requirements.txt
   ```

## Credentials (`GEMINI_API_KEY`)

1. Copy `.env.example` to `.env` (or write `.env` locally without committing it):
   ```powershell
   if (-not (Test-Path .env)) { Copy-Item .env.example .env }
   ```
2. Set `GEMINI_API_KEY` in `.env` (do not wrap in extra labels or commit the file).
3. Verify `.env` is ignored before any commit:
   ```powershell
   git status --ignored
   ```

## Audio Capture & `sounddevice` WAV Fallback

`PyAudio` is intentionally **not** required in `requirements.txt` for this Python 3.14 Windows setup because prebuilt wheels/PortAudio headers can fail to install cleanly on `cp314`.

Instead, `listen_wav_fallback()` uses:
1. **Push-to-talk start:** Press **Enter** to begin capturing mono 16 kHz PCM-16 audio via `sounddevice.InputStream` (with `Ctrl+C` to stop early or a `max_seconds` cap).
2. **Silence trimming:** `_trim_silence()` removes leading/trailing low-energy frames using RMS energy and noise-floor estimation.
3. **Transcription:** Writes trimmed WAV bytes to an in-memory `io.BytesIO` buffer and passes them to `speech_recognition.AudioFile` -> `recognize_google()`.
4. **Safe fallback:** Drops back to typed `input()` if no speech is captured or transcription fails.

## PowerShell Session Logging

Your PowerShell `$PROFILE` defines `Start-JarvisLog` and `Stop-JarvisLog` to persist commands, outputs, and tracebacks locally under `logs/` (excluded from Git via `logs/` and `*.log` in `.gitignore`):

```powershell
# Start: cds to Jarvis_Main, activates jarvis_demo_new_env, verifies .gitignore, starts transcript
Start-JarvisLog

# Run the assistant
python main.py

# Stop: ends transcript and prints the saved log path
Stop-JarvisLog
```

If PowerShell blocks profile execution on a new machine:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

## Git Workflow

```powershell
git status
git add README.md main.py
git commit -m "docs: add README and wire sounddevice WAV speech recognition"
git push -u origin feat/speech-recognition
```
