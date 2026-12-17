import base64
import json
import re
import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path

import numpy as np
import trimesh as tm
from manifold3d import CrossSection as C, Manifold as M

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "impression"
for directory in ("gabarits",):
    (OUT / directory).mkdir(parents=True, exist_ok=True)


def box(x, y, z, w, h, d):
    return M.cube([w, h, d]).translate([x - w / 2, y - h / 2, z])


def pin(x, y, z, r, h):
    return M.cylinder(h, r, -1, 64).translate([x, y, z])


def rect(w, h, r, z, d):
    return M.batch_hull(
        [pin(i * (w / 2 - r), j * (h / 2 - r), z, r, d) for i in [-1, 1] for j in [-1, 1]]
    )


def mesh(m):
    a = m.to_mesh()
    return tm.Trimesh(a.vert_properties[:, :3], a.tri_verts)


def save(m, name):
    t = mesh(m)
    assert t.is_volume and len(t.split()) == 1 and t.is_watertight
    print(name, t.extents, t.volume / 1000)
    t.apply_translation([0, 0, -t.bounds[0, 2]])
    t.export(OUT / (name + ".stl"))


# World coordinates. Wall at Z=0, top at Y=67.
back = rect(70, 114, 7, 0, 3.2)
lid = rect(76, 120, 10, 0, 42) - rect(71, 115, 7.5, -1, 40.2)
for x in [-28, 28]:
    for y in [-50, 50]:
        back += pin(x, y, 3, 5, 36.2) + M.cylinder(4, 7, 5, 48).translate([x, y, 3])
        back -= pin(x, y, 23, 1.25, 18)
        lid -= pin(x, y, 38, 1.8, 5)
for y in [-20, 50]:
    back -= pin(-14, y, -1, 2.4, 6)
parts = []


def add(m, c, group=0):
    t = mesh(m)
    parts.append(
        [group, c, base64.b64encode(np.array(t.triangles, dtype="float32").tobytes()).decode()]
    )


p = ET.parse(OUT.parents[2] / "logos/BirdyGo-Atlas-incrustation.svg").getroot()[1].get("d")
contours = [
    np.array(re.findall(r"-?[0-9.]+", a), float).reshape(-1, 2) for a in p.split("Z") if a.strip()
]
cs = C(contours).simplify(0.026)
cyan = 0x16CEBB
ink = 0x163550
base = 0x345975
gold = 0xE6B659
# Each saddle extends into the bottom edge. The cover drops over both cords.
guides = M()
cords = M()
for x, diameter in [(1, 3.6), (15, 5.0)]:
    width = diameter + 4.4
    axis = 14.6
    radius = diameter / 2 + 0.35
    bore = pin(0, 0, 0, radius, 18).rotate([90, 0, 0]).translate([x, -46, axis])
    cords += pin(0, 0, 0, diameter / 2, 24).rotate([90, 0, 0]).translate([x, -43, axis])
    foot = box(x, -54.85, 0, width, 9.7, axis)
    cheeks = box(x, -53.4, axis - 1, width, 6.8, 5)
    slot = box(x, -55, axis, 2 * radius, 12, 6)
    guides += (foot + cheeks) - bore - slot
    lid -= box(x, -59, -1, width + 0.7, 6, axis + 1.35) + bore
add(guides, cyan, 4)

# The rear flange seats in a shallow recess. Print the roof against the bed.
lid -= box(0, -19, 41.4, 48.6, 16.6, 1)
hood = box(0, -12.4, 41.4, 48, 2.8, 45)
hood += box(0, -19, 41.4, 48, 16, 2.6)
for side in [-1, 1]:
    hood += M.batch_hull(
        [box(side * 22.8, -23, 44, 2.4, 24, 1), box(side * 22.8, -15, 85, 2.4, 8, 1.4)]
    )
hood += box(0, -25, 56, 16, 25, 2)
for z in [55, 59]:
    hood += M.batch_hull([box(0, -14, z, 16, 1, 2), box(0, -18, 56.5, 16, 1, 1)])
add(hood, ink, 5)


# The tabs print flat with the roof. Keep the catches deep enough for the
# full beam length to flex before the hooks meet the ramps.
def profile(points, top=-11, depth=10):
    return (
        C([np.array(points, dtype=float)]).extrude(depth).rotate([90, 0, 0]).translate([0, top, 0])
    )


