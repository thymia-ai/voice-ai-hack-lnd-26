#!/usr/bin/env bash
# Download audio from a YouTube URL and convert to 16kHz mono WAV
# Usage: ./prepare_audio.sh "https://youtube.com/watch?v=..."

set -euo pipefail

if [ $# -eq 0 ]; then
    echo "Usage: $0 <youtube-url> [output-name]"
    exit 1
fi

URL="$1"
NAME="${2:-sample_audio}"

echo "Downloading audio..."
yt-dlp -x --audio-format wav -o "${NAME}_raw.%(ext)s" "$URL"

echo "Converting to 16kHz mono..."
ffmpeg -i "${NAME}_raw.wav" -ar 16000 -ac 1 -acodec pcm_s16le "${NAME}.wav" -y

rm -f "${NAME}_raw.wav"
echo "Done: ${NAME}.wav"
