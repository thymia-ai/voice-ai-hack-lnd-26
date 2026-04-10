# Example 01 — Thymia Sentinel Basics

Stream audio to Thymia Sentinel and get real-time voice biomarker scores.

## What you'll learn

- Connect to Sentinel via WebSocket
- Stream audio and send transcripts
- Receive biomarker progress updates
- Handle policy results with the `passthrough` policy (raw biomarker values)

## Run

```bash
# From repo root — streams from microphone
uv run examples/01_sentinel_basics/run.py
```

## How Sentinel works

Sentinel is a **sidecar monitor** — it runs alongside your voice app and receives a copy of audio + transcripts. It extracts biomarkers from the audio signal and evaluates policies that combine biomarkers with conversation context.

```
Your app streams audio → Sentinel → Biomarker scores + Policy alerts
```

Two things are required:
1. **Audio** (PCM16, 16kHz mono) — for acoustic biomarker extraction
2. **Transcripts** — for semantic context in policy evaluation

Policies evaluate every N conversation **turns** (a turn = a final transcript).

## Biomarker models

| Model | What it measures | Update frequency |
|-------|-----------------|------------------|
| **Helios** | Stress, distress, burnout, fatigue, low self-esteem | ~30s of speech |
| **Apollo** | Depression + anxiety indicators (PHQ-9/GAD-7 aligned) | ~30s of speech |
| **Psyche** | Real-time emotions (happy, sad, angry, fearful...) | ~5s |