spring = profile(
    [
        (15.4, 25),
        (16.5, 25),
        (18.05, 28),
        (18.05, 28.7),
        (16.8, 28.7),
        (16.8, 40.4),
        (17.35, 41.55),
        (14.85, 41.55),
        (15.4, 40.4),
    ]
)
catch = profile(
    [(17.2, 29), (21.5, 29), (21.5, 39.6), (18.85, 39.6), (18.85, 31.8), (17.2, 30.15)], -10.5, 11
)
stops = M()
for side in [-1, 1]:
    tab = spring if side == 1 else spring.mirror((1, 0, 0))
    stop = catch if side == 1 else catch.mirror((1, 0, 0))
    lid -= box(side * 16.05, -16, 38.8, 5.2, 10.8, 4)
    stops += stop
    hood += tab
    add(tab, cyan, 5)
    add(stop, gold, 1)
    # Verify retention at rest and the withdrawal path with a deflected tip.
    assert (tab.translate([0, 0, 1]) ^ stop).volume() > 0.1
    bent = tab.transform(
        np.array(
            [[1, 0, side * 0.09, -side * 0.09 * 41.4], [0, 1, 0, 0], [0, 0, 1, 0]], dtype=float
        )
    )
    for step in range(36):
        assert (bent.translate([0, 0, step * 0.5]) ^ (lid + stop)).volume() < 0.001

add(box(0, -12.4, 86.4, 48, 1.4, 0.12), cyan, 5)
# Indicative clip and foam windscreen. The cable runs outside the lid.
add(box(0, -30, 53, 8, 19, 2) + box(0, -30, 59, 8, 19, 2) + box(0, -40, 53, 8, 3, 8), 0x242F3B, 3)
add(M.sphere(11, 48).scale((1, 1.25, 1)).translate([0, -31, 71]), 0x233141, 3)
# The free loop allows rainwater to drip below the cable entry.
points = [
    M.sphere(1.5, 16).translate([t / np.pi, -73 - 22.7 * np.sin(t), 37.3 + 22.7 * np.cos(t)])
    for t in np.linspace(0, np.pi, 25)
]
loop = pin(0, 0, 0, 1.5, 33).rotate([90, 0, 0]).translate([0, -40, 60])
for a, b in pairwise(points):
    loop += M.batch_hull([a, b])
add(loop, 0x182634, 3)
# Logo, 0.6 mm deep
for part in cs.decompose():
    x, y, _, _ = part.bounds()
    shape = part.mirror((0, 1)).scale((0.825, 0.825)).translate((-32.67, 36))
    lid -= shape.extrude(0.8).translate([0, 0, 41.4])
    add(
        shape.extrude(0.12).translate([0, 0, 41.41]),
        cyan if x < 28 else (gold if y > 14 else 0xFFF8EA),
        1,
    )
for i, h in enumerate([6, 13, 22, 12, 30, 19, 8, 14, 6]):
    bar = rect(2.4, h * 0.39, 1.2, 41.4, 1).translate([(i - 4) * 5, 1, 0])
    lid -= bar
    add(rect(2.35, h * 0.39, 1.15, 41.41, 0.1).translate([(i - 4) * 5, 1, 0]), cyan, 1)
add(lid, ink, 1)
lid += stops
for x in [-28, 28]:
    for y in [-50, 50]:
        add(pin(x, y, 42, 3, 1.4), 0x92A1AA, 1)
# Adjustable board envelope. Centre of plugs faces negative Y
W, L = 28, 57
Z = 11.6
ESP_THICKNESS = 1.55
ESP_FACE = Z + ESP_THICKNESS
for x in [1, 15]:
    back += box(x, 8, 3, 5, 43, Z - 3)
for i in [-1, 1]:
    edge = 8 + i * W / 2
    back += box(edge - i * 2.7, -16 + L + 1.25, 3, 5, 2, Z - 0.6)
    back += box(edge - i * 0.53, -17.25, 3, 0.88, 2, Z - 0.9)
    back += box(edge + i * 1.25, 9, 3, 2, 14, Z - 1.6)
add(back, base)


