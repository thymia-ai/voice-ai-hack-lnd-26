"""Stream microphone audio to Thymia Sentinel and print biomarker results."""

import asyncio
import os
import sys

import pyaudio
from dotenv import load_dotenv
from thymia_sentinel import SentinelClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import print_policy_result, print_progress

load_dotenv()

SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1


async def main():
    sentinel = SentinelClient(
        user_label="hackathon-user",
        policies=["passthrough"],
        biomarkers=["helios", "psyche"],
        sample_rate=SAMPLE_RATE,
    )

    @sentinel.on_policy_result
    async def handle_policy(result):
        print_policy_result(result)

    @sentinel.on_progress
    async def handle_progress(progress):
        print_progress(progress)

    await sentinel.connect()
    print("Connected to Sentinel. Speak into your microphone (Ctrl+C to stop)\n")

    # Set up microphone
    pa = pyaudio.PyAudio()
    stream = pa.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=SAMPLE_RATE,
        input=True,
        frames_per_buffer=CHUNK_SIZE,
    )

    turn_counter = 0
    audio_seconds = 0

    try:
        while True:
            audio_data = await asyncio.to_thread(stream.read, CHUNK_SIZE, exception_on_overflow=False)
            await sentinel.send_user_audio(audio_data)

            audio_seconds += CHUNK_SIZE / SAMPLE_RATE

            # Send a transcript every ~10 seconds to trigger policy evaluation
            # In a real app, you'd send actual transcripts from your STT
            if audio_seconds >= 10:
                turn_counter += 1
                await sentinel.send_user_transcript(
                    f"[audio segment {turn_counter}]", is_final=True
                )
                audio_seconds = 0

    except KeyboardInterrupt:
        print("\n\nStopping...")
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()
        await sentinel.close()
        print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
