"""Package the local configurator after running build.mjs."""

import html
import json
import re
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


model = read(here / "editor.html")
values = {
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
(views / "Editeur-Apollon.html").write_text(model, encoding="utf8")
