import base64
import json
import re
import xml.etree.ElementTree as ET
from itertools import combinations, pairwise
from pathlib import Path

import numpy as np
import trimesh as tm
from cord import route, tube
from manifold3d import CrossSection as C, Manifold as M, Mesh
from seal import LIPS, gasket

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

# Keep the original contact plane and screw stops. The two shoulders guide
# the 4 mm base without reducing the 0.2 mm nominal deflection of the lip.
SEAT = 36.5
DEPTH = 0.8
PLAY = 0.2
WALL = 1.2


def groove(width, height, z):
    # All four outlines share the same arc centres as the printed gasket.
    def contour(offset, low, high):
        return rect(width + 2 * offset, height + 2 * offset, 11 + offset, low, high - low)

    rim = contour(PLAY + WALL, z - 0.2, z + DEPTH) - contour(-4 - PLAY - WALL, z - 1, z + 2)
    channel = contour(PLAY, z - 0.5, z + 1.5) - contour(-4 - PLAY, z - 1, z + 2)
    return rim - channel


def check_fit(width, height, rim, z, variant):
    t = gasket(width, height, variant)
    joint = M(Mesh(t.vertices.astype("float32"), t.faces.astype("uint32"))).translate((0, 0, z))
    assert abs(joint.bounding_box()[-1] - z - 1.7) < 1e-5
    assert rim.min_gap(joint, 1) > 0.19
    for x, y in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        assert (rim ^ joint.translate([x * 0.18, y * 0.18, 0])).volume() < 1e-5
        assert (rim ^ joint.translate([x * 0.25, y * 0.25, 0])).volume() > 0.01

    return joint


def test_fixture():
    # Match the housing's .5 mm seat offset on a 0.2 mm PETG layer grid.
    # A 4 mm lid and four Ø3 x 10 rail screws leave 1.5 mm below each tip.
    seat, stops = 8.5, 10.0
    rim = groove(32, 32, seat)
    tray = rect(46, 46, 6, 0, seat) - rect(18, 18, 4, 2.4, 8)
    cover = rect(46, 46, 6, stops, 4)
    for x in (-17, 17):
        for y in (-17, 17):
            tray += pin(x, y, seat - 0.5, 3.25, 2)
            tray -= pin(x, y, 2.5, 1.25, 8)
            cover -= pin(x, y, 9, 1.8, 6)
            assert (cover ^ pin(x, y, stops, 1.5, 4)).volume() < 1e-6
            assert (tray ^ pin(x, y, 4, 1.24, 6)).volume() < 1e-6
    assert (tray ^ cover).volume() < 1e-6
    assert abs(tray.bounding_box()[-1] - stops) < 1e-6
    assert abs(rim.min_gap(cover, 2) - 0.7) < 0.001
    for variant in LIPS:
        loop = check_fit(32, 32, rim, seat, variant)
        assert (loop ^ tray).volume() < 1e-5
        assert abs((loop ^ cover).bounding_box()[2] - stops) < 1e-5
        assert abs(loop.bounding_box()[-1] - stops - 0.2) < 1e-5
    save(tray + rim, "gabarits/Test-rainure-PETG")
    save(cover, "gabarits/Test-couvercle-PETG")


test_fixture()

# Wall at Z=0, cables exit towards negative Y. Concentric inside corners
# support the entire inner shoulder down to the floor without overhangs.
back = rect(92, 130, 9, 0, SEAT) - rect(64, 110, 5, 3.2, 40)
rim = groove(76, 122, SEAT)
# Leave both removable inserts free to slide in. Only the two guide walls
# are interrupted, the gasket itself continues over both flat TPU lands.
for slot_x in (-3, 15):
    rim -= box(slot_x, -59, SEAT - 1, 12.6, 10, 3)
for variant in LIPS:
    check_fit(76, 122, rim, SEAT, variant)