def latch(x, y, z, sign, w, h, reach, top, t):
    shank = box(x + sign * t / 2, y, z, t, w, h - z + 0.1)
    ledge = box(x + sign * (t - reach) / 2, y, h, t + reach, w, 0.26)
    nose = box(x + sign * (t - 0.35), y, h + top - 0.12, 0.7, w, 0.12)
    return shank + M.batch_hull([ledge, nose])


for i in [-1, 1]:
    for y in [-7, 21]:
        clip = latch(8 + i * (W / 2 + 0.24), y, 3, i, 6, ESP_FACE + 0.25, 0.88, 2.2, 1.35)
        clip += M.batch_hull(
            [
                box(8 + i * (W / 2 + 1.39), y, 3, 2.3, 6, 0.25),
                box(8 + i * (W / 2 + 0.92), y, 4.6, 1.3, 6, 0.25),
            ]
        )
        add(clip, cyan, 4)
        back += clip
board = box(8, -16 + L / 2, Z, W, L, ESP_THICKNESS)
add(board, 0x16212D, 2)
add(box(8, 25, ESP_FACE, 18, 18, 2), 0xABBCCC, 2)
for x in [1, 15]:
    add(box(x, -12, ESP_FACE, 9, 10, 3.4), 0xBBC5C6, 2)
for x in [-4.6, 20.6]:
    for i in range(22):
        add(pin(x, -13.7 + 2.54 * i, ESP_FACE, 0.59, 0.4), gold, 2)
add(box(15, -24, Z - 0.5, 10, 15, 7), 0x192230, 2)
add(pin(0, 0, 0, 2, 52).rotate([90, 0, 0]).translate([15, -31, 14.6]), 0x192230, 2)
for x in [3, 13]:
    add(box(x, 1, ESP_FACE, 4.4, 4.4, 1), 0x8895A4, 2)
    add(pin(x, 1, ESP_FACE + 1, 1.42, 0.8), 0x242936, 2)
add(box(1, -24, Z - 0.5, 11, 15, 7), 0x202C38, 2)
add(pin(0, 0, 0, 1.5, 42).rotate([90, 0, 0]).translate([1, -31, 14.6]), 0x202C38, 2)

back += guides
assert (back ^ cords).volume() < 0.001
for dz in range(23):
    cap = lid.translate([0, 0, dz])
    assert (cap ^ guides).volume() < 0.001
    assert (cap ^ cords).volume() < 0.001
plugs = box(8, -30, 9, 25.6, 27, 11)
for a, b in [
    (back, board),
    (back, lid),
    (lid, hood),
    (back, hood),
    (board, hood),
    (plugs, hood),
    (back, plugs),
    (lid, plugs),
    (back, pin(-14, -20, 3.2, 5, 45)),
    (hood, pin(-14, -20, 3.2, 5, 5)),
]:
    assert (a ^ b).volume() < 0.001
save(back, "01-Dos-clips")
save(lid.rotate([180, 0, 0]), "02-Facade-Atlas")
save(hood.rotate([-90, 0, 0]), "03-Visiere-pince")

save(back ^ box(8, 13, -1, 34, 65, 21), "gabarits/Test-ESP32")
save(box(0, 0, 0, 16, 25, 2), "gabarits/Test-pince")
# Keep the tab spacing and printing orientation in the small fit test.
sample_lid = lid ^ box(0, -18.5, 23, 54, 22, 21)
sample_hood = hood ^ box(0, -19, 23, 48, 16, 21)
save(sample_lid.rotate([180, 0, 0]), "gabarits/Test-capot")
save(sample_hood.rotate([-90, 0, 0]), "gabarits/Test-clips-visiere")
for path in OUT.rglob("*.stl"):
    t = tm.load(path)
    assert t.is_watertight and t.is_volume and len(t.split()) == 1 and t.area_faces.min() > 0, path
    print(path.name, len(t.faces))

viewer = (HERE / "viewer.html").read_text(encoding="utf8")
library = (HERE.parents[2] / "sources/three.min.js").read_text(encoding="utf8").strip()
html = viewer.replace("__THREE__", library).replace("__PARTS__", json.dumps(parts))
(OUT.parent / "vues" / "Atlas-station-audio-v1.html").write_text(
    html, encoding="utf8", newline="\n"
)
