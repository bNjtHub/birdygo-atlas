"""Assemble the public Atlas pages in a copy of the BirdyGo static site."""

import argparse
import base64
import hashlib
import io
import json
import re
import shutil
import sys
import tomllib
from pathlib import Path

from PIL import Image

here = Path(__file__).resolve().parent
atelier = here.parent
repo = atelier.parent


# Inline so it paints with the first bytes, long before the 5 MB of scripts arrive.
LOADER = (
    "<style>#loader{position:fixed;inset:0;z-index:99;display:grid;place-content:center;gap:14px;"
    "justify-items:center;background:#faf9f3;color:#172f32;font:600 16px Nunito,sans-serif}"
    "#loader i{width:min(240px,60vw);height:4px;border-radius:2px;background:#09696022;overflow:hidden}"
    "#loader i::after{content:'';display:block;width:40%;height:100%;background:#096960;"
    "animation:load 1.4s ease-in-out infinite}"
    "@keyframes load{from{transform:translateX(-100%)}to{transform:translateX(250%)}}"
    "@media(prefers-reduced-motion:reduce){#loader i{display:none}}</style>"
    "<noscript><style>#loader{display:none}</style></noscript>"
    '<div id="loader" role="status">Chargement de l’atelier 3D…<i></i></div>'
)


def tutorial(html, frame):
    html = html.replace(
        "</title>",
        '</title><link rel="icon" type="image/svg+xml" sizes="any" href="/assets/logo.svg?v=atlas-2">',
        1,
    )
    model = "cadre" if frame else "station-audio"
    title = "Préparer le cadre" if frame else "Préparer la station"
    steps = (
        ("settings", "Choisir", ""),
        ("materials", "Réunir", "materiel"),
        ("downloads", "Imprimer", "fichiers"),
        ("assembly", "Monter", "montage"),
    )
    # Each one opens from a row of its step. The editors still switch panels through these buttons.
    details = [
        ("patterns", "Gabarits de découpe" if frame else "Pièces d’essai", "gabarits", "downloads"),
        ("tips", "Conseils d’impression", "impression", "downloads"),
    ]
    if frame:
        details[:0] = [
            ("groupSize", "Cales de l’écran", "cales", "settings"),
            ("fitPanel", "Dimensions de mon cadre", "mon-cadre", "settings"),
        ]
    buttons = "".join(
        f'<button aria-controls="{key}" data-hash="{slug}" data-step="{n}">{label}</button>'
        for n, (key, label, slug) in enumerate(steps, 1)
    ) + "".join(
        f'<button aria-controls="{key}" data-hash="{slug}" data-parent="{parent}" hidden>{label}</button>'
        for key, label, slug, parent in details
    )
    start = html.index('<div class="tabs"')
    end = html.index('<style id="fitStyle">' if frame else '<div id="materials"', start)
    assembly = (here / f"montage-{model}.html").read_text(encoding="utf-8")
    html = (
        html[:start]
        + '<div class="tabs" role="group" aria-label="Étapes de fabrication">'
        + buttons
        + '</div></div><div id="assembly" hidden>'
        + assembly
        + "</div>"
        + html[end:]
    )
    html = html.replace(
        '<div id="settings">',
        f'<div id="settings"><h2>{title}<span>.</span></h2><p>Le modèle 3D suit tes choix.</p>',
        1,
    )
    html = html.replace(
        '<div id="downloads" hidden>',
        '<div id="downloads" hidden><h2>Récupérer les pièces<span>.</span></h2>',
        1,
    )
    html = html.replace('<details open class="options"', '<details class="options"')
    html = html.replace(
        "</nav>",
        '</nav><button class="row views" aria-expanded="false">Toutes les vues 3D</button>',
        1,
    )
    if frame:
        html = re.sub(r"\n\.tabs:has\([^\n]*", "", html)
        html = html.replace("FAÇADE DU PIED B", "LOGO DU PIED").replace(
            "Façade du pied B", "Logo du pied"
        )
        html = html.replace("Impression du pied B", "Impression du pied")
        html = html.replace("Pied B ·", "Pied central ·")
        html = html.replace(
            "Pied en PETG · 5 parois · Gyroid 20 % · sans supports.",
            "Conserve les supports prévus dans les ovales du pied central.",
        )
    else:
        html = html.replace(
            '<div class="choice" id="profiles"',
            '<details class="options"><summary>Joint et câbles</summary>'
            '<div class="choice" id="profiles"',
        )
        html = html.replace(
            '<p class="hint">Prototype sous abri sec',
            '</details><p class="hint">Prototype sous abri sec',
        )
        tips = (here / "impression-station-audio.html").read_text(encoding="utf-8")
        html = html.replace('<p id="layers">', tips + '<p id="layers">')
        html = html.replace("Cuve rainurée", "Boîtier arrière").replace(
            "Cuve seule", "Boîtier arrière seul"
        )
        html = html.replace("Monochrome", "Une seule couleur").replace(
            "En monochrome", "Avec une seule couleur"
        )
        html = html.replace("Vérifier la butée</dd>", "Selon le plateau · voir ci-dessous</dd>")
        html = html.replace("Test-pince en", "Gabarit de fixation du micro en")
    html = html.replace("sous le bouton jaune", "sous le bouton de téléchargement")
    html = html.replace(
        "</aside>",
        '<div class="paging"><button class="back" aria-label="Étape précédente" hidden>←</button><button class="next">Réunir →</button><a href="/atlas/#fabrication" hidden>Retour au projet →</a></div></aside>',
        1,
    )
    html = html.replace("<main>", LOADER + '<script src="/atlas/atelier.js"></script><main>', 1)
    end = html.rindex("})()")
    parts = (
        "{kit, spacer:spacerLabel(), badgeParts, sheets, twin, battery, colorCover, amsLid, plate, logoProject, download, zipSync}"
        if frame
        else "{inspectPart, previewPart, tpuSeal, fromSTL, inlays, visorParts, settings, insertMesh, ams, items, makeFile, save, download, zipSync}"
    )
    return html[:end] + f";startWorkshop(() => ({parts}));\n" + html[end:]


