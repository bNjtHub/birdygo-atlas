import math
from pathlib import Path

import numpy as np
from manifold3d import CrossSection as C, Manifold as M

out = Path("micros/parabole/impression")
r = np.linspace(0, 125, 81)


def bowl(depth):
    poly = [(a, a * a / 250 - depth) for a in r] + [(a, a * a / 250) for a in r[::-1]]
    return C([poly]).revolve(256, 90)


def box(x, y, z, dx, dy, dz):
    return M.cube((dx, dy, dz)).translate((x, y, z))


def hole(height=25):
    return M.cylinder(height, 1.75, 1.75, 36)


deep = bowl(12)
q = bowl(2.4) + (deep ^ box(0, 0, -13, 3, 126, 80)) + (deep ^ box(0, 0, -13, 126, 3, 80))
for a in [40, 102]:
    z = a * a / 250 - 7
    q -= hole().rotate((0, 90, 0)).translate((-5, a, z))
    q -= hole().rotate((-90, 0, 0)).translate((a, -5, z))
# External tab straddles the dish rim with a flat seat at the focal plane.
pad = box(118, -7, 57, 20, 14, 5.5).rotate((0, 0, 45))
q += pad
for a in [123, 133]:
    pos = a / math.sqrt(2)
    q -= hole().translate((pos, pos, 45))
# Flat printable cantilever, with thinner tongue at the free end for the lav clip.
arm = box(7, -6, 0, 131, 12, 4) + box(-10, -5, 0, 18, 10, 2)
for a in [123, 133]:
    arm -= hole().translate((a, 0, -2))


# Clamp fits below the arm so capsule can be aligned with the focal plane.
def write(m, name):
    # Both support scripts extract this function from the AST.
    import struct

    from manifold3d import Mesh

    bb = m.bounding_box()
    m = m.translate(tuple(-n for n in bb[:3]))
    assert len(m.decompose()) == 1 and m.volume() > 0
    mesh = m.to_mesh()
    t = mesh.vert_properties[mesh.tri_verts, :3]
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    length = np.linalg.norm(n, axis=1)
    assert length.min() > 0
    dt = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    rec = np.zeros(len(t), dt)
    rec["n"] = n / length[:, None]
    rec["v"] = t
    p = out / name
    p.write_bytes(
        b"BirdyGo Atlas | D250 F62.5 | mm".ljust(80, b" ")
        + struct.pack("<I", len(t))
        + rec.tobytes()
    )
    u, ix = np.unique(
        np.frombuffer(p.read_bytes(), dt, offset=84)["v"].reshape(-1, 3),
        axis=0,
        return_inverse=True,
    )
    rebuild = M(Mesh(u, ix.reshape(-1, 3).astype("uint32")))
    assert len(rebuild.decompose()) == 1 and abs(rebuild.volume() - m.volume()) < 0.2
    print(name, m.bounding_box(), m.volume() / 1000)


write(q.rotate((0, -90, 0)), "BirdyGo-parabole-250-quart.stl")
write(arm, "BirdyGo-parabole-250-bras.stl")
