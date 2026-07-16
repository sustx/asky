# Asky

A local voice assistant that runs entirely on your machine — no cloud, no API keys.

You talk, it listens, thinks, and talks back.

## How it works

Four independent services communicate over RabbitMQ:

| Service | What it does |
|---|---|
| `asr.py` | Captures mic input, uses Silero VAD to detect speech, transcribes with MLX Whisper |
| `genny.py` | Receives transcription, generates a response with Llama 3.2 (via MLX) |
| `speaky.py` | Converts the response to speech with Kokoro TTS and plays it back |
| `loggy.py` | Logs everything to `requests.log` |

Built for Apple Silicon — everything runs on MLX.

## Requirements

- Apple Silicon Mac
- [uv](https://github.com/astral-sh/uv)
- RabbitMQ running locally

## Run

```bash
./run_asky.sh
```

This opens each service in its own Terminal window. Or run them individually:

```bash
cd src
uv run asr.py      # mic + speech recognition
uv run genny.py    # language model
uv run speaky.py   # text-to-speech
uv run loggy.py    # logger (optional)
```
