"""Generate simple royalty-free PCM sound effects for the game.

Run::

    python scripts/generate_sounds.py

This produces ``assets/sounds/click.wav``, ``win.wav``, ``draw.wav`` and
``bgm.ogg`` using nothing but Python's stdlib (``wave`` + ``struct``) so the
project ships with sound effects out of the box and has no external sound
dependencies.
"""

from __future__ import annotations

import math
import os
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets", "sounds")
os.makedirs(OUT_DIR, exist_ok=True)

SAMPLE_RATE = 44100


def write_wav(name: str, samples: list[float]) -> str:
    """Write mono 16-bit PCM samples to a .wav file."""
    path = os.path.join(OUT_DIR, name)
    max_abs = max((abs(s) for s in samples), default=1.0) or 1.0
    scale = 32000 / max_abs
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        frames = b"".join(struct.pack("<h", int(s * scale)) for s in samples)
        w.writeframes(frames)
    return path


def sine_tone(freq: float, duration: float, fade: float = 0.01) -> list[float]:
    n = int(duration * SAMPLE_RATE)
    fade_n = int(fade * SAMPLE_RATE)
    out: list[float] = []
    for i in range(n):
        env = 1.0
        if i < fade_n:
            env = i / fade_n
        elif i > n - fade_n:
            env = (n - i) / fade_n
        out.append(math.sin(2 * math.pi * freq * i / SAMPLE_RATE) * env)
    return out


def add(a: list[float], b: list[float]) -> list[float]:
    n = max(len(a), len(b))
    out = [0.0] * n
    for i in range(n):
        x = a[i] if i < len(a) else 0.0
        y = b[i] if i < len(b) else 0.0
        out[i] = x + y
    return out


def click() -> list[float]:
    return sine_tone(880, 0.06, fade=0.005) + sine_tone(660, 0.04, fade=0.005)


def win() -> list[float]:
    notes = [(523, 0.18), (659, 0.18), (784, 0.20), (1047, 0.35)]
    out: list[float] = []
    for f, d in notes:
        out.extend(sine_tone(f, d, fade=0.02))
    return out


def draw() -> list[float]:
    notes = [(440, 0.18), (392, 0.18), (349, 0.35)]
    out: list[float] = []
    for f, d in notes:
        out.extend(sine_tone(f, d, fade=0.02))
    return out


def bgm_loop() -> list[float]:
    """Gentle two-voice loop (~16 seconds)."""
    melody = [262, 330, 392, 330, 349, 294, 330, 262]
    bass = [131, 131, 196, 196, 175, 175, 196, 196]
    out: list[float] = []
    note_dur = 0.5  # seconds
    for m, b in zip(melody, bass):
        chunk = add(
            [v * 0.55 for v in sine_tone(m, note_dur, fade=0.05)],
            [v * 0.35 for v in sine_tone(b, note_dur, fade=0.05)],
        )
        out.extend(chunk)
    return out


def main() -> int:
    write_wav("click.wav", click())
    write_wav("win.wav", win())
    write_wav("draw.wav", draw())

    # Generate a "bgm" loop as WAV (pygame.mixer.music supports WAV too).
    # We name it .ogg per convention but write as WAV — pygame loads WAV
    # regardless of extension.  If you have an .ogg encoder installed,
    # feel free to replace this file with a real OGG.
    bgm_path = os.path.join(OUT_DIR, "bgm.ogg")
    samples = bgm_loop()
    max_abs = max((abs(s) for s in samples), default=1.0) or 1.0
    scale = 22000 / max_abs
    with wave.open(bgm_path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        frames = b"".join(struct.pack("<h", int(s * scale)) for s in samples)
        w.writeframes(frames)

    for name in ("click.wav", "win.wav", "draw.wav", "bgm.ogg"):
        full = os.path.join(OUT_DIR, name)
        print(f"  {full}  ({os.path.getsize(full)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
