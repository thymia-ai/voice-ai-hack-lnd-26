# Example 04 — Custom Policy

Define your own clinical evaluation logic without any server-side setup. Custom policies use your prompt against biomarker scores and transcripts each evaluation cycle.

## What you'll learn

- Define a custom policy inline (no server-side configuration needed)
- Write an evaluation prompt that combines biomarkers + transcript context
- Build a patient distress screening tool

## Run

```bash
# From repo root
uv run examples/04_custom_policy/run.py
```

## How custom policies work

Instead of using a pre-built policy like `wellbeing-awareness`, you define your own evaluation logic as an LLM prompt. Sentinel runs this prompt against:

1. **Biomarker scores** (numeric values from Helios, Apollo, Psyche)
2. **Conversation transcript** (what was said)

Every evaluation cycle, your prompt is executed and the result is returned to your callback.

## The example policy

This example implements a **Patient Distress Screener** that:

- Scores patient distress on a 0-10 scale using Helios + Apollo biomarkers
- Identifies primary concern areas (depression, anxiety, fatigue, stress)
- Detects if the patient is minimizing symptoms
- Suggests follow-up questions for the clinician

You can modify `policy_prompt.txt` to build any clinical evaluation you want.
