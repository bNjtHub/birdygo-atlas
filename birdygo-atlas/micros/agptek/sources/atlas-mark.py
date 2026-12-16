import math
import re
import struct
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np
import resvg_py
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from manifold3d import CrossSection as C, Manifold as M, Mesh

out = Path("micros/agptek/impression")
bird = ET.parse("sources/birdygo-original.svg").getroot()


class Flat(BasePen):
    def __init__(self, gs=None):
        super().__init__(gs)
        self.contours = []

    def _moveTo(self, p):
        self.contours.append([np.array(p)])

    def _lineTo(self, p):
        self.contours[-1].append(np.array(p))

    def _curveToOne(self, a, b, c):
        p = self.contours[-1][-1]
        a, b, c = map(np.array, (a, b, c))
        for t in np.linspace(0, 1, 17)[1:]:
            self._lineTo(
                (1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * a + 3 * t * t * (1 - t) * b + t**3 * c
            )

    def _qCurveToOne(self, a, b):
        p = self.contours[-1][-1]
        a, b = map(np.array, (a, b))
        for t in np.linspace(0, 1, 13)[1:]:
            self._lineTo((1 - t) ** 2 * p + 2 * t * (1 - t) * a + t * t * b)

    def _closePath(self):
        pass

    def _endPath(self):
        pass


def section(contours):
    s = C()
    for pts in contours:
        a = np.asarray(pts)
        area = np.sum(a[:, 0] * np.roll(a[:, 1], -1) - a[:, 1] * np.roll(a[:, 0], -1))
        v = C([a if area > 0 else a[::-1]])
        s = (s - v) + (v - s)
    return s


def path(id):
    pen = Flat()
    parse_path(bird.find(f".//*[@id='{id}']").get("d"), pen)
    return section(pen.contours)


def circle(x, y, r):
    return C.circle(r, 48).translate((x, y))


def capsule(x, y, a, b, r):
    return (circle(x, y, r) + circle(a, b, r)).hull()


sil = path("body") + path("tail") + path("lower").offset(6) + path("upper").offset(6)
wing = C()
for el in bird.find(".//*[@id='wing']"):
    x, y, a, b = map(float, re.findall(r"[0-9.]+", el.get("d")))
    wing += capsule(x, y, a, b, 15)
# Smooth recessed wing bars and eye are legible with one filament.
mark = (sil - wing - circle(176.2, 172.6, 18.7)).scale((0.067, 0.067)).translate((0.4, -0.9))
font = instantiateVariableFont(TTFont("sources/nunito-site.woff2"), {"wght": 850})
gs = font.getGlyphSet()


def word(name, size, tracking=0):
    s = C()
    pos = 0
    scale = size / font["head"].unitsPerEm
    for ch in name:
        key = font.getBestCmap()[ord(ch)]
        pen = Flat(gs)
        gs[key].draw(pen)
        s += section(pen.contours).scale((scale, -scale)).translate((pos, 0))
        pos += gs[key].width * scale + tracking
    return s, pos


first, w = word("Birdy", 12)
left = 33
baseline = 16
go, _ = word("Go", 12)
gx = left + w + 3.3
name1 = first.translate((left, baseline))
name2 = go.translate((gx, baseline))
point = circle(left + w + 1.4, baseline - 3.1, 1.1)
gs = instantiateVariableFont(TTFont("sources/nunito-site.woff2"), {"wght": 950}).getGlyphSet()
sub, _ = word("ATLAS", 6.3, 1.35)
sub = sub.offset(0.055).translate((left + 0.35, 26.2))
width = round(name2.bounds()[2] + 4)
height = 32
plate = C.square((width - 8, height - 8)).offset(4, quality=48).translate((4, 4))


def dpath(cs):
    return " ".join(
        "M" + " L".join("%.3f %.3f" % (x, y) for x, y in a) + " Z" for a in cs.to_polygons()
    )


def fill(cs, col):
    return '<path d="' + dpath(cs) + '" fill="' + col + '" fill-rule="evenodd"/>'


birdgroup = ET.tostring(bird.find(".//*[@id='bird']"), encoding="unicode")
defs = ET.tostring(bird.find("{*}defs"), encoding="unicode")
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}mm" height="{height}mm" viewBox="0 0 {width} {height}"><title>BirdyGo Atlas</title>'
    + defs
    + fill(plate, "#13233A")
    + '<g transform="translate(.4 -.9) scale(.067)">'
    + birdgroup
    + "</g>"
    + fill(name1, "#EEF1EC")
    + fill(point, "#F4C542")
    + fill(name2, "#4FC3CC")
    + fill(sub, "#F4C542")
    + "</svg>"
)
(Path("logos") / "BirdyGo-Atlas.svg").write_text(svg, encoding="utf8")
(Path("logos") / "BirdyGo-Atlas-apercu.png").write_bytes(
    resvg_py.svg_to_bytes(
        svg_string=svg.replace(
            f'width="{width}mm" height="{height}mm"', f'width="{width * 12}" height="{height * 12}"'
        ),
        width=980,
    )
)
relief = mark + name1 + name2 + point + sub
xmin, ymin, xmax, ymax = relief.bounds()
bw, bh = xmax - xmin, ymax - ymin
outline = relief.translate((-xmin, -ymin))
(Path("logos") / "BirdyGo-Atlas-incrustation.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{bw:.4f}mm" height="{bh:.4f}mm" viewBox="0 0 {bw:.4f} {bh:.4f}"><title>BirdyGo Atlas</title>'
    + fill(outline, "#000000")
    + "</svg>",
    encoding="utf8",
)
print("SVG emprise", bw, bh)
# Flat printable badge, SVG top at larger printer Y.
badge = (plate.extrude(1.6) + relief.extrude(0.85).translate((0, 0, 1.55))).transform(
    [[1, 0, 0, 0], [0, -1, 0, height], [0, 0, 1, 0]]
)
dtype = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("att", "<u2")])


