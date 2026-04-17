# Example 02 — Combined Pipeline: Speechmatics + Thymia Sentinel

The main event: **Speechmatics medical STT** and **Thymia Sentinel biomarkers** running together on live microphone input.

## What you'll learn

- Run Speechmatics real-time transcription and Thymia Sentinel in parallel
- Use Speechmatics's Voice SDK for voice activity detection (VAD) and turn endpointing
- Feed Speechmatics transcripts into Sentinel for policy evaluation
- Get both accurate medical transcription AND voice biomarker analysis

## Run

```bash
# From repo root
uv run examples/02_combined_pipeline/run.py
```

## Architecture

```
Microphone audio
    ├──→ Speechmatics (medical STT) → transcripts
    │                                      │
    └──→ Thymia Sentinel ←────────────────┘
              │
              ↓
         Policy results (biomarkers + concordance + alerts)
```

Both services receive the same audio stream. Speechmatics transcripts are forwarded to Sentinel so its policies have conversation context alongside voice biomarkers.

## Why this matters

- Speechmatics tells you **what** the patient said (with clinical accuracy)
- Sentinel tells you **how** they said it (stress, distress, depression indicators)
- Concordance analysis detects when these **don't match** — e.g., patient says "I'm fine" but voice shows high distress

This is the foundation for most Track 1 project ideas.
