import re
import struct
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

import numpy as np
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
dtype = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("att", "<u2")])


def readstl(p):
    return np.frombuffer(p.read_bytes(), dtype=dtype, offset=84)["v"]


tris = readstl(out / "casquette-AGPTEK-murale.stl")
vs, ix = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
hood = M(Mesh(vs.astype("f4"), ix.reshape(-1, 3).astype("uint32")))


# Compact signature, read from the front of the mounted unit. The SVG is Y-down.
def at_origin(s):
    x, y, _, _ = s.bounds()
    return s.translate((-x, -y))


gs = instantiateVariableFont(TTFont("sources/nunito-site.woff2"), {"wght": 850}).getGlyphSet()
a, wa = word("Birdy", 5.65, -0.04)
b, wb = word("Go", 5.65, -0.04)
gs = instantiateVariableFont(TTFont("sources/nunito-site.woff2"), {"wght": 950}).getGlyphSet()
c, wc = word("ATLAS", 4.70, 0.22)
baseline = 5.75
a = a.translate((9.4, baseline))
dot = circle(9.4 + wa + 0.42, baseline - 1.42, 0.51)
b = b.translate((9.4 + wa + 1.52, baseline))
c = c.offset(0.038).translate((9.4 + wa + 1.52 + wb + 1.46, baseline))
tiny = at_origin(mark).scale((0.285, 0.285))
signature = at_origin(tiny + a + b + c + dot)
_, _, w, h = signature.bounds()
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.4f}mm" height="{h:.4f}mm" viewBox="0 0 {w:.4f} {h:.4f}"><title>BirdyGo Atlas</title>'
    + fill(signature, "#000000")
    + "</svg>"
)
(Path("logos") / "BirdyGo-Atlas-signature.svg").write_text(svg, encoding="utf8")
# right edge 6.5 mm inboard, lowest stroke 5.5 mm above installed bottom.
# In print axes: +Z above the wall plate, +Y down the installed fixture.
rel = signature.extrude(0.70).translate((0, 0, -0.10))
m = [[-1, 0, 0, 6.5 + w], [0, 1, 0, 80 - 5.5 - h], [0, 0, 1, 4]]
whole = hood + rel.transform(m)
assert abs(whole.volume() - hood.volume() - 0.60 * signature.area()) < 0.05
assert 5.5 + h < 22 - 2.4 and 6.5 + w < 75
print("Signature mm:", w, h)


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


write(whole, "BirdyGo-Atlas-casquette-facade.stl")