def printable_sheets(html, frame):
    # The standalone editors embed French pages. Keep them intact for offline use.
    def replace(source, target):
        nonlocal html
        if html.count(source) != 1:
            raise ValueError(f"Check printable sheet integration for {source}")
        html = html.replace(source, target)

    replace("pageImage.src='data:image/png;base64,'+png;", "pageImage.src=sheetImage(doc,i,png);")
    reset = "link.removeAttribute('download');"
    replace(
        reset,
        reset
        + """
 if(englishSheets()){
  link.href=englishSheet(doc)+'.pdf#page='+(i+1);
  return
 }""",
    )
    if frame:
        text = "function text(x,y,msg,size=3.7,col=ink,bold=false){"
        replace(text, text + "if(englishSheets())msg=englishDrawing(msg);")
        replace("'Gabarit-USB-C-'", "(englishSheets()?'USB-C-template-':'Gabarit-USB-C-')")
        replace("'Gabarit-A4.pdf'", "englishSheets()?'Template-A4.pdf':'Gabarit-A4.pdf'")
    else:
        svg = (here / "print-en/EPDM-gasket.svg").read_text(encoding="utf-8")
        replace(
            "if(name)download(name,makeFile(name,kit));",
            """
  if(name==='Gabarit-joints.svg' && englishSheets())download('EPDM-gasket.svg',gasketSVG());
  else if(name)download(name,makeFile(name,kit));""",
        )
        replace(
            "'Gabarit-joints.svg':files['Gabarit-joints.svg']",
            "[englishSheets()?'EPDM-gasket.svg':'Gabarit-joints.svg']:gasketSVG()",
        )
        replace(
            "function makeFile(name,kit){",
            f"function gasketSVG(){{return englishSheets()?strToU8({json.dumps(svg)}):files['Gabarit-joints.svg']}}\n"
            "function makeFile(name,kit){",
        )
    return html


def frame_artwork():
    from fugleramme.render.collage import render_collage

    # Pin the illustrations so the workshop and the recorded rotation always agree.
    birds = repo / "assets/artwork/classic/birds"
    plates = (
        "alcedo-atthis-2",
        "carduelis-carduelis-2",
        "cyanistes-caeruleus-2",
        "dendrocopos-major-2",
        "erithacus-rubecula",
        "fringilla-coelebs-2",
        "parus-major-2",
        "sitta-europaea-2",
        "strix-aluco-2",
        "turdus-merula-4",
    )
    entries = [
        (re.sub(r"-\d+$", "", stem).replace("-", " ").capitalize(), birds / f"{stem}.webp")
        for stem in plates
    ]
    screen = render_collage(entries, (1200, 1600), show_names=False, textured=True)
    data = io.BytesIO()
    screen.save(data, format="WEBP", quality=88, method=6)
    return base64.b64encode(data.getvalue()).decode("ascii")