assert (rim.translate((0, 0, -0.81)) - back).volume() < 0.001
back += rim
lid = rect(92, 130, 9, 38, 4)
seal = rect(76, 122, 11, 36.5, 1.5) - rect(68, 114, 7, 36, 3)
add(seal, gold, 6)
for side in [-1, 1]:
    ear = rect(18, 26, 6, 0, 4).translate([side * 49, 0, 0])
    back += ear - pin(side * 52, 0, -1, 2.4, 6)
    for y in [-54, -22, 18, 54]:
        x = side * 41.5
        back += pin(x, y, 36, 3.25, 2)
        back -= pin(x, y, 19, 1.25, 21)
        lid -= pin(x, y, 37, 1.8, 7)
        add(pin(x, y, 46 if y == -22 else 42, 3, 1.6), 0xABBCCC, 5 if y == -22 else 1)


def bore(x, y, z, r, length):
    return pin(0, 0, 0, r, length).rotate([90, 0, 0]).translate([x, y, z])


# Drop the leads into open slots before fitting the continuous lid gasket.
def channel(x, radius, y, length, top):
    return bore(x, y, 14.6, radius, length) + box(
        x, y - length / 2, 14.6, 2 * radius, length, top - 14.6
    )


def grommet(x, radius, free=False):
    # The installed envelope omits the small interference of the printed part.
    top = 36.65 if free else 36.5
    stem = channel(x, 6.05 if free else 6, -55, 10, top)
    flange = channel(x, 7.5, -53, 2, top)
    return (stem + flange) - bore(x, -52, 14.6, radius - (0.1 if free else 0), 15)


cords = M()
inserts = []
for x, radius, name, group in [(-3, 1.8, "04-TPU-Micro-3_6", 13), (15, 2.5, "05-TPU-Alim-5", 7)]:
    back -= channel(x, 6, -54, 12, 40)
    insert = grommet(x, radius)
    inserts.append(insert)
    add(insert, 0x587AE4 if group == 13 else cyan, group)
    save(grommet(x, radius, True).rotate([-90, 0, 0]), name)
    cords += bore(x, -32, 14.6, radius, 41)
# The gasket foot sits on the case and both fitted inserts all the way around.
foot = rect(76, 122, 11, SEAT - 0.15, 0.14) - rect(68, 114, 7, SEAT - 1, 2)
assert (foot - (back + inserts[0] + inserts[1])).volume() < 0.001
assert (rim ^ lid).volume() < 0.001
assert abs(rim.min_gap(lid, 2) - 0.7) < 0.001
save(back ^ box(6, -59, -1, 42, 18, 40), "gabarits/Test-PETG-passe-cables")

# Removable cable deck, supported at four corners above the PCB.
deck = rect(63, 86, 5, 20.5, 2).translate([0, 5, 0])
deck -= rect(33, 62, 12, 20, 4).translate([0, 5, 0])
# Bell mouth with radiused sides to route both leads away from the USB shells.
deck -= M.batch_hull(
    [rect(w, 10, 4, 19, 5).translate([0, y, 0]) for w, y in [(43, -37), (33, -22)]]
)
for x in [-26, 26]:
    for y in [-32, 39]:
        back += pin(x, y, 3, 3.5, 17.5)
        back += pin(x, y, 20, 1.9, 4)
        deck += pin(x, y, 22, 3.8, 15.5)
        deck -= pin(x, y, 19, 2.25, 20)
for side in [-1, 1]:
    for x in [17.9, 29.5]:
        deck -= box(side * x, 3, 19, 2, 6, 5)
# The third soft tie secures the outer turns before the cable exits the enclosure.
for x in [-17.9, -29.5]:
    deck -= box(x, 13, 19, 2, 5, 5)
add(deck, 0x597D96, 12)
# Draw the checked, continuous route instead of six disconnected rings.
wire, _ = route()
cord_mesh = tube(wire)
parts.append([12, 0x192939, base64.b64encode(cord_mesh.astype("<f4").tobytes()).decode()])

# Common fasteners outside the gasket. Form the pitch before drilling.
roof = box(0, -8.6, 42, 92, 3.2, 58) + box(0, -17.5, 42, 92, 21, 4)
for side in [-1, 1]:
    roof += M.batch_hull([box(side * 29, -26, 44, 3, 38, 2), box(side * 29, -15, 98, 3, 16, 2)])
