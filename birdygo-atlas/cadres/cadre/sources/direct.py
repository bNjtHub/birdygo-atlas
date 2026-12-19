"""Build the USB-C direct-feed meshes in backing-board coordinates (mm).
Run with numpy and manifold3d after installing controls.mjs dependencies.
"""

import itertools
import json
import math
import subprocess
from pathlib import Path

import manifold3d as m
import numpy as np

src = Path(__file__).parent
parts = json.loads(subprocess.check_output(["node", "controls.mjs"], cwd=src))
M = m.Manifold


def obj(key):
    v, t = parts[key]
    return M(m.Mesh(np.array(v, "f").reshape(-1, 3), np.array(t, "I").reshape(-1, 3)))


def block(x, y, z, X, Y, Z):
    return M.cube([X - x, Y - y, Z - z]).translate([x, y, z])


def pin(x, y, z, Z, r):
    return M.cylinder(Z - z, r, r, 40).translate([x, y, z])


def rounded(x, y, z, X, Y, Z, r):
    return M.batch_hull([pin(a, b, z, Z, r) for a in (x + r, X - r) for b in (y + r, Y - r)])


def data(o):
    assert o.status() == m.Error.NoError
    q = o.to_mesh()
    return [q.vert_properties.flatten().tolist(), q.tri_verts.flatten().tolist()]


# Back of the frame. Socket centre is estimated from mounting centres on EE02.
cx = 104.4 - 40.24 - 30.5 / 2
dx = cx - 32.7
dy = -128.8
a = obj("back").translate([dx, dy, 0.5])
top = a ^ block(-120, dy - 9.5, -1, 125, 0, 20)


def profile(z, Z, d=0):
    return rounded(-89 + d, -174 + d, z, 96 + dx - d, -137 - d, Z, 6 - d) + rounded(
        dx - 6 + d, -174 + d, z, dx + 96 - d, dy + 44 - d, Z, 6 - d
    )


slot = rounded(-77, -155, -4, 68, -145, 6, 2)
tab = rounded(-18, -189, -1, 18, -152, 21, 3)
tail = block(-100, -180, -1, 125, dy - 9.5, 20)
# Wing extends into top area only on the left.
extension = tail + block(-100, -180, -1, dx - 6, -120, 20)
floor = (profile(0.5, 3.5) ^ extension) - slot
walls = (profile(3.5, 14.9) - profile(2, 16, 2.2)) ^ extension
# Keep the inside edge of the wing closed to the left of the board.
b = (top + floor + walls) - tab
lid = profile(14.9, 17.1) - tab - rounded(dx + 66, dy + 34, 12, dx + 84, dy + 49, 19, 1.5)
for x, y in [(-83.5, -143), (dx + 90.8, dy - 14.5), (dx - 0.5, dy + 38.8), (dx + 90.8, dy + 38.8)]:
    if y < -140:
        b = (b + pin(x, y, 3, 14.9, 3.8)) - pin(x, y, 5.9, 16, 1.05)
    lid = lid - pin(x, y, 14, 18, 1.48) - pin(x, y, 16.1, 18, 3)

parts["lid"] = json.loads((src / "lid.json").read_text())
oldlid = obj("lid").translate([dx, dy, 0.5])
upper = block(-120, dy + 1, 0, 125, 0, 25)
# The engraving crosses the join and extends down to y = -2.63 on the donor lid.
upper += block(dx + 1, dy - 5, 16, dx + 89, dy + 10, 18)
lid = (lid - upper) + (oldlid ^ upper)
b = b.simplify(0.0001)
lid = lid.simplify(0.0001)


def strip(x, X, s, S):
    pts = [curve(t) for t in np.linspace(s, S, 120)]
    return M.batch_boolean(
        [
            M.batch_hull(
                [block(x, y - 0.07, z - 0.07, X, y + 0.07, z + 0.07) for y, z in pts[i : i + 2]]
            )
            for i in range(len(pts) - 1)
        ],
        m.OpType.Add,
    )


# Two tangent quarter turns with a straight section through the backing.
def curve(s):
    r = 4.5
    arc = r * math.pi / 2
    up = 13.25 - 2 * r
    a = min(arc, s) / r
    b = max(0, min(s - arc - up, arc)) / r
    return (
        -146.5 - r * math.sin(a) + r * (1 - math.cos(b)) + max(0, s - 2 * arc - up),
        -3.75 + r * (1 - math.cos(a)) + min(up, max(0, s - arc)) + r * math.sin(b),
    )


