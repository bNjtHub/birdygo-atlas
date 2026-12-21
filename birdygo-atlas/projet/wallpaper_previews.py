"""Generate the four website examples with the Atlas renderer and public artwork."""

from pathlib import Path

from fugleramme.render.collage import render_collage
from fugleramme.render.page import Edges

here = Path(__file__).resolve().parent
birds = here.parents[1] / "assets/artwork/classic/birds"
species = [
    ("Erithacus rubecula", "Rougegorge familier", "European robin"),
    ("Parus major", "Mésange charbonnière", "Great tit"),
    ("Carduelis carduelis", "Chardonneret élégant", "Goldfinch"),
    ("Sitta europaea", "Sittelle torchepot", "Nuthatch"),
    ("Cyanistes caeruleus", "Mésange bleue", "Blue tit"),
    ("Dendrocopos major", "Pic épeiche", "Great spotted woodpecker"),
    ("Fringilla coelebs", "Pinson des arbres", "Chaffinch"),
    ("Alcedo atthis", "Martin-pêcheur", "Kingfisher"),
    ("Turdus merula", "Merle noir", "Blackbird"),
    ("Garrulus glandarius", "Geai des chênes", "Eurasian jay"),
    ("Strix aluco", "Chouette hulotte", "Tawny owl"),
    ("Picus viridis", "Pic vert", "Green woodpecker"),
]
entries = [(name, birds / (name.lower().replace(" ", "-") + ".webp")) for name, *_ in species]
for lang, column in (("fr", 1), ("en", 2)):
    labels = {row[0]: row[column] for row in species}
    for view in ("classic", "desktop", "panorama", "plate"):
        page = render_collage(
            entries,
            (1920, 1080),
            layout="natural",
            label_text=labels.__getitem__,
            spotlight=None if view == "panorama" else "Strix aluco",
            name_key=view == "plate",
            margin=Edges(0.04, 0.04, 0.075, 0.22) if view == "desktop" else Edges.even(0.04),
        )
        page.save(here / f"wallpaper-{view}-{lang}.webp", quality=89)
