"""Server-side checks for recorded answers. The browser sends 16 kHz mono PCM WAV."""

import io
import wave

from app.core.errors import AIError


def wav_duration(data: bytes, max_seconds: float, max_bytes: int) -> float:
    """Validate the actual audio content and return its duration in seconds."""
    if len(data) > max_bytes:
        raise AIError("audio_too_large", "The recording is too large.", 413)
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise AIError("unsupported_audio", "Send a WAV recording.", 415)
    try:
        with wave.open(io.BytesIO(data)) as audio:
            channels, width, rate, frames = (
                audio.getnchannels(),
                audio.getsampwidth(),
                audio.getframerate(),
                audio.getnframes(),
            )
            payload = len(audio.readframes(frames))
    except (wave.Error, EOFError, ValueError):
        raise AIError("unsupported_audio", "The recording could not be read.", 415) from None
    if channels != 1 or width != 2 or rate not in (8000, 16000, 22050, 24000, 32000, 44100, 48000):
        raise AIError("unsupported_audio", "Send mono 16-bit PCM audio.", 415)
    seconds = payload / (rate * width * channels)
    if seconds < 0.3:
        raise AIError("audio_too_short", "The recording is too short.", 422)
    if seconds > max_seconds + 0.5:
        raise AIError("audio_too_long", f"Keep recordings under {max_seconds:g} seconds.", 413)
    return round(seconds, 2)
