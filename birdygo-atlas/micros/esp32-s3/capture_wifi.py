"""Request a single diagnostic clip over a trusted local network."""

import argparse
import hmac
import socket
import wave
import zlib
from pathlib import Path


def capture(
    host: str, key: bytes, path: Path | None, *, raw: bool = False, live_filter: str | None = None
) -> None:
    if path and path.exists():
        raise FileExistsError(path)
    command = (b"r" if raw else b"f") if path else b"?"
    if live_filter:
        command = b"+" if live_filter == "on" else b"-"
    with socket.create_connection((host, 48150), timeout=5) as sock:
        sock.settimeout(35)
        with sock.makefile("rb") as stream:
            nonce = stream.read(16)
            if len(nonce) != 16:
                raise RuntimeError("Missing challenge")
            sock.sendall(command + hmac.digest(key, nonce + command, "sha256"))
            header = stream.readline(80).split()
            if live_filter:
                if header != [b"OK"]:
                    raise RuntimeError("RTSP filter change failed")
                print(f"RTSP 50 Hz notch: {live_filter}")
                return
            if not path:
                if header != [b"READY"]:
                    raise RuntimeError(f"Device not ready: {header}")
                print("READY")
                return
            if not header and command == b"f":
                raise RuntimeError("No filtered response. Check firmware version or use --raw.")
            if len(header) != 3 or header[:2] != [b"PCM", b"1440000"]:
                raise RuntimeError(f"Recording failed: {header}")
            audio = stream.read(1440000)
            if len(audio) != 1440000 or zlib.crc32(audio) != int(header[2], 16):
                raise RuntimeError("Incomplete or corrupt audio")
    with path.open("xb") as output, wave.open(output, "wb") as wav:
        wav.setparams((1, 2, 48000, 0, "NONE", "NONE"))
        wav.writeframes(audio)
    print(f"Saved {path} (15 s, CRC OK, {'raw' if raw else '50 Hz notch'})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("--key", type=Path, required=True)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--record", type=Path)
    action.add_argument("--live-filter", choices=("on", "off"), help="Set RTSP notch until reboot")
    parser.add_argument("--raw", action="store_true", help="Bypass the 50 Hz notch for this take")
    args = parser.parse_args()
    if args.raw and not args.record:
        parser.error("--raw requires --record")
    capture(
        args.host,
        args.key.read_bytes().strip(),
        args.record,
        raw=args.raw,
        live_filter=args.live_filter,
    )
