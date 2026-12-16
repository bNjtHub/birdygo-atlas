import struct
from collections import Counter
from pathlib import Path

import numpy as np
from manifold3d import Manifold as M


# Coordinates at the wall: x across, y outwards, z up.
def hull(points):
    return M.hull_points(np.asarray(points, dtype=np.float64))


def block(x, y, z, dx, dy, dz):
    return M.cube((dx, dy, dz)).translate((x, y, z))


# Rounded lower corners on the mounting plate.
plate = hull(
    [
        (x, y, z)
        for x, z in [(-52, 5), (-47, 0), (47, 0), (52, 5), (52, 80), (-52, 80)]
        for y in (0, 4)
    ]
)


def top(y):
    return 80 - 0.25 * y


roof = hull(
    [
        (x, y, top(y) - d)
        for x, y in [(-52, 0), (52, 0), (52, 73), (47, 78), (-47, 78), (-52, 73)]
        for d in (0, 3.4)
    ]
)
part = plate + roof
for x in (-50, 47):
    part += hull([(a, y, z) for a in (x, x + 3) for y, z in [(2, 42), (2, 79), (62, 63.8)]])
# Central tongue extends from the wall. The free tip is thin and chamfered.
tongue = hull(
    [
        (x, y, z)
        for x in (-1, 1)
        for y, z in [(3, 28), (42, 28), (46, 31), (46, 39), (42, 42), (3, 42)]
    ]
)
part += tongue
part += hull(
    [(x, 3, z) for x in (-3.5, 3.5) for z in (26, 44)]
    + [(x, 13, z) for x in (-1, 1) for z in (28, 42)]
)
for x in (-35, 35):
    part -= M.cylinder(8, 2.4, 2.4, 48).rotate((-90, 0, 0)).translate((x, -1, 22))
# Print orientation: rear face flat on bed, Y out of wall becomes build Z.
part = part.rotate((90, 0, 0)).translate((52, 80, 0))
mesh = part.to_mesh()
verts = mesh.vert_properties[:, :3].astype("<f4")
tris = verts[mesh.tri_verts]
path = Path("micros/agptek/impression/casquette-AGPTEK-murale.stl")
with path.open("wb") as out:
    out.write(b"AGPTEK wall canopy | millimeters | mounting face on bed".ljust(80, b" "))
    out.write(struct.pack("<I", len(tris)))
    for tri in tris:
        normal = np.cross(tri[1] - tri[0], tri[2] - tri[0])
        normal /= np.linalg.norm(normal)
        out.write(struct.pack("<12fH", *normal, *tri.flatten(), 0))
# Round-trip check the actual STL, including paired, oppositely wound edges.
data = np.frombuffer(
    path.read_bytes(),
    dtype=np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("att", "<u2")]),
    offset=84,
)
edges = Counter((tuple(a), tuple(b)) for t in data["v"] for a, b in zip(t, np.roll(t, -1, axis=0)))
assert all(n == 1 and edges[b, a] == 1 for (a, b), n in edges.items())
assert (
    len(part.decompose()) == 1 and part.volume() > 0 and path.stat().st_size == 84 + 50 * len(tris)
)
print(path, len(tris), part.bounding_box(), part.volume())
