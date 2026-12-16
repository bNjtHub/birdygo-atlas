import struct
from collections import Counter
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold, Mesh
from PIL import Image, ImageDraw, ImageFont

out = Path("micros/parabole/impression")
record = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("attr", "<u2")])


def load(path):
    faces = np.frombuffer(path.read_bytes(), record, offset=84)["v"]
    points, index = np.unique(faces.reshape(-1, 3), axis=0, return_inverse=True)
    return Manifold(Mesh(points, index.reshape(-1, 3).astype("uint32")))


base = load(out / "BirdyGo-Atlas-abri-clip-cable.stl")
radius, focal = 27.5, 32
cx, cy, vertex = 43, 38, 12


def surface(r):
    return vertex + r * r / (4 * focal)


profile = [(0, 3.8), (radius, 3.8)] + [(r, surface(r)) for r in np.linspace(radius, 0, 50)]
dish = CrossSection([profile]).revolve(144).translate((cx, cy, 0))
for sx in (17, 87):
    assert (dish ^ Manifold.cylinder(80, 5, 5, 64).translate((sx, 58, 0))).is_empty()
assert dish.bounding_box()[3] < 72
part = base + dish
assert part.volume() > base.volume() and len(part.decompose()) == 1
mesh = part.to_mesh()
t = mesh.vert_properties[mesh.tri_verts, :3]
n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
length = np.linalg.norm(n, axis=1)
assert length.min() > 0
rows = np.zeros(len(t), dtype=record)
rows["n"] = n / length[:, None]
rows["v"] = t
p = out / "BirdyGo-Atlas-abri-parabolique.stl"
p.write_bytes(
    b"BirdyGo Atlas | D55 F32 | mm".ljust(80, b" ") + struct.pack("<I", len(t)) + rows.tobytes()
)
loaded = load(p)
assert (
    len(loaded.decompose()) == 1
    and loaded.volume() > 0
    and loaded.bounding_box() == base.bounding_box()
)
edges = Counter(
    (tuple(a), tuple(b)) for tri in rows["v"] for a, b in zip(tri, np.roll(tri, -1, axis=0))
)
assert all(k == 1 and edges[b, a] == 1 for (a, b), k in edges.items())
print(loaded.bounding_box(), len(t), round(surface(radius) - vertex, 2))

# Installed side view through the reflector axis. The tongue is offset from this plane.
im = Image.new("RGB", (880, 580), "#faf7ed")
d = ImageDraw.Draw(im)


def font(size, bold=False):
    for fontname in [
        ("segoeuib.ttf" if bold else "segoeui.ttf"),
        ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"),
    ]:
        try:
            return ImageFont.truetype(fontname, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def label(x, y, s, size=21, bold=False, col="#193942"):
    d.text((x, y), s, font=font(size, bold), fill=col)


def pt(depth, height):
    return (95 + 5 * depth, 490 - 5 * height)


def poly(points, color):
    d.polygon([pt(*v) for v in points], fill=color)


label(40, 22, "BirdyGo Atlas   /   Coupe du réflecteur", 30, True)
poly([(0, 0), (4, 0), (4, 80), (0, 80)], "#75868a")
poly([(0, 80), (78, 60.5), (78, 57.1), (0, 76.6)], "#465d63")
curve = [(surface(r), 42 + r) for r in np.linspace(-radius, radius, 81)]
poly([(4, 42 - radius)] + curve + [(4, 42 + radius)], "#76b9b9")
d.line([pt(*v) for v in curve], fill="#12686e", width=4)
focus = pt(vertex + focal, 42)
for h in (24, 60):
    hit = pt(surface(h - 42), h)
    d.line([pt(70, h), hit, focus], fill="#c08a30", width=2)
    ax, ay = pt(64, h)
    d.polygon([(ax - 6, ay), (ax + 3, ay - 4), (ax + 3, ay + 4)], fill="#c08a30")
d.ellipse((focus[0] - 6, focus[1] - 6, focus[0] + 6, focus[1] + 6), fill="#bb4b25")
d.line([focus, (532, focus[1])], fill="#bb4b25", width=2)
label(544, focus[1] - 17, "Centre de la capsule", 21, True)
label(544, focus[1] + 16, "32 mm du creux du bol", 19)
label(544, focus[1] + 46, "44 mm du mur", 19)
label(44, 520, "Coupe verticale dans l’axe du bol, ouverture vers le jardin.", 19)
im.save(out.parent / "vues" / "BirdyGo-Atlas-foyer-parabole.png")
