"""Package the local configurator after running build.mjs."""

import base64
import html
import json
import re
import subprocess
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
views = here.parent / "vues"
shared = here.parents[2] / "sources"
source = html.unescape((views / "Montage.html").read_text(encoding="utf8"))
fflate = here / "node_modules/fflate"


def extract(pattern):
    match = re.search(pattern, source)
    if not match:
        raise ValueError(f"Missing assembly data for {pattern}")
    return match[1]


def read(path):
    return path.read_text(encoding="utf8")


logo = read(here.parents[3] / "src/fugleramme/web/static/birdygo-atlas.svg")
logo = logo.replace("@media (prefers-color-scheme: dark)", "@media all")
model = read(here / "editor.html")
badge = here.parent / "impression/Pied-B"
manifold = here / "node_modules/manifold-3d"


def encode(path):
    return base64.b64encode(path.read_bytes()).decode()


values = {
    "OVAL": encode(badge / "Pied-central-B.stl"),
    "MANIFOLD_JS": encode(manifold / "manifold.js"),
    "MANIFOLD_WASM": encode(manifold / "manifold.wasm"),
    "MANIFOLD_LICENSE": read(manifold / "LICENSE"),
    "BADGE_PROJECT": base64.b64encode((badge / "Logo-BirdyGo-AMS.3mf").read_bytes()).decode(),
    "BADGE": json.dumps(
        [
            [color, base64.b64encode(part.read_bytes()).decode()]
            for color, part in zip(
                ["#13233a", "#ffffff", "#19a7b3", "#f4c542"],
                sorted(badge.glob("Logo-*.stl")),
                strict=True,
            )
        ]
    ),
    "SHEETS": subprocess.check_output(
        [
            sys.executable,
            shared / "sheets.py",
            here.parent / "Guide-cadre-A4.pdf",
            here.parent / "Passe-partout-A4.pdf",
        ],
        text=True,
    ).strip(),
    "LOGO": base64.b64encode(logo.encode()).decode(),
    "CORNERS": subprocess.check_output(["node", "tpu.mjs", "--json"], cwd=here, text=True),
    "LICENSE": read(shared / "LICENSE-three.txt") + "\n" + read(fflate / "LICENSE"),
    "THREE": read(shared / "three.min.js"),
    "ZIP": read(fflate / "umd/index.js"),
    "META": extract(r"for\(const \[name,col,n,t\] of (\[.*\])\)"),
    "BIN": extract(r"const bin=Uint8Array.from\(atob\('([^']+)"),
    "BIRD": extract(r'const textures=await Promise.all\(\["(data:image/webp;base64,[^"]+)'),
    "PARTS": json.dumps(
        {key: json.loads(read(here / f"{key}.json")) for key in ("base", "back", "lid", "catch")}
    ),
}
for name, data in values.items():
    model = model.replace(f"__{name}__", data)
(views / "Editeur-cadre.html").write_text(model, encoding="utf8")
