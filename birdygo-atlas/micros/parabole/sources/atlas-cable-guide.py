import struct
from collections import Counter
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold, Mesh

out = Path("micros/parabole/impression")
dtype = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("att", "<u2")])


def read(path):
    return np.frombuffer(path.read_bytes(), dtype=dtype, offset=84)["v"]


def solid(tris):
    v, i = np.unique(tris.reshape(-1, 3), axis=0, return_inverse=True)
    return Manifold(Mesh(v.astype("f4"), i.reshape(-1, 3).astype("uint32")))


base = solid(read(Path("micros/agptek/impression/BirdyGo-Atlas-casquette-facade.stl")))
# Cross-section in X/build Z. Sloping shoulders brace the stem and round the free nose.
profile = [
    (-5, 3.8),
    (-1.9, 3.8),
    (-1.9, 7.8),
    (-1, 8.7),
    (1.8, 8.7),
    (2.4, 9.3),
    (2.4, 10.1),
    (1.5, 10.8),
    (-2.8, 10.8),
    (-4.2, 9.4),
    (-4.2, 5),
]


def hook(y, side):
    section = CrossSection([profile]).extrude(4.0)
    return section.transform([[side, 0, 0, 77], [0, 0, -1, y], [0, 1, 0, 0]])


part = base + hook(42, 1) + hook(54, -1)
assert len(part.decompose()) == 1 and part.volume() > base.volume()
# Clearance test with a 3.5 mm cable following the installed vertical run.
cable = Manifold.cylinder(23, 1.75, 1.75, 96).rotate((-90, 0, 0)).translate((77, 35, 6.1))
assert (part ^ cable).is_empty()
mesh = part.to_mesh()
t = mesh.vert_properties[mesh.tri_verts, :3]
n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
lengths = np.linalg.norm(n, axis=1)
assert lengths.min() > 0
rows = np.zeros(len(t), dtype=dtype)
rows["v"] = t
rows["n"] = n / lengths[:, None]
path = out / "BirdyGo-Atlas-abri-clip-cable.stl"
path.write_bytes(
    b"BirdyGo Atlas | guide cable | mm".ljust(80, b" ") + struct.pack("<I", len(t)) + rows.tobytes()
)
tris = read(path)
edges = Counter((tuple(a), tuple(b)) for tri in tris for a, b in zip(tri, np.roll(tri, -1, axis=0)))
assert all(v == 1 and edges[b, a] == 1 for (a, b), v in edges.items())
print(part.bounding_box(), len(t), path.stat().st_size)
