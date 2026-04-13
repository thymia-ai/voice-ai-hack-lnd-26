"""Custom policy: Patient Distress Screener using inline policy definition."""

import asyncio
import json
import os
import sys
from pathlib import Path

import pyaudio
from dotenv import load_dotenv
from thymia_sentinel import SentinelClient

load_dotenv()

SAMPLE_RATE = 16000
CHUNK_SIZE = 1024


def load_policy_prompt() -> str:
    prompt_path = Path(__file__).parent / "policy_prompt.txt"
    return prompt_path.read_text()


async def main():
    policy_prompt = load_policy_prompt()

    # Define a custom policy inline — no server-side setup needed
    custom_policy = {
        "policy_name": "patient_distress_screener",
        "executor": "custom_prompt",
        "config_json": {
            "prompt": policy_prompt,
            "trigger_turns": 1,
        }
    }

    sentinel = SentinelClient(
        user_label="hackathon-custom-policy",
        biomarkers=["helios", "apollo"],
        policies=[],
        custom_policies=[custom_policy],
        sample_rate=SAMPLE_RATE,
    )

    @sentinel.on_policy_result
    async def handle_result(result):
        print(f"\n{'=' * 60}")
        print("  PATIENT DISTRESS SCREENING RESULT")
        print(f"{'=' * 60}")
        try:
            r = result.get("result", result)
            if isinstance(r, str):
                r = json.loads(r)
            policy_results = r.get("response", {})
            print(f"  Distress Score: {policy_results.get('distress_score', '?')}/10")
            print(f"  Risk Level: {policy_results.get('risk_level', '?')}")
            print(f"  Primary Concerns: {', '.join(policy_results.get('primary_concerns', []))}")
            print(f"  Minimization Detected: {policy_results.get('symptom_minimization', False)}")
            print(f"  Clinical Notes: {policy_results.get('clinical_notes', '')}")
            print(f"  Suggested Follow-up: {policy_results.get('suggested_followup', '')}")
            print(f"  Rationale: {policy_results.get('rationale', '')}")
        except (json.JSONDecodeError, AttributeError):
            print(f"  Raw result: {result}")
        print()

    @sentinel.on_progress
    async def handle_progress(progress):
        biomarkers = progress.get("biomarkers", {})
        parts = []
        for name, info in biomarkers.items():
            speech = info.get("speech_seconds", 0)
            trigger = info.get("trigger_seconds", 0)
            pct = int(speech / trigger * 100) if trigger > 0 else 0
            parts.append(f"{name}: {pct}%")
        if parts:
            print(f"  Biomarker progress: {' | '.join(parts)}", end="\r")

    await sentinel.connect()
    print("Custom policy loaded: Patient Distress Screener")
    print("Speak into your microphone (Ctrl+C to stop)\n")

    pa = pyaudio.PyAudio()
    mic = pa.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=SAMPLE_RATE,
        input=True,
        frames_per_buffer=CHUNK_SIZE,
    )

    audio_seconds = 0
    turn = 0

    try:
        while True:
            data = await asyncio.to_thread(mic.read, CHUNK_SIZE, exception_on_overflow=False)
            await sentinel.send_user_audio(data)
            audio_seconds += CHUNK_SIZE / SAMPLE_RATE

            # Trigger evaluation every ~15 seconds
            if audio_seconds >= 15:
                turn += 1
                await sentinel.send_user_transcript(
                    f"[patient speaking, segment {turn}]", is_final=True
                )
                audio_seconds = 0

    except KeyboardInterrupt:
        print("\n\nStopping...")
    finally:
        mic.stop_stream()
        mic.close()
        pa.terminate()
        await sentinel.close()
        print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
