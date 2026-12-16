"""Measure fixed-frequency peaks on the original Atlas PCM capture."""

import argparse
import wave
from pathlib import Path

import numpy as np


def levels(path: Path) -> None:
    with wave.open(str(path), "rb") as wav:
        if wav.getparams()[:4] != (1, 2, 48000, 720000):
            raise ValueError("Expected 15 seconds of mono PCM16 at 48 kHz")
        samples = np.frombuffer(wav.readframes(720000), dtype="<i2")
    if len(samples) != 720000:
        raise ValueError("Truncated recording")
    audio = samples.astype(float) / 32768
    window = np.hanning(len(audio))
    spectrum = 2 * np.abs(np.fft.rfft(window * (audio - audio.mean()))) / window.sum()
    db = 20 * np.log10(np.maximum(spectrum, 1e-12))
    print(path.name, "full-scale samples:", np.count_nonzero(np.abs(audio) >= 32767 / 32768))
    for frequency in (50, 100, 150, 200):
        index = 15 * frequency
        peak = index - 15 + np.argmax(spectrum[index - 15 : index + 16])
        print(
            f"{frequency} Hz: {db[index]:.2f} dBFS, nearby peak {peak / 15:.2f} Hz: {db[peak]:.2f} dBFS"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    for filename in parser.parse_args().files:
        levels(filename)