def editor(source, target, *, frame):
    # Adapt the web versions without changing the standalone editors.
    html = source.read_text(encoding="utf-8")
    html = html.replace('id="cadre" href="/atlas/"', 'id="cadre" href="/atlas/cadre/"')
    if frame:
        html = html.replace("art.position.z=-.005", "art.position.z=-.12")
        marker = "const img=new Image;img.src='data:image/webp;base64,"
        if html.count(marker) != 1:
            raise ValueError("Check the frame display texture")
        start = html.index(marker) + len(marker)
        end = html.index("';await img.decode();", start)
        html = html[:start] + frame_artwork() + html[end:]
        html = html.replace("Vue 3D du cadre", "Vue 3D du cadre avec dix espèces d’oiseaux")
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
    html = html.replace(
        "paper.hidden=id!=='patterns';",
        "paper.hidden=id!=='patterns';\n if(!paper.hidden)setLayout('');",
    )
    if "const materialHint=" not in html or 'id="cadre" href="/atlas/cadre/"' not in html:
        raise ValueError(f"Check navigation in {source}")
    target.mkdir(exist_ok=True)
    (target / "index.html").write_text(
        tutorial(printable_sheets(html, frame), frame), encoding="utf-8"
    )


def languages(output):
    shutil.copyfile(here / "language.css", output / "language.css")
    script = (here / "language.js").read_text(encoding="utf-8")
    labels = (here / "en.json").read_text(encoding="utf-8")
    (output / "language.js").write_text(
        script.replace("/* translations */ {}", labels.strip()), encoding="utf-8"
    )
    tags = (
        '<link rel="stylesheet" href="/atlas/language.css">'
        '<script defer src="/atlas/language.js"></script>'
    )
    for page in (
        "index.html",
        "404.html",
        "guide/index.html",
        "cadre/index.html",
        "station-audio/index.html",
    ):
        path = output / page
        html = path.read_text(encoding="utf-8")
        # The standalone editors omit the optional closing head tag.
        path.write_text(html.replace("</title>", "</title>" + tags, 1), encoding="utf-8")


def windows_release(output, windows):
    name = "birdygo-atlas.exe"
    checksum = "SHA256SUMS.txt"
    digest = hashlib.sha256((windows / name).read_bytes()).hexdigest()
    if (windows / checksum).read_text(encoding="ascii").split() != [digest, name]:
        raise ValueError("Check the Windows release and its SHA-256 checksum")
    (output / "windows").mkdir(exist_ok=True)
    for file in (name, checksum):
        shutil.copyfile(windows / file, output / "windows" / file)


def save_webp(source, target, *, width=None, quality):
    image = Image.open(source)
    if width:
        image = image.resize((width, round(width * image.height / image.width)), Image.LANCZOS)
    image.save(target, format="WEBP", quality=quality, method=6)


def error_page(site):
    shutil.copyfile(here / "404.html", site / "atlas/404.html")
    config = site / "netlify.toml"
    if not config.exists():
        return
    rules = config.read_text(encoding="utf-8")
    if 'from = "/atlas/*"' in rules:
        return
    rule = """[[redirects]]
  from = "/atlas/*"
  to = "/atlas/404.html"
  status = 404

"""
    if 'from = "/atlas/micverse"' not in rules:
        rule = (
            """[[redirects]]
  from = "/atlas/micverse"
  to = "/atlas/station-audio/"
  status = 301

[[redirects]]
  from = "/atlas/micverse/*"
  to = "/atlas/station-audio/:splat"
  status = 301

[[redirects]]
  from = "/atlas/Guide-Apollon-A4.pdf"
  to = "/atlas/Guide-cadre-A4.pdf"
  status = 301

"""
            + rule
        )
    # Keep the existing bookmarks ahead of the fallback and the English 404 last.
    end = rules.find("# A missing English path")
    index = end if end >= 0 else len(rules)
    config.write_text(rules[:index].rstrip() + "\n\n" + rule + rules[index:], encoding="utf-8")


