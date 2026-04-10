"""Clinical voice monitor: transcribe a recorded conversation then analyze with Sentinel."""

import asyncio
import os
import sys

from dotenv import load_dotenv
from speechmatics.rt import (
    AsyncClient,
    AudioEncoding,
    AudioFormat,
    OperatingPoint,
    ServerMessageType,
    SpeakerDiarizationConfig,
    TranscriptionConfig,
    TranscriptResult,
)
from thymia_sentinel import SentinelClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import load_wav_pcm16, print_policy_result, print_progress, print_transcript, stream_audio_chunks

load_dotenv()

SPEECHMATICS_KEY = os.environ["SPEECHMATICS_API_KEY"]
SAMPLE_RATE = 16000


async def transcribe_with_speechmatics(audio_bytes: bytes) -> list[dict]:
    """Transcribe audio using Speechmatics modern SDK and return timestamped segments."""
    transcripts = []

    audio_format = AudioFormat(
        encoding=AudioEncoding.PCM_S16LE,
        sample_rate=SAMPLE_RATE,
    )

    config = TranscriptionConfig(
        language="en",
        domain="medical",
        operating_point=OperatingPoint.ENHANCED,
        diarization="speaker",
        speaker_diarization_config=SpeakerDiarizationConfig(max_speakers=2),
    )

    print("Step 1: Transcribing with Speechmatics medical model...\n")

    async with AsyncClient(api_key=SPEECHMATICS_KEY) as client:

        @client.on(ServerMessageType.ADD_TRANSCRIPT)
        def on_final(message):
            result = TranscriptResult.from_message(message)
            text = result.metadata.transcript.strip()
            if text:
                start = result.metadata.start_time if hasattr(result.metadata, "start_time") else 0
                speaker = "S1"
                transcripts.append({"text": text, "speaker": speaker, "start": start})
                print_transcript(text, speaker=speaker, is_final=True)

        import io
        audio_stream = io.BytesIO(audio_bytes)
        await client.transcribe(
            audio_stream,
            transcription_config=config,
            audio_format=audio_format,
        )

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
            await sentinel.send_user_transcript(t["text"], is_final=True)
            transcript_idx += 1

    # Send any remaining transcripts
    for t in transcripts[transcript_idx:]:
        await sentinel.send_user_transcript(t["text"], is_final=True)

    # Wait for final results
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
