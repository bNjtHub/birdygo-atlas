"""One-piece TPU trial gasket and small closed coupon for the 1.5 mm lid gap."""

from pathlib import Path

import numpy as np
import trimesh as tm
from manifold3d import Manifold, Mesh

base = Path(__file__).resolve().parents[1] / "impression"


# Outer foot, outer crown, inner crown and inner foot. Both use a
# 0.60 mm root and a 0.55 mm contact land. Only the inclination changes.
LIPS = {"A": (9.85, 8.85, 8.30, 9.25), "B": (10.18, 8.68, 8.13, 9.58)}


def gasket(width, height, variant="A"):
    # The land is 4 mm wide. One inclined bead can flex into the free space.
    # Layer heights are 0.20 mm, then ten layers of 0.15 mm.
    # Each tuple is (corner radius, height) in the radial section.
    outer, top, inside, root = LIPS[variant]
    profile = [
        (7, 0),
        (11, 0),
        (11, 0.5),
        (outer, 0.5),
        (top, 1.7),
        (inside, 1.7),
        (root, 0.5),
        (7, 0.5),
    ]
    points = []
    for r, z in profile:
        ring = []
        for i, (sx, sy) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
            for a in np.linspace(i * np.pi / 2, (i + 1) * np.pi / 2, 17):
                ring.append(
                    [
                        (width / 2 - 11) * sx + r * np.cos(a),
                        (height / 2 - 11) * sy + r * np.sin(a),
                        z,
                    ]
                )
        points.extend(ring)
    n = len(ring)
    faces = []
    for k in range(len(profile)):
        h = (k + 1) % len(profile)
        for i in range(n):
            j = (i + 1) % n
            faces.extend([[k * n + i, k * n + j, h * n + j], [k * n + i, h * n + j, h * n + i]])
    part = tm.Trimesh(points, faces)
    assert part.is_volume and part.is_watertight and len(part.split()) == 1
    assert np.allclose(part.extents, [width, height, 1.7])
    solid = Manifold(Mesh(part.vertices.astype("float32"), part.faces.astype("uint32")))
    for z in np.arange(0.05, 1.7, 0.1):
        assert len(solid.slice(z).to_polygons()) == 2
    return part


if __name__ == "__main__":
    for w, h, name in [(76, 122, "09-Joint-TPU"), (32, 32, "gabarits/Test-joint-TPU")]:
        for variant in LIPS:
            obj = gasket(w, h, variant)
            suffix = "" if variant == "A" else f"-{variant}"
            obj.export(base / f"{name}{suffix}.stl")
            print(name, variant, obj.extents, round(obj.volume / 1000, 3))
