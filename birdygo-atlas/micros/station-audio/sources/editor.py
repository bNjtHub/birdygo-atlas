"""Build the offline audio station viewer from the checked-in CAD exports."""

import base64
import json
import re
import subprocess
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

here = Path(__file__).resolve().parent
root = here.parent
views = root / "vues"
shared = root.parents[1] / "sources"
frame_sources = root.parents[1] / "cadres/cadre/sources"
fflate = frame_sources / "node_modules/fflate"


def read(path):
    return path.read_text(encoding="utf8")


def payload():
    buf = BytesIO()
    directory = root / "impression"
    with ZipFile(buf, "w", ZIP_DEFLATED) as archive:
        for folder in (directory, directory / "AMS-4", directory / "gabarits"):
            for path in sorted(folder.glob("*.stl")):
                archive.write(path, path.name)
        for path in (
            directory / "AMS-4/BirdyGo-Atlas-AMS.3mf",
            root.parents[1] / "impression/BirdyGo-Atlas-Station-audio-X1C.3mf",
            root.parents[1] / "impression/BirdyGo-Atlas-Station-audio-B-X1C.3mf",
            directory / "Joint-TPU-X1C.3mf",
            directory / "Cuve-X1C.3mf",
            root / "Gabarit-joints.svg",
            root / "Montage.txt",
        ):
            archive.write(path, path.name)
    return base64.b64encode(buf.getvalue()).decode()


# Share layout and navigation with the frame editor.
frame = read(frame_sources / "editor.html")


# Keep navigation, typography and responsive layout identical in the two standalone files.
def fragment(start, end):
    return frame[frame.index(start) : frame.index(end, frame.index(start))]


header = fragment("<aside>", '<div id="warning"')
header = header.replace(' aria-current="page"', "").replace(
    'id="station-audio"', 'id="station-audio" aria-current="page"'
)
header = header.replace("<h1>Cadre</h1>", "<h1>Station audio</h1>").replace(
    "30 × 40 cm", "92 × 130 mm"
)
header = header.replace(
    "<h2>Gabarits de découpe</h2>",
    "<h2>Comparer les joints</h2><p>Ouvre le comparatif X1C. Imprime le socle et son couvercle en PETG sur le plateau 1, "
    "puis les deux joints de 32 mm en TPU 95A sur le plateau 2. Repère A à gauche et B à droite avant de les décoller.</p>"
    '<button id="patternTpu">Comparatif A et B · 3MF X1C</button>'
    "<p>Ferme à vide avec les quatre vis des rails de 3 × 10 mm. Essaie ensuite chaque joint seul. "
    "Visse en croix à la main, sans forcer. La lèvre doit reprendre sa forme après ouverture. "
    "Imprime le profil retenu sur le plateau 3 (A) ou 4 (B).</p>"
    "<h3>Cuve rainurée</h3><p>Le plateau 1 reprend le même gabarit. Passe directement au plateau 2 si tu l’as déjà imprimé.</p>"
    '<button id="patternCase">Gabarit et cuve PETG · 3MF</button>'
    "<h3>Option en mousse EPDM</h3>",
)
logo = read(root.parents[2] / "src/fugleramme/web/static/birdygo-atlas.svg")
logo = logo.replace("@media (prefers-color-scheme: dark)", "@media all")
assembly = read(views / "Atlas-station-audio.html")
parts, _ = json.JSONDecoder().raw_decode(assembly.split("for(const [id,color,data] of ")[1])
# The printable face, visor and TPU inserts replace the simplified assembly meshes.
parts = [p for p in parts if p[0] not in (7, 10, 13) and (p[0] not in (1, 5) or p[1] == 0xABBCCC)]
values = {
    "POSTER": base64.b64encode((views / "Atlas-AMS-4.png").read_bytes()).decode(),
    "SHEETS": subprocess.check_output(
        [sys.executable, shared / "sheets.py", here.parent / "Joint-EPDM-A4.pdf"], text=True
    ).strip(),
    "STYLE": fragment("*{box-sizing", "</style>"),
    "HEADER": header.replace("__LOGO__", base64.b64encode(logo.encode()).decode()),
    "TABS": fragment("if(location.protocol===", "function printState").replace(
        "select(4)", "view(2)"
    ),
    "LICENSE": read(shared / "LICENSE-three.txt") + "\n" + read(fflate / "LICENSE"),
    "THREE": read(shared / "three.min.js"),
    "ZIP": read(fflate / "umd/index.js"),
    "PACK": payload(),
    "SCENE": json.dumps(parts, separators=(",", ":")),
}
template = read(here / "editor.html")
result = re.sub(r"__([A-Z]+)__", lambda m: values[m[1]], template)
assert not re.search(r"__(?:PROFILES|COMBOS|EXPORTS|PACK|SCENE)__", result)
(views / "Editeur-station-audio.html").write_bytes(result.encode())
