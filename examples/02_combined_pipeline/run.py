"""Combined pipeline: Speechmatics medical STT + Thymia Sentinel biomarkers from live microphone."""

import asyncio
import os
import sys

import pyaudio
from dotenv import load_dotenv
from speechmatics.client import WebsocketClient
from speechmatics.models import AudioSettings, ServerMessageType, TranscriptionConfig
from thymia_sentinel import SentinelClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import print_policy_result, print_progress, print_transcript

load_dotenv()

SPEECHMATICS_KEY = os.environ["SPEECHMATICS_API_KEY"]
SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1


async def main():
    # --- Thymia Sentinel setup ---
    sentinel = SentinelClient(
        user_label="hackathon-patient",
        policies=["wellbeing-awareness"],
        biomarkers=["helios", "apollo", "psyche"],
        sample_rate=SAMPLE_RATE,
    )

    @sentinel.on_policy_result
    async def handle_policy(result):
        print_policy_result(result)

    @sentinel.on_progress
    async def handle_progress(progress):
        print_progress(progress)

    await sentinel.connect()
    print("Sentinel connected.\n")

    # --- Speechmatics setup ---
    sm_client = WebsocketClient(SPEECHMATICS_KEY)

    def on_partial(msg):
        text = msg["metadata"]["transcript"].strip()
        if text:
            print(f"  (partial): {text}", end="\r")

    def on_final(msg):
        text = msg["metadata"]["transcript"].strip()
        if text:
            speaker = msg["metadata"].get("speaker", "?")
            print_transcript(text, speaker=f"Speaker {speaker}", is_final=True)
            # Forward transcript to Sentinel for policy context
            asyncio.get_event_loop().create_task(
                sentinel.send_user_transcript(text, is_final=True)
            )

    sm_client.add_event_handler(ServerMessageType.AddPartialTranscript, on_partial)
    sm_client.add_event_handler(ServerMessageType.AddTranscript, on_final)

    sm_config = TranscriptionConfig(
        language="en",
        domain="medical",
        operating_point="enhanced",
        enable_partials=True,
        diarization="speaker",
        max_delay=2.0,
    )
    sm_audio = AudioSettings(sample_rate=SAMPLE_RATE, encoding="pcm_s16le")

    # --- Microphone setup ---
    pa = pyaudio.PyAudio()
    mic = pa.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=SAMPLE_RATE,
        input=True,
        frames_per_buffer=CHUNK_SIZE,
    )

    print("Listening... speak into your microphone (Ctrl+C to stop)")
    print("Transcripts from Speechmatics | Biomarkers from Sentinel\n")

    # Audio generator that feeds both Speechmatics and Sentinel
    def audio_generator():
        try:
            while True:
                data = mic.read(CHUNK_SIZE, exception_on_overflow=False)
                # Send same audio to Sentinel (non-blocking)
                asyncio.get_event_loop().create_task(sentinel.send_user_audio(data))
                yield data
        except KeyboardInterrupt:
            pass

    try:
        # Run Speechmatics (it blocks, consuming the audio generator)
        sm_client.run_synchronously(audio_generator(), sm_config, sm_audio)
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
