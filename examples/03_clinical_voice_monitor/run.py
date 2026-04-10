"""Clinical voice monitor: stream a recorded conversation and get wellbeing analysis with concordance."""

import asyncio
import os
import sys

from dotenv import load_dotenv
from speechmatics.client import WebsocketClient
from speechmatics.models import AudioSettings, ServerMessageType, TranscriptionConfig
from thymia_sentinel import SentinelClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import load_wav_pcm16, print_policy_result, print_progress, print_transcript, stream_audio_chunks

load_dotenv()

SPEECHMATICS_KEY = os.environ["SPEECHMATICS_API_KEY"]
SAMPLE_RATE = 16000


async def transcribe_with_speechmatics(audio_bytes: bytes) -> list[dict]:
    """Transcribe audio using Speechmatics and return timestamped segments."""
    transcripts = []

    sm_client = WebsocketClient(SPEECHMATICS_KEY)

    def on_final(msg):
        text = msg["metadata"]["transcript"].strip()
        if text:
            speaker = msg["metadata"].get("speaker", "?")
            start = msg["metadata"].get("start_time", 0)
            transcripts.append({"text": text, "speaker": speaker, "start": start})
            print_transcript(text, speaker=f"Speaker {speaker}")

    sm_client.add_event_handler(ServerMessageType.AddTranscript, on_final)

    config = TranscriptionConfig(
        language="en",
        domain="medical",
        operating_point="enhanced",
        diarization="speaker",
    )
    audio_settings = AudioSettings(sample_rate=SAMPLE_RATE, encoding="pcm_s16le")

    print("Step 1: Transcribing with Speechmatics medical model...\n")

    def audio_gen():
        chunk_size = SAMPLE_RATE * 2  # 1 second chunks
        for i in range(0, len(audio_bytes), chunk_size):
            yield audio_bytes[i : i + chunk_size]

    sm_client.run_synchronously(audio_gen(), config, audio_settings)

    return transcripts


async def analyze_with_sentinel(audio_bytes: bytes, transcripts: list[dict]):
    """Stream audio + transcripts through Sentinel for biomarker analysis."""
    results = []

    sentinel = SentinelClient(
        user_label="clinical-monitor-demo",
        policies=["wellbeing-awareness"],
        biomarkers=["helios", "apollo", "psyche"],
        sample_rate=SAMPLE_RATE,
    )

    @sentinel.on_policy_result
    async def handle_policy(result):
        results.append(result)
        print_policy_result(result)

    @sentinel.on_progress
    async def handle_progress(progress):
        print_progress(progress)

    await sentinel.connect()
    print("\nStep 2: Analyzing with Thymia Sentinel...\n")

    # Stream audio in real-time-paced chunks
    transcript_idx = 0
    elapsed = 0.0

    async for chunk in stream_audio_chunks(audio_bytes, chunk_duration_ms=100, realtime=True):
        await sentinel.send_user_audio(chunk)
        elapsed += 0.1

        # Send transcripts at their original timestamps
        while transcript_idx < len(transcripts) and transcripts[transcript_idx]["start"] <= elapsed:
            t = transcripts[transcript_idx]
            speaker = t["speaker"]
            if speaker == "0" or speaker == "S1":
                await sentinel.send_user_transcript(t["text"], is_final=True)
            else:
                await sentinel.send_agent_transcript(t["text"], is_final=True)
            transcript_idx += 1

    # Send any remaining transcripts
    for t in transcripts[transcript_idx:]:
        await sentinel.send_user_transcript(t["text"], is_final=True)

    # Wait a moment for final results
    await asyncio.sleep(2)
    await sentinel.close()

    return results


async def main():
    if len(sys.argv) < 2:
        print("Usage: python run.py <audio_file.wav>")
        print("\nPrepare audio: ffmpeg -i input.mp3 -ar 16000 -ac 1 audio.wav")
        sys.exit(1)

    audio_path = sys.argv[1]
    print(f"Loading audio: {audio_path}")
    audio_bytes = load_wav_pcm16(audio_path, target_sample_rate=SAMPLE_RATE)
    duration = len(audio_bytes) / (SAMPLE_RATE * 2)
    print(f"Duration: {duration:.1f}s\n")

    # Step 1: Transcribe
    transcripts = await transcribe_with_speechmatics(audio_bytes)

    # Step 2: Analyze
    results = await analyze_with_sentinel(audio_bytes, transcripts)

    # Summary
    print(f"\n{'=' * 60}")
    print(f"  SUMMARY")
    print(f"{'=' * 60}")
    print(f"  Transcription segments: {len(transcripts)}")
    print(f"  Policy evaluations: {len(results)}")
    for r in results:
        res = r.get("result", r)
        if "concordance_analysis" in res:
            ca = res["concordance_analysis"]
            print(f"  Concordance: {ca.get('scenario')} (agreement: {ca.get('agreement_level')})")
    print()


if __name__ == "__main__":
    asyncio.run(main())
