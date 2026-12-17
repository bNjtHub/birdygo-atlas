import struct
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np

p = Path
src = p("micros/agptek/sources/atlas-front.py").read_text("utf8")
exec(src[: src.index("svg = (", src.index("signature = at_origin"))])
sx, sy, _, _ = (tiny + a + b + c + dot).bounds()


def conv(shape):
    return (
        shape.scale((0.067, 0.067))
        .translate((0.4, -0.9))
        .translate(tuple(-np.array(mark.bounds()[:2])))
        .scale((0.285, 0.285))
    )


beak = conv((path("upper").offset(6) + path("lower").offset(6)) - (path("body") + path("tail")))
top = {"19A7B3": tiny - beak, "EEF1EC": a, "4FC3CC": b, "F4C542": dot + c + beak}
parts = {}


def solid(cs, z1, z2):
    return (
        cs.translate((-sx, -sy))
        .extrude(z2 - z1)
        .transform([[-1, 0, 0, 6.5 + w], [0, 1, 0, 80 - 5.5 - h], [0, 0, 1, z1]])
    )


for col, shape in top.items():
    parts[col] = solid(shape, 3.8, 4.6)
for i, el in enumerate(bird.find(".//*[@id='wing']")):
    x, y, xx, yy = map(float, re.findall(r"[0-9.]+", el.get("d")))
    col = ["EEF1EC", "F4C542", "EEF1EC", "4FC3CC"][i]
    parts[col] += solid(conv(capsule(x, y, xx, yy, 15)), 3.8, 4.02)
base = hood
for piece in parts.values():
    base -= piece
parts = {"13233A": base, **parts}
parts = {k: v.as_original() for k, v in parts.items()}
colors = list(parts)
ids = {v.original_id(): k for k, v in parts.items()}
final = next(iter(parts.values()))
for piece in list(parts.values())[1:]:
    final += piece
assert (
    len(final.decompose()) == 1
    and abs(final.volume() - sum(x.volume() for x in parts.values())) < 0.05
)
mm = final.to_mesh()
t = mm.vert_properties[mm.tri_verts, :3]
n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
assert np.min(np.linalg.norm(n, axis=1)) > 0
result = np.zeros(len(t), dtype=dtype)
result["v"] = t
result["n"] = n / np.linalg.norm(n, axis=1)[:, None]
for ix, ident in enumerate(mm.run_original_id):
    start, end = mm.run_index[ix : ix + 2] // 3
    r, g, b = bytes.fromhex(ids[ident])
    result["att"][start:end] = 32768 | ((r >> 3) << 10) | ((g >> 3) << 5) | (b >> 3)
assert len(set(result["att"])) == len(parts) and np.all(result["att"] >= 32768)
file = out / "BirdyGo-Atlas-casquette-couleur.stl"
file.write_bytes(
    b"BirdyGo Atlas | mm | VisCAM RGB555".ljust(80, b" ")
    + struct.pack("<I", len(t))
    + result.tobytes()
)
core = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
root = ET.Element("model", {"unit": "millimeter", "xmlns": core, "xml:lang": "fr-FR"})
res = ET.SubElement(root, "resources")
materials = ET.SubElement(res, "basematerials", id="1")
names = [
    "Casquette - Encre",
    "Oiseau - Martin-pecheur",
    "Birdy - Brume",
    "Go - Turquoise clair",
    "ATLAS - Loriot",
]
for i, (k, part) in enumerate(parts.items()):
    ET.SubElement(materials, "base", name=names[i], displaycolor="#" + k + "FF")
    obj = ET.SubElement(
        res, "object", id=str(i + 2), type="model", name=names[i], pid="1", pindex=str(i)
    )
    mesh = ET.SubElement(obj, "mesh")
    vertices = ET.SubElement(mesh, "vertices")
    triangles = ET.SubElement(mesh, "triangles")
    geo = part.to_mesh()
    for x, y, z in geo.vert_properties[:, :3]:
        ET.SubElement(vertices, "vertex", x=f"{x:.7f}", y=f"{y:.7f}", z=f"{z:.7f}")
    for a, b, c in geo.tri_verts:
        ET.SubElement(triangles, "triangle", v1=str(a), v2=str(b), v3=str(c))
assembly = ET.SubElement(res, "object", id="7", name="BirdyGo Atlas", type="model")
comp = ET.SubElement(assembly, "components")
for i in range(len(parts)):
    ET.SubElement(comp, "component", objectid=str(i + 2))
ET.SubElement(ET.SubElement(root, "build"), "item", objectid="7")
target = out / "BirdyGo-Atlas-casquette-5-couleurs.3mf"
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(
        "[Content_Types].xml",
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
    )
    z.writestr(
        "_rels/.rels",
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/></Relationships>',
    )
    z.writestr("3D/3dmodel.model", ET.tostring(root, encoding="utf-8", xml_declaration=True))
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    model = ET.fromstring(z.read("3D/3dmodel.model"))
    assert len(model.findall(".//{*}component")) == len(model.findall(".//{*}base")) == 5
print(final.bounding_box(), len(t), target.stat().st_size)
