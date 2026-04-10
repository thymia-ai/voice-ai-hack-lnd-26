# Example 00 — Speechmatics Real-Time Transcription

Real-time speech-to-text from your microphone using Speechmatics, with the **medical domain model** enabled.

## What you'll learn

- Connect to Speechmatics real-time WebSocket API
- Enable the medical domain model for clinical terminology
- Handle partial and final transcripts
- Use speaker diarization

## Run

```bash
# From repo root
uv run examples/00_speechmatics_transcribe/run.py
```

Speak into your microphone. Press `Ctrl+C` to stop.

## Key config

```python
TranscriptionConfig(
    language="en",
    domain="medical",               # <-- activates medical vocabulary
    operating_point="enhanced",     # <-- highest accuracy mode
    enable_partials=True,
    diarization="speaker",          # <-- distinguish speakers
)
```

## Medical model highlights

- 93% accuracy on clinical audio
- 96% medical keyword recall (drug names, procedures, dosages)
- Distinguishes clinician vs patient vs family members
- Works with diverse accents and noisy environments
