"""Assemble the public Atlas pages in a copy of the BirdyGo static site."""

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
atelier = here.parent
repo = atelier.parent


def tutorial(html, frame):
    model = "cadre" if frame else "station-audio"
    title = "Préparer le cadre" if frame else "Préparer la station"
    advice = (
        "Choisis le pied et l’alimentation. Mesure la profondeur de la baguette et le jeu sans dalle. Les couleurs servent à l’aperçu."
        if frame
        else "Choisis la finition et mesure les gaines des deux câbles au pied à coulisse. Ces diamètres déterminent la taille des inserts."
    )
    steps = [
        ("settings", "Réglages", ""),
        ("materials", "Matériel", "materiel"),
        ("patterns", "Gabarits", "gabarits"),
        ("tips", "Impression", "impression"),
        ("downloads", "Fichiers", "fichiers"),
        ("assembly", "Montage", "montage"),
    ]
    buttons = "".join(
        f'<button aria-controls="{key}" data-hash="{slug}" data-step="{n}">{label}</button>'
        for n, (key, label, slug) in enumerate(steps, 1)
    )
    start = html.index('<div class="tabs"')
    end = html.index('<div id="materials"', start)
    assembly = (here / f"montage-{model}.html").read_text(encoding="utf-8")
    html = (
        html[:start]
        + '<div class="tabs" role="group" aria-label="Les six étapes de fabrication">'
        + buttons
        + '</div></div><div id="assembly" hidden>'
        + assembly
        + "</div>"
        + html[end:]
    )
    html = html.replace(
        '<div id="settings">',
        f'<div id="settings"><h2>{title}<span>.</span></h2><p>{advice}</p>',
        1,
    )
    html = html.replace(
        '<div id="downloads" hidden>',
        '<div id="downloads" hidden><h2>Récupérer les pièces<span>.</span></h2><p>Choisis le kit complet ou une pièce à la fois. Les fichiers reprennent tes réglages.</p>',
        1,
    )
    html = html.replace("sous le bouton jaune", "sous le bouton de téléchargement")
    html = html.replace(
        "</aside>",
        '<div class="paging"><button class="back" aria-label="Étape précédente" hidden>←</button><button class="next">Matériel →</button><a href="/atlas/#fabrication" hidden>Retour au projet →</a></div></aside>',
        1,
    )
    html = html.replace("<main>", '<script src="/atlas/atelier.js"></script><main>', 1)
    end = html.rindex("})()")
    return html[:end] + ";startWorkshop();\n" + html[end:]


def editor(source, target, *, frame):
    # The offline editors are standalone. Only adapt web navigation here.
    html = source.read_text(encoding="utf-8")
    html = html.replace('id="cadre" href="/atlas/"', 'id="cadre" href="/atlas/cadre/"')
    if frame:
        html = html.replace("art.position.z=-.005", "art.position.z=-.12")
        texture = "const tex=new T.Texture(img);"
        if texture not in html:
            raise ValueError("Check the frame display texture")
        html = html.replace(
            texture,
            (here / "ecran.js").read_text(encoding="utf-8")
            + "const tex=new T.Texture(await onPaper(img));",
        )
        html = html.replace('https://birdygo.app/atlas/"', 'https://birdygo.app/atlas/cadre/"')
        html = html.replace("else link.href=doc.name", "else link.href='/atlas/'+doc.name")
    logo = html.index('<img src="data:image/svg+xml;base64,', html.index('<div class="brand">'))
    end = html.index("<h1>", logo)
    html = (
        html[:logo]
        + (
            '<a class="home" href="/atlas/" aria-label="Retour au projet Atlas">'
            '‹ <img src="/atlas/atlas.svg" alt="BirdyGo Atlas"></a>'
        )
        + html[end:]
    )
    html = html.replace("</style>", '</style><link rel="stylesheet" href="/atlas/atelier.css">', 1)
    html = html.replace("⛶ Menu", "Agrandir")
    # A link to the checklist should devote the whole phone screen to it.
    # Return to the split view when opening a cutting pattern to show its preview.
    html = html.replace(
        "setLayout('');\nexpandView.onclick",
        """const smallScreen = matchMedia('(max-width:750px),(max-height:520px)');
setLayout(location.hash === '#materiel' && smallScreen.matches ? 'panel' : '');
expandView.onclick""",
    ).replace(
        "paper.hidden=id!=='patterns';",
        "paper.hidden=id!=='patterns';\n if(!paper.hidden)setLayout('');",
    )
    if "const smallScreen =" not in html or 'id="cadre" href="/atlas/cadre/"' not in html:
        raise ValueError(f"Check navigation in {source}")
    target.mkdir(exist_ok=True)
    (target / "index.html").write_text(tutorial(html, frame), encoding="utf-8")


