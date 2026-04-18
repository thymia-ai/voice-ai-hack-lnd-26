"""Combined pipeline: Speechmatics medical STT + Thymia Sentinel biomarkers from live microphone."""

import asyncio
import os
import sys

import pyaudio
from dotenv import load_dotenv
from speechmatics.rt import (
    AudioEncoding,
)
from speechmatics.voice import (
    VoiceAgentClient,
    VoiceAgentConfigPreset,
    VoiceAgentConfig,
    AgentServerMessageType,
    SegmentMessage,
    SpeakerMetricsMessage,
)
from thymia_sentinel import SentinelClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from common import print_policy_result, print_progress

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

    # --- Speechmatics setup (Voice SDK) ---
    voice_config = VoiceAgentConfigPreset.ADAPTIVE(
        VoiceAgentConfig(
            domain="medical",
            audio_encoding=AudioEncoding.PCM_S16LE,
            chunk_size=CHUNK_SIZE,
            sample_rate=SAMPLE_RATE,
        )
    )

    async with VoiceAgentClient(
        api_key=SPEECHMATICS_KEY, config=voice_config
    ) as sm_client:

        def format_transcript(segments) -> str:
            return " ".join([f"@{s.speaker_id}: {s.text}" for s in segments])

        @sm_client.on(AgentServerMessageType.ADD_PARTIAL_SEGMENT)
        def on_partial(message):
            result: SegmentMessage = SegmentMessage.from_message(message)
            text = format_transcript(result.segments)
            if text:
                print(f"  (partial): {text}", end="\r")

        @sm_client.on(AgentServerMessageType.ADD_SEGMENT)
        def on_final(message):
            result: SegmentMessage = SegmentMessage.from_message(message)
            text = format_transcript(result.segments)
            if text:
                print(f"  (FINAL): {text}")
                # Forward transcript to Sentinel for policy context
                asyncio.get_event_loop().create_task(
                    sentinel.send_user_transcript(text, is_final=True)
                )

        @sm_client.on(AgentServerMessageType.SPEAKER_METRICS)
        def on_speaker_metrics(message):
            result: SpeakerMetricsMessage = SpeakerMetricsMessage.from_message(message)
            for s in result.speakers:
                print(f"  (speaker) {s.speaker_id}: volume={s.volume}")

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
                data = await asyncio.to_thread(
                    mic.read, CHUNK_SIZE, exception_on_overflow=False
                )
                # Send same audio to both Speechmatics and Sentinel
                await sm_client.send_audio(data)
                await sentinel.send_user_audio(data)
        except KeyboardInterrupt:
            print("\n\nStopping...")
        finally:
            mic.stop_stream()
            mic.close()
            pa.terminate()
            await sm_client.disconnect()
            await sentinel.close()

    print("Done.")


if __name__ == "__main__":
    asyncio.run(main())
