# Changelog

All notable changes to `Jarvis_Main` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and milestones map to Git branches/releases as the project evolves toward a web application.

## [Unreleased] - `feat/speech-recognition`

### Added
- **Push-to-talk WAV capture (`record_wav_ptt`):** Uses `sounddevice.InputStream` (mono, 16 kHz, PCM-16) triggered by pressing **Enter**, with trailing-silence detection, `Ctrl+C` early stop, and a `max_seconds` cap.
- **Silence trimming (`_trim_silence`):** Estimates the noise floor via RMS energy and strips leading/trailing silence before transcription.
- **In-memory STT fallback (`listen_wav_fallback`):** Encodes trimmed audio into `io.BytesIO` WAV bytes and transcribes via `SpeechRecognition` (`sr.AudioFile` -> `recognize_google()`), falling back to typed `input()` if speech isn't recognized.
- **Documentation:** Backfilled `README.md` and `CHANGELOG.md` covering Python 3.14 setup, `GEMINI_API_KEY` hygiene, audio fallback design, and session logging.

### Changed
- Standardized PowerShell session logging (`Start-JarvisLog` / `Stop-JarvisLog`) to auto-activate `jarvis_demo_new_env`, enforce `logs/` and `*.log` in `.gitignore`, and save timestamped transcripts locally.

### Notes
- `PyAudio` is intentionally omitted from `requirements.txt` on Windows Python 3.14 due to missing prebuilt `cp314` wheels and PortAudio build dependencies; `sounddevice` + `soundfile` covers local capture.

## [0.1.0] - Baseline (`main`) *(backfilled)*

### Added
- Working Gemini assistant baseline (`main.py`) using `google-genai` and `python-dotenv`.
- `.env.example` template and `.gitignore` rules to keep `GEMINI_API_KEY` out of Git history.
- Verified live API connectivity (`models.list()` / reasoning loop / `speak()`).
- Initial `requirements.txt` snapshot from `jarvis_demo_new_env` (Python 3.14).

### Fixed
- Corrected environment variable parsing (`GEMINI_KEY_API` -> `GEMINI_API_KEY`).
- Removed overly strict `AIza` prefix validation after confirming live authentication with the active `AQ.` token.
