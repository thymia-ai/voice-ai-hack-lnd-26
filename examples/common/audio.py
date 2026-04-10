"""Shared audio utilities for loading and streaming WAV files."""

import asyncio
import wave
from pathlib import Path

import numpy as np


def load_wav_pcm16(path: str | Path, target_sample_rate: int = 16000) -> bytes:
    """Load a WAV file and return PCM16 bytes at the target sample rate."""
    with wave.open(str(path), "rb") as wf:
        assert wf.getnchannels() == 1, f"Expected mono audio, got {wf.getnchannels()} channels"
        assert wf.getsampwidth() == 2, f"Expected 16-bit audio, got {wf.getsampwidth() * 8}-bit"

        sample_rate = wf.getframerate()
        frames = wf.readframes(wf.getnframes())

    if sample_rate != target_sample_rate:
        samples = np.frombuffer(frames, dtype=np.int16)
        ratio = target_sample_rate / sample_rate
        new_length = int(len(samples) * ratio)
        indices = np.linspace(0, len(samples) - 1, new_length).astype(int)
        resampled = samples[indices]
        return resampled.tobytes()

    return frames


async def stream_audio_chunks(
    audio_bytes: bytes,
    chunk_duration_ms: int = 100,
    sample_rate: int = 16000,
    realtime: bool = True,
):
    """Yield audio in chunks, optionally pacing at real-time speed.

    Args:
        audio_bytes: PCM16 audio bytes.
        chunk_duration_ms: Duration of each chunk in milliseconds.
        sample_rate: Audio sample rate in Hz.
        realtime: If True, sleep between chunks to simulate real-time streaming.

    Yields:
        bytes: Audio chunks of the specified duration.
    """
    bytes_per_chunk = int(sample_rate * 2 * chunk_duration_ms / 1000)  # 2 bytes per sample (PCM16)

    for i in range(0, len(audio_bytes), bytes_per_chunk):
        chunk = audio_bytes[i : i + bytes_per_chunk]
        yield chunk
        if realtime:
            await asyncio.sleep(chunk_duration_ms / 1000)
