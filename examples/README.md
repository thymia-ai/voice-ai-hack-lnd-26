# Examples

## Setup

```bash
# From repo root
pip install uv
uv sync

# Copy and fill in your API keys
cp .env.example .env
```

## Audio preparation

Most examples work with live microphone input. For Example 03 (file-based), prepare a WAV file:

```bash
# Convert any audio to 16kHz mono WAV
ffmpeg -i input.mp3 -ar 16000 -ac 1 -acodec pcm_s16le output.wav

# Or download from YouTube
./examples/prepare_audio.sh "https://youtube.com/watch?v=..."
```

## Structure

```
examples/
├── common/                          # Shared utilities
│   ├── audio.py                     # WAV loading, audio streaming
│   └── printing.py                  # Pretty-print helpers
├── 00_speechmatics_transcribe/      # Speechmatics medical STT
├── 01_sentinel_basics/              # Thymia Sentinel biomarkers
├── 02_combined_pipeline/            # Both running together
├── 03_clinical_voice_monitor/       # File-based clinical analysis
└── 04_custom_policy/                # Write your own policy logic
```

## Progression

Start with **00** to verify your Speechmatics key works, then **01** for your Thymia key. **02** combines them — this is the foundation for your hackathon project. **03** and **04** show more advanced patterns you can build on.
