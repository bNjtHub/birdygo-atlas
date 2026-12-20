import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg as ff
import numpy as np

p = Path(__file__).parent
(p / "render").mkdir(exist_ok=True)
sr = 48000
song = np.zeros((sr * 39, 2))


def put(s, a, pan):
    i = round(s * sr)
    n = min(len(a), len(song) - i)
    song[i : i + n] += a[:n, None] * np.sqrt([0.5 - 0.5 * pan, 0.5 + 0.5 * pan])


def note(s, midi, g, pan=0):
    f = 440 * 2 ** ((midi - 69) / 12)
    dur = 4.8 if f < 330 else 3.45
    t = np.arange(int(sr * dur)) / sr
    a = np.zeros_like(t)
    for k, v in enumerate([1, 0.39, 0.17, 0.065, 0.028], 1):
        tone = 2 * np.pi * f * k * (1 + 0.00013 * k * k) * t
        a += (
            v
            * (0.65 * np.sin(tone) + 0.35 * np.sin(1.0016 * tone))
            * np.exp(-t * (1 + 0.52 * (k - 1)) * 5 / dur)
        )
    a *= (1 - np.exp(-t * 140)) * np.minimum(1, (dur - t) * 6)
    put(s, a * g, pan)


chords = [
    (2.6, [50, 57, 64, 66]),
    (5.8, [47, 54, 62, 69]),
    (8.9, [43, 50, 59, 66]),
    (12.7, [45, 52, 62, 64]),
    (16.6, [50, 57, 64, 66]),
    (20.1, [47, 54, 62, 66]),
    (23.6, [43, 50, 59, 62]),
    (27.5, [45, 52, 61, 64]),
    (31.7, [43, 50, 59, 66]),
    (35.55, [50, 57, 62, 66, 76]),
]
for s, c in chords:
    for i, m in enumerate(c):
        note(
            s + [0, 0.14, 0.45, 0.87, 1.08][i],
            m,
            [0.105, 0.056, 0.076, 0.067, 0.028][i],
            [-0.17, 0.23, -0.33, 0.29, 0.45][i],
        )
for s, m in [
    (4.18, 69),
    (5, 76),
    (7.63, 73),
    (10.53, 71),
    (11.3, 69),
    (14.6, 66),
    (15.15, 64),
    (21.72, 69),
    (25.16, 67),
    (26, 71),
    (29.45, 69),
    (30.04, 73),
    (32.94, 74),
    (33.75, 71),
    (34.55, 69),
    (36.96, 74),
]:
    note(s, m, 0.049, 0.12)
for lag, g in [
    (0.063, 0.11),
    (0.146, 0.09),
    (0.315, 0.085),
    (0.46, 0.065),
    (0.785, 0.043),
]:
    i = int(lag * sr)
    song[i:] += g * song[:-i, ::-1]
for b, start, g, pan in [
    ("mesange-bleue", 0.28, 0.6, -0.18),
    ("rougegorge", 17.42, 0.51, 0.28),
    ("mesange-bleue", 19.66, 0.35, -0.18),
    ("rougegorge", 30.7, 0.32, 0.2),
    ("mesange-bleue", 33.16, 0.33, -0.18),
]:
    src = p / (b + ".m4a")
    data = np.frombuffer(
        subprocess.check_output(
            [
                ff.get_ffmpeg_exe(),
                "-loglevel",
                "error",
                "-i",
                str(src),
                "-ac",
                "1",
                "-ar",
                str(sr),
                "-f",
                "f32le",
                "-",
            ]
        ),
        "<f4",
    ).copy()
    data[:1200] *= np.linspace(0, 1, 1200)
    data[-3500:] *= np.linspace(1, 0, 3500)
    put(start, data * g, pan)
song[-sr:] *= np.linspace(1, 0, sr)[:, None]
song *= 0.77 / np.max(abs(song))
with wave.open(str(p / "render/musique.wav"), "wb") as w:
    w.setparams((2, 2, sr, 0, "NONE", "NONE"))
    w.writeframes((song * 32767).astype("<i2").tobytes())
print(10 * np.log10(np.mean(song**2)))
