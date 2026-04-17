"""Real-time transcription from microphone using Speechmatics medical domain model (modern SDK)."""

import asyncio
import os

import pyaudio
from dotenv import load_dotenv
from speechmatics.rt import (
    AsyncClient,
    AudioEncoding,
    AudioFormat,
    ConversationConfig,
    OperatingPoint,
    ServerMessageType,
    SpeakerDiarizationConfig,
    TranscriptionConfig,
    TranscriptResult,
)

load_dotenv()

API_KEY = os.environ["SPEECHMATICS_API_KEY"]

SAMPLE_RATE = 16000
CHUNK_SIZE = 4096
FORMAT = pyaudio.paInt16
CHANNELS = 1


async def main():
    audio_format = AudioFormat(
        encoding=AudioEncoding.PCM_S16LE,
        chunk_size=CHUNK_SIZE,
        sample_rate=SAMPLE_RATE,
    )

    # Medical domain config for clinical accuracy
    transcription_config = TranscriptionConfig(
        language="en",
        domain="medical",
        operating_point=OperatingPoint.ENHANCED,
        enable_partials=True,
        diarization="speaker",
        speaker_diarization_config=SpeakerDiarizationConfig(
            speaker_sensitivity=0.7,
        ),
        conversation_config=ConversationConfig(end_of_utterance_silence_trigger=0.7),
        max_delay=2.0,
    )

    async with AsyncClient(api_key=API_KEY) as client:

        @client.on(ServerMessageType.ADD_PARTIAL_TRANSCRIPT)
        def on_partial(message):
            result = TranscriptResult.from_message(message)
            text = result.metadata.transcript.strip()
            if text:
                print(f"  (partial): {text}", end="\r")

        @client.on(ServerMessageType.ADD_TRANSCRIPT)
        def on_final(message):
            result = TranscriptResult.from_message(message)
            text = result.metadata.transcript.strip()
            if text:
                print(f"  [final]: {text}")

        @client.on(ServerMessageType.END_OF_UTTERANCE)
        def on_eou(message):
            print("  --- end of utterance ---")

        await client.start_session(
            transcription_config=transcription_config,
            audio_format=audio_format,
        )

        # Set up microphone
        pa = pyaudio.PyAudio()
        mic = pa.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=SAMPLE_RATE,
            input=True,
            frames_per_buffer=CHUNK_SIZE,
        )

        print("Listening... speak into your microphone (Ctrl+C to stop)\n")

        try:
            while True:
                data = await asyncio.to_thread(
                    mic.read, CHUNK_SIZE, exception_on_overflow=False
                )
                await client.send_audio(data)
        except KeyboardInterrupt:
            print("\n\nStopping...")
        finally:
            mic.stop_stream()
            mic.close()
            pa.terminate()
            await client.stop_session()

    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