wide = strip(-71.3, 64.16, 0, 20)
tip = strip(cx - 15.25, cx + 15.25, 20, 29.75)
panel = block(-150, -200, -3, 150, 200, 0) - rounded(-77, -155, -4, 68, -145, 1, 1)
ant = rounded(69, -169.5, 3.51, 109, -149.5, 3.92, 0.8)
route = [
    [86.7, -117, 11.8],
    [92, -122, 12.7],
    [101, -128, 11.4],
    [100, -135, 10],
    [89, -140, 9.5],
    [81, -145, 9.2],
    [80, -152, 7],
    [84, -158, 5.3],
    [92, -159.5, 4.9],
]
cable = M.batch_boolean(
    [
        M.batch_hull([M.sphere(0.68, 16).translate(t) for t in (a, b)])
        for a, b in itertools.pairwise(route)
    ],
    m.OpType.Add,
)
clip = block(-5, -195, 0.5, 5, -153, 2.5) + block(-2.5, -163.5, 2.1, 2.5, -158.5, 3.1)

# EE02 V1.0, KiCad Edge.Cuts, board rotated to put the FPC at the bottom.
X, Y = dx + 11.95, dy + 30.90
holes = [
    (X + u, Y - v) for u, v in [(0, 36.205367), (0, 0), (74.903331, 0), (74.903331, 36.205367)]
]
x, y = holes[-1]
post = M.cylinder(2.7, 3.8, 2.65, 48).translate([x, y, 3.3]) + rounded(
    x - 1, y, 3.3, x + 1, y + 9, 4.3, 0.85
)
pilot = pin(x, y, 1.55, 6.1, 0.8) + M.cylinder(0.45, 0.8, 1.15, 44).translate([x, y, 5.7])
b = (b + post) - pilot


# Enclose both slot positions, including any intermediate offset.
def tabvol(x, r, z, Z):
    return pin(x, -82, z, Z, r) + block(x, -82 - r, z, 150, -82 + r, Z)


pocket = tabvol(103, 8, -0.2, 2.77)
reinforce = ((b ^ block(-100, -180, 1, 125, -75, 3.5)) ^ tabvol(103, 9, 0, 4)).translate(
    [0, 0, 0.47]
)
fitted = (b + reinforce) - pocket
assert fitted.status() == m.Error.NoError and len(fitted.decompose()) == 1

# Four blind pilot holes and a reinforced recess for the 290 x 390 backing.
for u, v in holes:
    assert (fitted ^ pin(u, v, 1.56, 6.01, 0.78)).volume() < 0.0001
    assert (fitted ^ pin(u, v, 5.8, 6, 2.55)).volume() > 3
assert (fitted ^ pocket).volume() < 0.0001

assert abs((block(69, -169.5, 3.3, 109, -149.5, 3.5) ^ b).volume() - 160) < 0.001
for shell in (b, fitted, lid, panel):
    assert len(shell.decompose()) == 1
    for obstacle in (wide, tip, ant, cable, clip):
        assert abs((shell ^ obstacle).volume()) < 0.0001
assert abs((fitted ^ lid).volume()) < 0.0001
assert abs((b ^ lid).volume()) < 0.0001
for key in ("key0", "key1", "key2", "key3", "slider", "grip", "lens"):
    control = obj(key).translate([dx, dy, 0.5])
    assert all(abs((control ^ shell).volume()) < 0.0001 for shell in (b, fitted, lid))
for x, y in [(-83.5, -143), (dx + 90.8, dy - 14.5), (dx - 0.5, dy + 38.8), (dx + 90.8, dy + 38.8)]:
    for shell in (b, fitted, lid):
        assert (shell ^ pin(x, y, 6, 17, 1.04)).volume() < 0.0001
        assert (shell ^ pin(x, y, 6, 17, 2.4)).volume() > 12
meshes = {
    "directBase": b,
    "base290": fitted,
    "directCover": lid,
    "flexWide": wide,
    "flexTip": tip,
    "directPanel": panel,
    "antenna": ant,
}
(src / "direct.json").write_text(
    json.dumps({**{k: data(v) for k, v in meshes.items()}, "route": route}, separators=(",", ":"))
)
