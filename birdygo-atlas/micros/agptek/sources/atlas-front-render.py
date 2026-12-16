from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

p = Path("micros/agptek/impression")
d = np.dtype([("n", "<f4", (3,)), ("v", "<f4", (3, 3)), ("tag", "<u2")])
v = np.frombuffer((p / "BirdyGo-Atlas-casquette-facade.stl").read_bytes(), dtype=d, offset=84)[
    "v"
].astype(float)
x, y, z = np.moveaxis(v, -1, 0)
v = np.stack((x - 52, z, 80 - y), axis=-1)
unit = lambda x: np.asarray(x) / np.linalg.norm(x)
cam = unit([-0.34, 1, -0.28])
right = unit(np.cross([0, 0, 1], cam))
up = unit(np.cross(cam, right))
# Image right follows the viewer's right when looking at the front of the roof.
# Camera right = up cross camera direction
proj = np.stack((v @ right, -v @ up), axis=-1)
size = np.ptp(proj.reshape(-1, 2), axis=0)
scale = 1500 / max(size)
margin = 36
px = (proj - proj.reshape(-1, 2).min(axis=0)) * scale + margin
img = Image.new("RGB", tuple(np.ceil(size * scale + 2 * margin).astype(int)), (240, 243, 239))
pen = ImageDraw.Draw(img)
n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
n /= np.linalg.norm(n, axis=1)[:, None]
dist = v[:, :, 2] - (80 - 0.25 * v[:, :, 1])
logo = (
    (v[:, :, 2].max(axis=1) < 13) & (v[:, :, 1].max(axis=1) > 4.15) & (v[:, :, 1].max(axis=1) < 5)
)
rank = np.lexsort(((v @ cam).mean(axis=1), logo))
for i in rank:
    if n[i] @ cam <= 0:
        continue
    base = [61, 100, 107] if not logo[i] else [238, 195, 77]
    light = 0.66 + 0.34 * max(0, n[i] @ unit([-0.5, 0.3, 0.85]))
    c = tuple(int(a * light) for a in base)
    pen.polygon([tuple(t) for t in px[i]], fill=c)
img.thumbnail((790, 620), Image.Resampling.LANCZOS)
img.save(p.parent / "vues" / "BirdyGo-Atlas-facade.png")
