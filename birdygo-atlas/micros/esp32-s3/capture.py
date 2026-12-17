"""Read the Atlas USB diagnostic firmware on the serial bridge."""

import argparse
import time
import wave
import zlib
from pathlib import Path

import serial


def query(link, command, seconds):
    link.write(command)
    until = time.monotonic() + seconds
    while time.monotonic() < until:
        line = link.readline().decode("ascii", "ignore").strip()
        if line:
            print(line, flush=True)
            if line.startswith(("DONE", "NO_MIC", "OPEN ", "PCM ")):
                return line
    return ""


def run():
    parser = argparse.ArgumentParser()
    parser.add_argument("port")
    parser.add_argument("--record", type=Path)
    parser.add_argument("--raw", action="store_true", help="Bypass the 50 Hz notch for this take")
    args = parser.parse_args()
    link = serial.Serial(baudrate=921600, timeout=0.25)
    link.port = args.port
    link.dtr = link.rts = False
    with link:
        time.sleep(1.5)
        query(link, b"?", 1)
        if not args.record:
            return
        if args.record.exists():
            raise FileExistsError(args.record)
        result = query(link, b"r" if args.raw else b"f", 40)
        if result != "DONE samples=720000 errors=0":
            raise RuntimeError("Incomplete recording")
        meta = query(link, b"d", 4).split()
        if meta[:2] != ["PCM", "1440000"]:
            raise RuntimeError("No audio header")
        link.timeout = 35
        data = link.read(int(meta[1]))
        if len(data) != 1440000 or zlib.crc32(data) != int(meta[2], 16):
            raise RuntimeError("Transfer error")
        with wave.open(str(args.record), "wb") as file:
            file.setparams((1, 2, 48000, 0, "NONE", "NONE"))
            file.writeframes(data)


if __name__ == "__main__":
    run()
