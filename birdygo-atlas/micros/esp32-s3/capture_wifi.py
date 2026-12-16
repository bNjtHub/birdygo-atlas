"""Request a single diagnostic clip over a trusted local network."""

import argparse
import hmac
import socket
import wave
import zlib
from pathlib import Path


def capture(host: str, key: bytes, path: Path | None) -> None:
    if path and path.exists():
        raise FileExistsError(path)
    command = b"r" if path else b"?"
    with socket.create_connection((host, 48150), timeout=5) as sock:
        sock.settimeout(35)
        with sock.makefile("rb") as stream:
            nonce = stream.read(16)
            if len(nonce) != 16:
                raise RuntimeError("Missing challenge")
            sock.sendall(command + hmac.digest(key, nonce + command, "sha256"))
            header = stream.readline(80).split()
            if not path:
                if header != [b"READY"]:
                    raise RuntimeError(f"Device not ready: {header}")
                print("READY")
                return
            if len(header) != 3 or header[:2] != [b"PCM", b"1440000"]:
                raise RuntimeError(f"Recording failed: {header}")
            audio = stream.read(1440000)
            if len(audio) != 1440000 or zlib.crc32(audio) != int(header[2], 16):
                raise RuntimeError("Incomplete or corrupt audio")
    with path.open("xb") as output, wave.open(output, "wb") as wav:
        wav.setparams((1, 2, 48000, 0, "NONE", "NONE"))
        wav.writeframes(audio)
    print(f"Saved {path} (15 s, CRC OK)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("--key", type=Path, required=True)
    parser.add_argument("--record", type=Path)
    args = parser.parse_args()
    capture(args.host, args.key.read_bytes().strip(), args.record)
