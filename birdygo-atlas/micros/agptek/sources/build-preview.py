import json
import pathlib
import struct

p = pathlib.Path
data = p("micros/agptek/impression/casquette-AGPTEK-murale.stl").read_bytes()
pts = []
for rec in struct.iter_unpack("<12fH", data[84:]):
    for i in [3, 6, 9]:
        x, y, z = rec[i : i + 3]
        pts += [round(x - 52, 4), round(z, 4), round(80 - y, 4)]
s = (
    p("micros/agptek/sources/casquette-view.html")
    .read_text(encoding="utf-8")
    .replace("/*TRIANGLES*/", json.dumps(pts, separators=(",", ":")))
    .replace("/*LIBRARY*/", p("sources/three.min.js").read_text(encoding="utf-8"))
)
p("micros/agptek/vues/clipsage-agptek.html").write_text(
    "<!doctype html><meta charset=utf-8><title>Clipsage du micro AGPTEK</title>" + s,
    encoding="utf-8",
)