def readstl(p):
    return np.frombuffer(p.read_bytes(), dtype=dtype, offset=84)["v"]


tris = readstl(out / "casquette-AGPTEK-murale.stl")
vs, ix = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
hood = M(Mesh(vs.astype("f4"), ix.reshape(-1, 3).astype("uint32")))
# Map logo onto the sloping roof. Its word reads left to right from the front.
rel = relief.extrude(0.9).translate((0, 0, -0.10))
co = 1 / math.sqrt(1 + 0.25**2)
si = 0.25 * co
# Installation x = W/2-x, Y = 40+(y-H/2)*cos + z*sin, Z=80-.25*Y(surface)+z*cos.
# Print x=52+X, y=80-Z, z=Y.
m = [
    [-1, 0, 0, 52 + width / 2],
    [0, si, -co, 10 - height / 2 * si],
    [0, co, si, 40 - height / 2 * co],
]
whole = hood + rel.transform(m)


def write(part, name):
    assert len(part.decompose()) == 1 and part.volume() > 0, (name, part.status())
    mesh = part.to_mesh()
    t = mesh.vert_properties[mesh.tri_verts, :3]
    result = np.zeros(len(t), dtype=dtype)
    result["v"] = t
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    assert np.min(np.linalg.norm(n, axis=1)) > 0
    result["n"] = n / np.linalg.norm(n, axis=1)[:, None]
    file = out / name
    file.write_bytes(
        b"BirdyGo Atlas / mm".ljust(80, b" ") + struct.pack("<I", len(t)) + result.tobytes()
    )
    r = readstl(file)
    edges = Counter(
        (tuple(a), tuple(b)) for tri in r for a, b in zip(tri, np.roll(tri, -1, axis=0))
    )
    assert all(v == 1 and edges[b, a] == 1 for (a, b), v in edges.items())
    print(name, part.bounding_box(), len(r))


write(badge, "BirdyGo-Atlas-plaque.stl")
write(whole, "BirdyGo-Atlas-casquette.stl")
