"""Bundle printable PDFs and their Poppler previews for offline use."""

import base64
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory


def encode(path):
    return base64.b64encode(path.read_bytes()).decode()


def booklet(path):
    with TemporaryDirectory() as tmp:
        subprocess.run(
            ["pdftoppm", "-scale-to", "1350", "-png", str(path), str(Path(tmp) / "p")],
            check=True,
            stderr=subprocess.PIPE,
        )
        pages = [encode(p) for p in sorted(Path(tmp).glob("p-*.png"))]
    return {"name": path.name, "data": encode(path), "pages": pages}


if __name__ == "__main__":
    print(json.dumps([booklet(Path(p)) for p in sys.argv[1:]]))
