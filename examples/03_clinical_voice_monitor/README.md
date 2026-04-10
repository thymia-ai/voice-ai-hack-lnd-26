# Example 03 — Clinical Voice Monitor

Real-time patient wellness monitoring with full concordance analysis. Simulates a clinical scenario using a pre-recorded audio file.

## What you'll learn

- Process a pre-recorded clinical conversation
- Use the `wellbeing-awareness` policy for clinical monitoring
- Interpret concordance analysis (detecting when words and voice don't match)
- Use Apollo biomarkers (PHQ-9 / GAD-7 aligned clinical indicators)

## Run

```bash
# First, prepare a test audio file (16kHz mono WAV)
# You can record one or convert an existing file:
ffmpeg -i input.mp3 -ar 16000 -ac 1 test_audio.wav

# Run the monitor
uv run examples/03_clinical_voice_monitor/run.py test_audio.wav
```

## Concordance analysis explained

Concordance compares **what** the patient says with **how** they sound:

| Scenario | Meaning |
|----------|---------|
| `concordance` | Words and voice biomarkers agree |
| `minimization` | Patient downplays distress ("I'm fine" but voice shows distress) |
| `amplification` | Patient expresses more distress verbally than voice indicates |
| `mood_not_discussed` | Not enough verbal context to compare |

**Mismatch severity**: `none` → `mild` → `moderate` → `severe`

This is clinically significant — research shows patients frequently minimize symptoms, and voice biomarkers can detect this.

## Alert levels

| Level | Meaning | Action |
|-------|---------|--------|
| 0 | No concern | Continue normally |
| 1 | Aware | Note for context |
| 2 | Supportive | Consider check-in |
| 3 | Mindful | Active attention needed |
