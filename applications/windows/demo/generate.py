"""Rebuild the offline examples using the same artwork and renderer as the server."""

from pathlib import Path

from fugleramme.render.collage import render_collage

here = Path(__file__).resolve().parent
birds = here.parents[2] / "assets/artwork/classic/birds"
visits = [
    "Erithacus rubecula, Parus major, Sitta europaea",
    "Turdus merula, Erithacus rubecula, Cyanistes caeruleus, Fringilla coelebs",
    "Picus viridis, Dendrocopos major, Sitta europaea, Troglodytes troglodytes",
    "Passer domesticus, Carduelis carduelis, Fringilla coelebs, Parus major, Cyanistes caeruleus",
    "Pica pica, Garrulus glandarius, Columba palumbus",
    "Alcedo atthis, Hirundo rustica, Erithacus rubecula, Troglodytes troglodytes",
]
for index, group in enumerate(visits, 1):
    entries = [
        (name, birds / (name.lower().replace(" ", "-") + ".webp")) for name in group.split(", ")
    ]
    render_collage(entries, (1600, 900), show_names=False, layout="natural").save(
        here / f"{index}.png"
    )