pitch = np.array([[1.0, 0, 0, 0], [0, 1, -0.1, 4.2], [0, 0, 1, 0]])
# Rounded front corners, unchanged mounting holes and 10% pitch.
nose = M.batch_hull(
    [pin(0, 0, 0, 6, 3.2).rotate([90, 0, 0]).translate([x, -7, 114]) for x in [-40, 40]]
    + [box(0, -8.6, 98, 92, 3.2, 1)]
)
# Drip break on the underside, leaving 2.4 mm of roof above it.
roof = (roof + nose - box(0, -9.9, 116.5, 100, 1, 1.4)).transform(pitch)
for side in [-1, 1]:
    roof -= pin(side * 41.5, -22, 41, 1.85, 7)

cy = -49
mic_radius = 6.05


def block(x, y, z, w, h, d, r=1):
    return rect(w, h, r, z, d).translate([x, y, 0])


frame = block(-9, -34, 69, 5.4, 46, 6, 2)
frame += M.batch_hull([box(-9, -12, 68, 17, 2, 8), box(-9, -23, 69, 5.4, 2, 6)])
for i in [-1, 1]:
    frame += block(1, cy + i * 8.6, 69, 25, 4.6, 6, 1.3)
    frame += block(9.8, cy + i * 8.6, 67.1, 10.6, 4.6, 8.1, 1)
frame += block(-7, cy, 66.5, 5, 10, 1.3) + box(-9, cy, 67, 3, 10, 3)
# small locating rib in the assumed groove
frame += box(0, cy - 7.5, 74, 6, 2, 3.5) + box(0, cy - 6.4, 76.5, 6, 1.4, 1)
# A removable 2 x 8 mm plastic screw passes through the long slot. Fit from
# the wall side. Clearance in the rear wall, pilot in the front wall only.
frame -= box(9.8, -47, 69.45, 6.4, 24, 4.1)
frame -= pin(9.8, -39.65, 66, 1.2, 5) + pin(9.8, -39.65, 71, 0.8, 6)
# Only the threaded end cuts into the pilot. Check clearance up to the pilot face.
stop = pin(9.8, -39.65, 67.1, 1, 6.45) + pin(9.8, -39.65, 65.5, 1.95, 1.6)
add(stop + pin(9.8, -39.65, 73.5, 1, 1.6), 0xABBCCC, 5)
gate = block(9.8, -48, 69.8, 5.7, 20.9, 3.4, 0.6) + block(10, cy + 12.25, 69.8, 10, 2.7, 5.3, 1.2)
for x in [7, 9, 11, 13]:
    gate += block(x, cy + 12.25, 74.9, 0.85, 1.9, 0.7, 0.4)
gate -= block(9.8, -47.9, 69, 2.9, 19.5, 5, 0.9)
hood = roof + frame
for obj in [frame, hood, gate]:
    assert mesh(obj).is_volume and len(mesh(obj).split()) == 1
add(roof, ink, 5)
add(frame, 0x10AC9A, 10)
add(gate, 0xFF9825, 11)

# Dimensions other than the diameter are illustrative.
body = pin(0, cy, 68, mic_radius, 8) + pin(0, cy, 76, 5.5, 2) + pin(0, cy, 78, mic_radius, 5)
body -= pin(0, cy, 82.5, 4.2, 1)
jaw = box(0, cy - 15, 59, 6, 36, 2) + box(0, cy - 14, 65, 6, 34, 2) + pin(0, cy, 58, 4, 10)
jaw += pin(0, cy, 54, 2.2, 5) + box(0, cy - 9, 60, 6, 3, 6)
add(jaw + body, 0x263645, 3)
add(pin(0, cy, 82.5, 4.1, 0.2), gold, 3)
foam = (
    M.sphere(21, 48).scale((1, 1, 0.85)).translate([0, cy, 90])
    - box(0, cy, 45, 50, 50, 30.5)
    - body
    - box(0, cy, 74, 15, 18, 4)
)
add(foam, 0x435262, 9)
# Compact outside loop for the assembly view. See cables.py for the full lead.
points = [
    M.sphere(1.8, 16).translate([0, cy - 9 + 9 * np.cos(t), 54 - 9 * np.sin(t)])
    for t in np.linspace(0, np.pi / 2, 13)
]
points += [
    M.sphere(1.8, 16).translate([-3 * t / np.pi, -80 - 15.2 * np.sin(t), 29.8 + 15.2 * np.cos(t)])
    for t in np.linspace(0, np.pi, 25)
]
loop = bore(-3, -65, 14.6, 1.8, 15)
for a, b in pairwise(points):
    loop += M.batch_hull([a, b])
