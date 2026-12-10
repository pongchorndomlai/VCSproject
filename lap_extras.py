import io
import math
import os
import struct
import tempfile
import wave
from PyQt5.QtWidgets import QApplication

try:
    import winsound
except ImportError:
    winsound = None


def _build_stopwatch_wav_bytes(freq: int, duration_ms: int, volume: float = 0.14, sample_rate: int = 44100) -> bytes:
    """Generate a crisp, comfortable digital-stopwatch tone (sports-timer style)."""
    num_samples = max(1, int(sample_rate * duration_ms / 1000))
    fade_samples = min(int(sample_rate * 0.015), num_samples // 4)

    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)

        frames = bytearray()
        two_pi_f = 2.0 * math.pi * freq

        for i in range(num_samples):
            t = i / sample_rate
            if i < fade_samples and fade_samples > 0:
                env = 0.5 * (1.0 - math.cos(math.pi * i / fade_samples))
            elif i >= num_samples - fade_samples and fade_samples > 0:
                rem = num_samples - 1 - i
                env = 0.5 * (1.0 - math.cos(math.pi * rem / fade_samples))
            else:
                env = 1.0

            wave_val = 0.90 * math.sin(two_pi_f * t) + 0.10 * math.sin(3.0 * two_pi_f * t)
            sample = wave_val * volume * env
            val = max(-32767, min(32767, int(sample * 32767)))
            frames += struct.pack("<h", val)

        wf.writeframes(bytes(frames))
    return buf.getvalue()


def play_beep(freq: int = 1000, duration: int = 200):
    """Play a non-blocking tone using a cached WAV file in Temp (min ~180ms for Windows audio)."""
    if winsound:
        try:
            cache_dir = tempfile.gettempdir()
            wav_path = os.path.join(cache_dir, f"stopwatch_std_v6_{freq}_{duration}.wav")
            if not os.path.exists(wav_path):
                wav_bytes = _build_stopwatch_wav_bytes(freq, duration)
                with open(wav_path, "wb") as f:
                    f.write(wav_bytes)
            winsound.PlaySound(wav_path, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
            return
        except Exception:
            pass
    QApplication.beep()


def format_ms(total_ms: int) -> str:
    h = total_ms // 3600000
    m = (total_ms % 3600000) // 60000
    s = (total_ms % 60000) // 1000
    c = (total_ms % 1000) // 10
    return f"{h:02d}:{m:02d}:{s:02d}.{c:02d}"


def calculate_lap_stats(lap_ms_list: list) -> str:
    if not lap_ms_list:
        return "Best: --:--:--.--  |  Worst: --:--:--.--  |  Avg: --:--:--.--"
    best = min(lap_ms_list)
    worst = max(lap_ms_list)
    avg = sum(lap_ms_list) // len(lap_ms_list)
    return f"Best: {format_ms(best)}  |  Worst: {format_ms(worst)}  |  Avg: {format_ms(avg)}"
