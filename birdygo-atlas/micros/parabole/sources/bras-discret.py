import ast
from pathlib import Path

import numpy as np
from manifold3d import CrossSection as C, Manifold as M

source = ast.parse(
    Path("micros/parabole/sources/atlas-parabole-250.py").read_text(encoding="utf-8-sig")
)
for node in source.body:
    if isinstance(node, ast.FunctionDef) and node.name == "write":
        exec(compile(ast.Module(body=[node], type_ignores=[]), "<stl-writer>", "exec"))
out = Path("micros/parabole/impression")


def disk(x, z, r):
    return C.circle(r, 48).translate((x, z))


def link(a, b):
    return (disk(*a) + disk(*b)).hull()


p1 = (40, 40**2 / 250 - 7, 5.7)
p2 = (102, 102**2 / 250 - 7, 5.7)
foot = (60, -23, 8)
section = link(p1, foot) + link(p2, foot)
for x, z, _r in (p1, p2):
    section -= disk(x, z, 1.75)
brace = section.extrude(8).transform([[1, 0, 0, 0], [0, 0, -1, 11], [0, 1, 0, 0]])
xs = np.linspace(0, 125, 81)
limit = C([(0, -70), (125, -70)] + [(r, r * r / 250 - 2.8) for r in xs[::-1]]).revolve(256)
brace = brace ^ limit
saddle = M.cube((38, 47, 26)).translate((41, 3, -43))
pole = M.cylinder(100, 20.2, 20.2, 144).rotate((-90, 0, 0)).translate((60, -10, -52))
saddle -= pole
for y in [16, 39]:
    saddle -= M.cube((50, 10, 3)).translate((35, y - 5, -24))
part = brace + saddle
assert len(part.decompose()) == 1 and (part ^ pole).is_empty()
for x, z, _r in (p1, p2):
    drill = M.cylinder(20, 1.50, 1.50, 48).rotate((-90, 0, 0)).translate((x, -4, z))
    assert (part ^ drill).is_empty()
print("bounds", part.bounding_box())
rot = part.rotate((90, 0, 0))
print("origin", rot.bounding_box()[:3])
write(rot, "BirdyGo-parabole-250-support-discret.stl")