def windows_release(output, windows):
    name = "birdygo-atlas.exe"
    checksum = "SHA256SUMS.txt"
    digest = hashlib.sha256((windows / name).read_bytes()).hexdigest()
    if (windows / checksum).read_text(encoding="ascii").split() != [digest, name]:
        raise ValueError("Check the Windows release and its SHA-256 checksum")
    (output / "windows").mkdir(exist_ok=True)
    for file in (name, checksum):
        shutil.copyfile(windows / file, output / "windows" / file)


def build(site, windows, *, public_repo=False):
    if not (site / "assets/fonts/Fraunces-Variable-latin2.woff2").is_file():
        raise ValueError("Expected the BirdyGo site with its shared fonts and bird calls")
    output = site / "atlas"
    output.mkdir(exist_ok=True)
    if (output / "birdygo-atlas.zip").exists():
        raise ValueError("Use a fresh staging directory without a source archive")
    windows_release(output, windows)
    guide = output / "guide"
    guide.mkdir(exist_ok=True)
    shutil.copyfile(here / "guide/guide.css", guide / "guide.css")
    for page in ("index.html", "guide/index.html"):
        html = (here / page).read_text(encoding="utf-8")
        if not public_repo:
            before, rest = html.split("<!-- repository -->")
            _, after = rest.split("<!-- /repository -->")
            fallback = (
                '<a class="source" href="guide/">Guide</a>'
                if page == "index.html"
                else "<p>Le lien vers le dépôt GitHub sera disponible dès son ouverture au public.</p>"
            )
            html = before + fallback + after
        (output / page).write_text(html, encoding="utf-8")
    shutil.copyfile(repo / "docs/assets/atlas-windows.png", guide / "atlas-windows.png")
    sys.path.insert(0, str(repo / "src"))
    from fugleramme.render.paper import paper_tile

    paper_tile().save(output / "paper.png", format="PNG")
    for name in ("atlas.css", "atelier.css", "atlas.js", "atelier.js"):
        shutil.copyfile(here / name, output / name)
    for model in ("cadre", "station-audio"):
        for suffix in ("png", "mp4"):
            name = f"{model}.{suffix}"
            shutil.copyfile(here / name, output / name)
    logo = (repo / "src/fugleramme/web/static/birdygo-atlas.svg").read_text(encoding="utf-8")
    light_logo = logo.replace("(prefers-color-scheme: dark)", "not all")
    (output / "atlas.svg").write_text(light_logo, encoding="utf-8")
    for bird in ("alcedo-atthis", "erithacus-rubecula-2", "cyanistes-caeruleus-2", "turdus-merula"):
        name = f"{bird}.webp"
        shutil.copyfile(repo / "assets/artwork/classic/birds" / name, output / name)
    shutil.copyfile(repo / "docs/assets/frame-collage.jpg", output / "cadre.jpg")
    shutil.copyfile(repo / "docs/assets/few.png", output / "bureau.png")
    shutil.copyfile(atelier / "medias/og-atlas.png", output / "og-atlas.png")
    frame = atelier / "cadres/cadre"
    station = atelier / "micros/station-audio"
    editor(frame / "vues/Editeur-cadre.html", output / "cadre", frame=True)
    editor(station / "vues/Editeur-station-audio.html", output / "station-audio", frame=False)
    for name in ("Guide-cadre-A4.pdf", "Passe-partout-A4.pdf"):
        shutil.copyfile(frame / name, output / name)
    shutil.copyfile(station / "Joint-EPDM-A4.pdf", output / "station-audio/Joint-EPDM-A4.pdf")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Copy of BirdyGo/fork/site")
    parser.add_argument(
        "--windows", type=Path, required=True, help="Verified portable release folder"
    )
    parser.add_argument(
        "--public-repo", action="store_true", help="Link to the public birdygo-atlas repository"
    )
    args = parser.parse_args()
    build(args.site, args.windows, public_repo=args.public_repo)