add(loop, 0x182634, 3)
assert (hood ^ loop).volume() < 0.001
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
    bar = rect(2.4, h * 0.39, 1.2, 41.4, 1).translate([(i - 4) * 5, 5, 0])
    lid -= bar
    add(rect(2.35, h * 0.39, 1.15, 41.41, 0.1).translate([(i - 4) * 5, 5, 0]), cyan, 1)
add(lid, ink, 1)
# Adjustable board envelope. Centre of plugs faces negative Y
W, L = 28, 57
Z = 11.6
ESP_THICKNESS = 1.55
ESP_FACE = Z + ESP_THICKNESS

# Rigid shoulders react against the PCB edge. The two identical retainers
# seat on the side walls so screw torque cannot bend the board.
seat = ESP_FACE + 0.30
mount = M()
rails = []
for side in [-1, 1]:
    edge = 8 + side * W / 2
    mount += box(edge - side * 2.7, 10, 3, 4, 50, Z - 3)
    mount += box(edge - side * 3, 43.25, 3, 6, 4, seat - 3)
    mount += box(edge + side * 3.9, 8, 3, 7.2, 44, seat - 3)
    mount += box(edge + side * 0.95, -18.25, 3, 3.7, 4, seat - 3)
    mount += box(edge + side * 1.55, -15, 3, 2.5, 3, seat - 3)
    x = edge + side * 3.9
    rail = rect(9.4, 43, 2, seat, 3.2).translate([edge + side * 2.3, 8, 0])
    # Relieve the pad row but leave a narrow seating land at the PCB edge.
    rail -= box(edge - side * 1.65, 8, seat - 0.5, 2.5, 46, 0.9)
    for i in range(22):
        pad = pin(edge - side * 1.4, -13.7 + 2.54 * i, ESP_FACE, 0.59, 0.4)
        assert rail.min_gap(pad, 1) >= 0.29
    for y in [-7, 23]:
        mount -= pin(x, y, 5, 1.25, 12)
        rail -= pin(x, y, seat - 1, 1.8, 6)
        add(pin(x, y, seat + 3.2, 2.85, 1.8), 0xB8CAD4, 4)
    rails.append(rail)
    add(rail, cyan, 4)
# Web under the plug clearances ties both USB stops to the base.
mount += box(8, -18.25, 3, 32, 4, 5.4)

back += mount
add(back, base)
board = box(8, -16 + L / 2, Z, W, L, ESP_THICKNESS)
add(board, 0x16212D, 2)
add(box(8, 25, ESP_FACE, 18, 18, 2), 0xABBCCC, 2)
for x in [1, 15]:
    add(box(x, -12, ESP_FACE, 9, 10, 3.4), 0xBBC5C6, 2)
for x in [-4.6, 20.6]:
    for i in range(22):
        add(pin(x, -13.7 + 2.54 * i, ESP_FACE, 0.59, 0.4), gold, 2)
add(box(15, -24, Z - 0.5, 10, 15, 7), 0x192230, 2)
add(pin(0, 0, 0, 2.5, 72).rotate([90, 0, 0]).translate([15, -31, 14.6]), 0x192230, 2)
for x in [3, 13]:
    add(box(x, 1, ESP_FACE, 4.4, 4.4, 1), 0x8895A4, 2)
    add(pin(x, 1, ESP_FACE + 1, 1.42, 0.8), 0x242936, 2)
add(box(1, -24, Z - 0.5, 11, 15, 7), 0x202C38, 2)


plugs = box(8, -30, 9, 25.6, 28, 11)
solids = [
    back,
    lid,
    seal,
    hood,
    *inserts,
    board,
    plugs,
    cords,
    jaw,
    foam,
    body,
    *rails,
    deck,
    gate,
]
for i, j in combinations(range(len(solids)), 2):
    if (i, j) == (7, 8):
        continue
    overlap = (solids[i] ^ solids[j]).volume()
    assert overlap < 0.001, (i, j, overlap)
