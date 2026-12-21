"""Rebuild the offline examples using the same artwork and renderer as the server."""

from pathlib import Path

from fugleramme.render.collage import render_collage
from fugleramme.render.page import Edges

here = Path(__file__).resolve().parent
birds = here.parents[2] / "assets/artwork/classic/birds"
visits = [
    "Erithacus rubecula, Parus major, Sitta europaea",
    "Turdus merula, Erithacus rubecula, Cyanistes caeruleus, Fringilla coelebs",
    "Picus viridis, Dendrocopos major, Sitta europaea, Troglodytes troglodytes",
    "Passer domesticus, Carduelis carduelis, Fringilla coelebs, Parus major, Cyanistes caeruleus",
    "Pica pica, Garrulus glandarius, Columba palumbus",
    "Alcedo atthis, Hirundo rustica, Erithacus rubecula, Troglodytes troglodytes",
    "Aegithalos caudatus, Regulus regulus, Certhia brachydactyla, Lophophanes cristatus, Poecile palustris",
    "Pyrrhula pyrrhula, Chloris chloris, Coccothraustes coccothraustes, Serinus serinus, Linaria cannabina",
    "Sturnus vulgaris, Motacilla alba, Phoenicurus ochruros, Prunella modularis, Passer montanus",
    "Upupa epops, Oriolus oriolus, Streptopelia decaocto, Emberiza citrinella",
    "Sylvia atricapilla, Phylloscopus collybita, Turdus philomelos, Apus apus, Delichon urbicum",
    "Athene noctua, Strix aluco, Falco tinnunculus, Corvus corone, Ardea cinerea",
]
for index, group in enumerate(visits, 1):
    entries = [
        (name, birds / (name.lower().replace(" ", "-") + ".webp")) for name in group.split(", ")
    ]

    render_collage(entries, (1600, 900), show_names=False, layout="natural").save(
        here / f"{index}.png"
    )
    for preset in ("desktop", "panorama", "plate"):
        folder = here / preset
        folder.mkdir(exist_ok=True)
        page = render_collage(
            entries,
            (1600, 900),
            layout="natural",
            spotlight=None if preset == "panorama" else entries[0][0],
            name_key=preset == "plate",
            margin=Edges(0.04, 0.04, 0.075, 0.22) if preset == "desktop" else Edges.even(0.04),
        )
        page.quantize(256).save(folder / f"{index}.png")