def build(site, windows, *, public_repo=False, installer=None):
    if not (site / "assets/fonts/Fraunces-Variable-latin2.woff2").is_file():
        raise ValueError("Expected the BirdyGo site with its shared fonts and bird calls")
    output = site / "atlas"
    output.mkdir(exist_ok=True)
    if (output / "birdygo-atlas.zip").exists():
        raise ValueError("Use a fresh staging directory without a source archive")
    windows_release(output, windows)
    if installer:
        cargo = tomllib.loads(
            (repo / "applications/windows/Cargo.toml").read_text(encoding="utf-8")
        )
        name = f"BirdyGo-Atlas-{cargo['package']['version']}-x64.msi"
        digest = hashlib.sha256((installer / name).read_bytes()).hexdigest()
        manifest = installer / (name + ".sha256")
        if not manifest.exists():
            manifest = installer / "SHA256SUMS.txt"
        hashes = manifest.read_text(encoding="ascii").splitlines()
        if not any(line.lower().split() == [digest, name.lower()] for line in hashes):
            raise ValueError("Check the installer and its SHA-256 checksum")
        shutil.copyfile(installer / name, output / "windows" / name)
        (output / "windows" / (name + ".sha256")).write_text(
            f"{digest}  {name}\n", encoding="ascii"
        )
    error_page(site)
    shutil.copyfile(atelier / "outputs/BirdyGo-Atlas-teaser-silencieux.mp4", output / "atlas.mp4")
    shutil.copyfile(atelier / "outputs/BirdyGo-Atlas-3D.mp4", output / "atlas-3d.mp4")
    firmware = atelier / "firmware/ee02"
    target = output / "ee02"
    target.mkdir(exist_ok=True)
    name = "Atlas-EE02-portrait.bin"
    digest = hashlib.sha256((firmware / name).read_bytes()).hexdigest()
    if (firmware / "SHA256SUMS.txt").read_text().strip() != f"{digest}  {name}":
        raise ValueError("EE02 firmware checksum mismatch")
    for item in (name, "SHA256SUMS.txt", "LICENSE"):
        shutil.copyfile(firmware / item, target / item)
    shutil.copytree(here / "photos", output / "photos", dirs_exist_ok=True)
    shutil.copytree(here / "essais", output / "essais", dirs_exist_ok=True)
    guide = output / "guide"
    guide.mkdir(exist_ok=True)
    shutil.copyfile(here / "guide/guide.css", guide / "guide.css")
    for page in ("index.html", "guide/index.html"):
        html = (here / page).read_text(encoding="utf-8")
        if not installer:
            html = re.sub(r"<!-- installer -->.*?<!-- /installer -->", "", html, flags=re.DOTALL)
        if not public_repo:
            before, rest = html.split("<!-- repository -->")
            _, after = rest.split("<!-- /repository -->")
            fallback = (
                '<p class="label">Projet open source</p>'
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
        source = repo / "assets/artwork/classic/birds" / name
        shutil.copyfile(source, output / name)
        save_webp(source, output / f"{bird}-720.webp", width=720, quality=80)
    shutil.copyfile(repo / "docs/assets/frame-collage.jpg", output / "cadre.jpg")
    for view in ("classic", "desktop", "panorama", "plate"):
        for lang in ("fr", "en"):
            name = f"wallpaper-{view}-{lang}.webp"
            shutil.copyfile(here / name, output / name)
    shutil.copyfile(atelier / "medias/og-atlas.png", output / "og-atlas.png")
    frame = atelier / "cadres/cadre"
    station = atelier / "micros/station-audio"
    editor(frame / "vues/Editeur-cadre.html", output / "cadre", frame=True)
    editor(station / "vues/Editeur-station-audio.html", output / "station-audio", frame=False)
    for name in ("Guide-cadre-A4.pdf", "Passe-partout-A4.pdf"):
        shutil.copyfile(frame / name, output / name)
    shutil.copyfile(station / "Joint-EPDM-A4.pdf", output / "station-audio/Joint-EPDM-A4.pdf")
    shutil.copytree(here / "print-en", output / "print-en", dirs_exist_ok=True)
    languages(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", type=Path, help="Copy of BirdyGo/fork/site")
    parser.add_argument(
        "--windows", type=Path, required=True, help="Verified portable release folder"
    )
    parser.add_argument(
        "--public-repo", action="store_true", help="Link to the public birdygo-atlas repository"
    )
    parser.add_argument("--installer", type=Path, help="Local MSI folder with checksums")
    args = parser.parse_args()
    build(args.site, args.windows, public_repo=args.public_repo, installer=args.installer)
