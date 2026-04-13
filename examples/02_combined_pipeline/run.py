"""Combined pipeline: Speechmatics medical STT + Thymia Sentinel biomarkers from live microphone."""

import asyncio
import os
import sys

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
from thymia_sentinel import SentinelClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import print_policy_result, print_progress, print_transcript

load_dotenv()

SPEECHMATICS_KEY = os.environ["SPEECHMATICS_API_KEY"]
SAMPLE_RATE = 16000
CHUNK_SIZE = 4096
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
    print("Sentinel connected.")

    # --- Speechmatics setup (modern SDK) ---
    audio_format = AudioFormat(
        encoding=AudioEncoding.PCM_S16LE,
        chunk_size=CHUNK_SIZE,
        sample_rate=SAMPLE_RATE,
    )

    transcription_config = TranscriptionConfig(
        language="en",
        domain="medical",
        operating_point=OperatingPoint.ENHANCED,
        enable_partials=True,
        diarization="speaker",
        speaker_diarization_config=SpeakerDiarizationConfig(
            max_speakers=2,
            speaker_sensitivity=0.7,
        ),
        conversation_config=ConversationConfig(end_of_utterance_silence_trigger=0.7),
        max_delay=2.0,
    )

    async with AsyncClient(api_key=SPEECHMATICS_KEY) as sm_client:

        @sm_client.on(ServerMessageType.ADD_PARTIAL_TRANSCRIPT)
        def on_partial(message):
            result = TranscriptResult.from_message(message)
            text = result.metadata.transcript.strip()
            if text:
                print(f"  (partial): {text}", end="\r")

        @sm_client.on(ServerMessageType.ADD_TRANSCRIPT)
        def on_final(message):
            result = TranscriptResult.from_message(message)
            text = result.metadata.transcript.strip()
            if text:
                print_transcript(text, speaker="patient", is_final=True)
                # Forward transcript to Sentinel for policy context
                asyncio.get_event_loop().create_task(
                    sentinel.send_user_transcript(text, is_final=True)
                )

        await sm_client.start_session(
            transcription_config=transcription_config,
            audio_format=audio_format,
        )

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

        try:
            while True:
                data = await asyncio.to_thread(mic.read, CHUNK_SIZE, exception_on_overflow=False)
                # Send same audio to both Speechmatics and Sentinel
                await sm_client.send_audio(data)
                await sentinel.send_user_audio(data)
        except KeyboardInterrupt:
            print("\n\nStopping...")
        finally:
            mic.stop_stream()
            mic.close()
            pa.terminate()
            await sm_client.stop_session()
            await sentinel.close()

    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
