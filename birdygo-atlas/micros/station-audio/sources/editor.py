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
            root.parents[1] / "impression/BirdyGo-Atlas-Station-audio-AB-X1C.3mf",
            root.parents[1] / "impression/BirdyGo-Atlas-Complet-X1C.3mf",
            directory / "Inserts-TPU-V2-USB-C-Masse.3mf",
            directory / "Joint-TPU-X1C.3mf",
            directory / "Cuve-X1C.3mf",
            directory / "Casquette-X1C.3mf",
            directory / "Test-pince-X1C.3mf",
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
header = header.replace('<button aria-controls="groupSize">Cales</button>', "")
header = header.replace('<button aria-controls="fitPanel">Mon cadre</button>', "")
header = header.replace(
    '<button id="directView">Voir les cotes sur le socle USB-C en 3D</button>', ""
)
header = header.replace(
    "<h2>Gabarits de découpe</h2>",
    "<h2>Joints de façade</h2><p>Les deux joints de 76 × 122 mm partagent le même plateau. "
    "A est à gauche, B à droite. Imprimez-les à plat en TPU 95A sur bobine externe. "
    "Ils sont déjà inclus dans les projets de la station et de l’ensemble cadre + station.</p>"
    '<button id="patternTpu">Les deux joints · 3MF X1C</button>'
    "<p>Posez chaque joint seul dans la rainure. Serrez la façade à la main en croix jusqu’aux butées. "
    "Arrêtez si elle se courbe ou si la lèvre ressort.</p>"
    "<h3>Cuve rainurée</h3><p>Pour remplacer la cuve seule, imprimez ce plateau en PETG.</p>"
    '<button id="patternCase">Cuve seule · 3MF X1C</button>'
    "<h3>Option en mousse EPDM</h3>",
)
logo = read(root.parents[2] / "src/fugleramme/web/static/birdygo-atlas.svg")
logo = logo.replace("@media (prefers-color-scheme: dark)", "@media all")
assembly = read(views / "Atlas-station-audio.html")
parts, _ = json.JSONDecoder().raw_decode(assembly.split("for(const [id,color,data] of ")[1])
# The printable face, visor and TPU inserts replace the simplified assembly meshes.
parts = [p for p in parts if p[0] not in (7, 13) and (p[0] not in (1, 5) or p[1] == 0xABBCCC)]
# Only the frame has a separate USB-C template.
tabs = fragment("if(location.protocol===", "function printState")
tabs = tabs[: tabs.index("sheets.unshift(")] + tabs[tabs.index("pageLabels.forEach(") :]
tabs = (
    tabs[: tabs.index(" if(doc===usbSheet){")]
    + tabs[tabs.index(" link.removeAttribute('download');") :]
)
tabs = tabs.replace("doc===usbSheet||", "").replace("location.hash==='#mon-cadre'?'fitPanel':", "")
tabs = tabs.replace("listFiles()", "list()")
tabs = tabs.replace("select(0)", "view(0)").replace("select(1)", "view(0)")
tabs = tabs.replace(
    "if(id==='tips'||id==='assembly'||id==='downloads')view(0)",
    "if(id==='tips')view(2);if(id==='assembly'||id==='downloads')view(0)",
)
values = {
    "POSTER": base64.b64encode((views / "Atlas-AMS-4.png").read_bytes()).decode(),
    "SHEETS": subprocess.check_output(
        [sys.executable, shared / "sheets.py", here.parent / "Joint-EPDM-A4.pdf"], text=True
    ).strip(),
    "STYLE": fragment("*{box-sizing", "</style>"),
    "HEADER": header.replace("__LOGO__", base64.b64encode(logo.encode()).decode()),
    "TABS": tabs,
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
