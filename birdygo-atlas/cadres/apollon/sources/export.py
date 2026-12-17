import json
import struct
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

D = Path(__file__).resolve().parent.parent / "impression"
D.mkdir(exist_ok=True)


def load(name):
    v, f = [np.asarray(a).reshape(-1, 3) for a in json.loads(Path(name + ".json").read_text())]
    if name == "lid":
        v = v * [1, -1, -1]
    if name == "catch":
        v = v[:, [2, 1, 0]] * [1, 1, -1]
    v -= np.r_[(v.min(0)[:2] + v.max(0)[:2]) / 2, v[:, 2].min()]
    e = np.vstack((f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]))
    assert len(set(map(tuple, e))) == len(e) and set(map(tuple, e)) == set(map(tuple, e[:, ::-1]))
    t = v[f]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    assert np.min(np.linalg.norm(n, axis=1)) > 0
    assert np.sum(n * t[:, 0]) > 0
    print(name, np.ptp(v, axis=0))
    return v, f


def stl(name, p):
    v, t = p
    tri = v[t]
    N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    N /= np.linalg.norm(N, axis=1)[:, None]
    data = np.zeros(len(t), dtype=[("N", "<f4", 3), ("V", "<f4", (3, 3)), ("a", "<u2")])
    data["N"] = N
    data["V"] = tri
    (D / (name + ".stl")).write_bytes(bytes(80) + struct.pack("<I", len(t)) + data.tobytes())


def make(file, parts):
    meshes = []
    items = []
    masks = []
    for i, (name, (v, f), x, y) in enumerate(parts, 1):
        p = v + [x, y, 0]
        assert p.min() > -0.001 and p.max() <= 256
        mask = Image.new("1", (1024, 1024))
        dr = ImageDraw.Draw(mask)
        for tri in p[f][:, :, :2]:
            dr.polygon([tuple(t) for t in (tri * 4).round().astype(int)], 1)
        a = np.asarray(mask)
        assert not a[:112, :72].any()
        for prev in masks:
            assert not (prev & a).any()
        masks.append(a)
        vertices = "".join('<vertex x="%.9g" y="%.9g" z="%.9g"/>' % tuple(q) for q in v)
        faces = "".join('<triangle v1="%d" v2="%d" v3="%d"/>' % tuple(q) for q in f)
        meshes.append(
            f'<object id="{i}" type="model" name="{name}"><mesh><vertices>{vertices}</vertices><triangles>{faces}</triangles></mesh></object>'
        )
        items.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 {x} {y} 0"/>')
    with zipfile.ZipFile(D / (file + ".3mf"), "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(
            "[Content_Types].xml",
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>',
        )
        z.writestr(
            "_rels/.rels",
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
        )
        z.writestr(
            "3D/3dmodel.model",
            '<model unit="millimeter" xml:lang="fr-FR" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><metadata name="Title">BirdyGo Atlas Apollon V1</metadata><resources>'
            + "".join(meshes)
            + "</resources><build>"
            + "".join(items)
            + "</build></model>",
        )


stl("Socle-USB-C", load("back"))

guide = load("guide")
stl("Cale-EInk-x4", guide)
make(
    "03-Cales-EInk",
    [
        (f"Cale-{i}", guide, x, y)
        for i, (x, y) in enumerate([(110, 110), (146, 110), (110, 146), (146, 146)], 1)
    ],
)

B, C, K = map(load, ["base", "lid", "catch"])
for n, m in [("Socle", B), ("Capot", C), ("Clip-imprimer-deux-fois", K)]:
    stl(n, m)
make("01-Socle", [("Socle", B, 128, 128)])
make("02-Capot-et-clips", [("Capot", C, 128, 182), ("Clip-1", K, 103, 71), ("Clip-2", K, 153, 71)])
make(
    "Atlas-V1-X1C",
    [
        ("Socle", B, 113, 110),
        ("Capot", C, 158, 200),
        ("Clip-1", K, 123, 151),
        ("Clip-2", K, 233, 72),
    ],
)