for insert in inserts:
    for dz in range(31):
        assert (back ^ insert.translate([0, 0, dz])).volume() < 0.001
    assert (back ^ insert.translate([0, -0.5, 0])).volume() > 1

# Validate both directions of axial retention and the lift limit.
for delta in (-0.4, 0.4):
    assert (mount ^ board.translate([0, delta, 0])).volume() > 0.3
for rail in rails:
    assert (rail ^ board.translate([0, 0, 0.4])).volume() > 1
    assert (rail ^ box(8, 12, ESP_FACE, 23, 56, 6)).volume() < 0.001
save(rails[0].rotate([180, 0, 0]), "06-Rail-ESP32-x2")
save(back, "01-Cuve")
save((mount + box(8, 12, 0, 46, 70, 3.2)), "gabarits/Test-ESP32")


# Keep the existing cover, mounting posts and cable saddles on the first print.
def original(name):
    t = tm.load(OUT.parents[1] / "station-audio-v1/impression" / (name + ".stl"))
    return M(Mesh(np.array(t.vertices, dtype="float32"), np.array(t.faces, dtype="uint32")))


old = original("01-Dos-clips") - box(8, 12, 3.2, 34, 62, 16)
replacement = old + mount
cover = original("02-Facade-Atlas").rotate([180, 0, 0]).translate([0, 0, 42])
for part in [board, plugs, *rails]:
    assert (replacement ^ part).volume() < 0.001
assert (replacement ^ pin(-14, -20, 3.21, 5, 42)).volume() < 0.001
assert (cover ^ (mount + rails[0] + rails[1])).volume() < 0.001
(OUT / "reparation").mkdir(exist_ok=True)
save(replacement, "reparation/Dos-original-renforce")

save(lid.translate([0, 0, -38]), "02-Facade")
angle = -90 - np.degrees(np.arctan(0.1))
save(hood.rotate([angle, 0, 0]), "03-Casquette")
save(gate, "07-Tirette")
save(deck, "08-Plateau-cable")
coupon = hood ^ box(0, -36, 64, 37, 56, 16)
save(coupon.rotate([angle, 0, 0]), "gabarits/Test-station-audio-12_1")

# Restore the first hood to assembly coordinates and keep its existing tabs.
first = original("03-Visiere-pince").translate([0, 0, 11]).rotate([90, 0, 0])
first -= box(0, -27, 53, 18, 26.42, 10)

first += frame

micro = body + jaw
assert (stop ^ (hood + micro + foam)).volume() < 0.001
assert (gate.translate([0, 17.2, 0]) ^ stop).volume() > 0.001
for dy in np.linspace(0, 17, 69):
    assert (gate.translate([0, dy, 0]) ^ stop).volume() < 0.001
# With the screw out the gate must still be removable.
for dy in np.linspace(0, 21, 43):
    assert ((gate.translate([0, dy, 0])) ^ (hood + first + micro)).volume() < 0.001, dy
for dx in np.linspace(0, 30, 61):
    assert (
        micro.translate([dx, 0, 0]) ^ (hood + first + stop + gate.translate([0, 16, 0]))
    ).volume() < 0.001, dx
for dx in range(19):
    assert (loop.translate([dx, 0, 0]) ^ hood).volume() < 0.001
for d in [[0, 0, 1], [0, 0, -1], [2, 0, 0], [0, -1, 0]]:
    assert (micro.translate(d) ^ (hood + gate)).volume() > 0.001, d

assert (first ^ (jaw + body + foam + loop)).volume() < 0.001
save(first.rotate([-90, 0, 0]), "reparation/Visiere-originale-12_1")
for path in OUT.rglob("*.stl"):
    if "AMS-4" in path.parts:
        continue
    t = tm.load(path)
    assert t.is_watertight and t.is_volume and len(t.split()) == 1 and t.area_faces.min() > 0, path
    print(path.name, len(t.faces))

viewer = (HERE / "viewer.html").read_text(encoding="utf8")
library = (HERE.parents[2] / "sources/three.min.js").read_text(encoding="utf8").strip()
html = viewer.replace("__THREE__", library).replace("__PARTS__", json.dumps(parts))
(OUT.parent / "vues" / "Atlas-station-audio.html").write_text(html, encoding="utf8", newline="\n")
