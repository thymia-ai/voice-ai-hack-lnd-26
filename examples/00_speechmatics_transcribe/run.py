"""Real-time transcription from microphone using Speechmatics medical domain model."""

import os
import sys

import pyaudio
from dotenv import load_dotenv
from speechmatics.client import WebsocketClient
from speechmatics.models import (
    AudioSettings,
    ServerMessageType,
    TranscriptionConfig,
)

load_dotenv()

API_KEY = os.environ["SPEECHMATICS_API_KEY"]

# Audio capture settings
SAMPLE_RATE = 16000
CHUNK_SIZE = 1024
FORMAT = pyaudio.paInt16
CHANNELS = 1


def on_partial_transcript(msg):
    text = msg["metadata"]["transcript"].strip()
    if text:
        print(f"  (partial): {text}", end="\r")


def on_final_transcript(msg):
    text = msg["metadata"]["transcript"].strip()
    if text:
        speaker = msg["metadata"].get("speaker", "?")
        print(f"  [Speaker {speaker}]: {text}")


def main():
    # Speechmatics config — medical domain for clinical accuracy
    config = TranscriptionConfig(
        language="en",
        domain="medical",
        operating_point="enhanced",
        enable_partials=True,
        diarization="speaker",
        max_delay=2.0,
    )

    audio_settings = AudioSettings(
        sample_rate=SAMPLE_RATE,
        encoding="pcm_s16le",
    )

    client = WebsocketClient(API_KEY)
    client.add_event_handler(ServerMessageType.AddPartialTranscript, on_partial_transcript)
    client.add_event_handler(ServerMessageType.AddTranscript, on_final_transcript)

    # Set up microphone stream
    pa = pyaudio.PyAudio()
    stream = pa.open(
        format=FORMAT,
        channels=CHANNELS,
        rate=SAMPLE_RATE,
        input=True,
        frames_per_buffer=CHUNK_SIZE,
    )

    print("Listening... speak into your microphone (Ctrl+C to stop)\n")

    def audio_generator():
        try:
            while True:
                yield stream.read(CHUNK_SIZE, exception_on_overflow=False)
        except KeyboardInterrupt:
            pass

    try:
        client.run_synchronously(
            audio_generator(),
            config,
            audio_settings,
        )
    except KeyboardInterrupt:
        print("\n\nStopped.")
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()


if __name__ == "__main__":
    main()
