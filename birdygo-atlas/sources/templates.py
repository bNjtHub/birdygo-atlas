"""Build the two full-size cutting templates in millimetres."""

from pathlib import Path
from xml.etree import ElementTree

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
audio = root / "micros/station-audio"
frame = root / "cadres/cadre"
ink, teal, grey = "#132b45", "#03787d", "#526776"


def text(x, y, value, size=10, color=ink, bold=False):
    pdf.setFillColor(HexColor(color))
    pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    pdf.drawString(x * mm, (297 - y) * mm, value)


def line(x, y, X, Y, color=ink, width=0.16):
    pdf.setStrokeColor(HexColor(color))
    pdf.setLineWidth(width * mm)
    pdf.line(x * mm, (297 - y) * mm, X * mm, (297 - Y) * mm)


def page(product, title, label):
    text(18, 15, "BIRDYGO ATLAS     /     " + product, 9, teal, True)
    text(154, 15, label, 9, teal, True)
    line(18, 19, 192, 19, teal)
    text(18, 29, title, 18, bold=True)
    text(
        18,
        36,
        "A4 portrait   /   Taille réelle à 100 %   /   Sans ajustement   /   Dimensions en mm",
        10,
        grey,
    )


def scale(y, length):
    line(20, y, 20 + length, y)
    for x in [20, 20 + length]:
        line(x, y - 2, x, y + 2)
    text(25 + length, y + 1, f"Contrôle de {length} mm", 9, bold=True)


pdf = Canvas(str(audio / "Joint-EPDM-A4.pdf"), pagesize=A4, invariant=True)
pdf.setTitle("BirdyGo Atlas · Station audio · Joint EPDM")
page("STATION AUDIO", "Joint de façade", "01   /   01")
pdf.setStrokeColor(HexColor(ink))
pdf.setLineWidth(0.15 * mm)
svg = ElementTree.parse(audio / "Gabarit-joints.svg")
for rect in svg.findall(".//{*}rect"):
    x, y, w, h, r = [float(rect.get(k)) for k in ("x", "y", "width", "height", "rx")]
    pdf.roundRect(x * mm, (297 - y - h) * mm, w * mm, h * mm, r * mm)
for y, key, value in [
    (62, "Matière", "Mousse EPDM à cellules fermées"),
    (82, "Épaisseur", "2 mm avant compression"),
    (102, "Contour extérieur", "76 × 122 mm   /   rayon 11 mm"),
    (122, "Ouverture", "68 × 114 mm   /   rayon 7 mm"),
    (142, "Largeur du joint", "4 mm sur tout le tour"),
    (162, "Centrage sur la cuve", "8 mm sur les côtés, 4 mm en haut et en bas"),
]:
    text(110, y, key, 11, teal, True)
    text(110, y + 6, value)
line(18, 195, 192, 195, teal)
text(18, 207, "Avant de découper", 14, bold=True)
text(18, 217, "Mesurer la barre ci-dessous et vérifier les deux dimensions du contour extérieur.")
text(
    18,
    225,
    "Poser le joint dans la rainure de la cuve vide. Vérifier les deux inserts et la fermeture du capot.",
)
text(18, 233, "Découper le joint en une seule pièce, sans interruption dans les angles.")
scale(250, 50)
text(18, 278, "Prototype pour installation sous abri sec. Aucun indice IP validé.", 9, grey)
pdf.save()

pdf = Canvas(str(frame / "Passe-partout-A4.pdf"), pagesize=A4, invariant=True)
pdf.setTitle("BirdyGo Atlas · Cadre · Passe-partout")
for i, title in enumerate(["Haut gauche", "Haut droite", "Bas gauche", "Bas droite"]):
    page("CADRE", f"Passe-partout   /   {title}", f"0{i + 1}   /   04")
    # Each tile extends 10 mm past both centre lines into its neighbours.
    dx, dy = 25 - 140 * (i % 2), 46 - 190 * (i // 2)

    def segment(x, y, X, Y, color=ink, width=0.16, *, dx=dx, dy=dy):
        line(dx + x, dy + y, dx + X, dy + Y, color, width)

    pdf.saveState()
    clip = pdf.beginPath()
    clip.rect(25 * mm, 41 * mm, 160 * mm, 210 * mm)
    pdf.clipPath(clip, stroke=0)
    for a, b, c, d, color in [(0, 0, 300, 400, grey), (49.5, 66, 250.5, 334, ink)]:
        segment(a, b, c, b, color)
        segment(a, d, c, d, color)
        segment(a, b, a, d, color)
        segment(c, b, c, d, color)
    for x, y in [(150, 26), (150, 374), (20, 200), (280, 200), (150, 200)]:
        segment(x - 3, y, x + 3, y, teal, 0.25)
        segment(x, y - 3, x, y + 3, teal, 0.25)
    pdf.restoreState()
    text(76, 135, "Fenêtre   201 × 268", 12, bold=True)
    text(76, 143, "Carton   300 × 400", 10, grey)
    text(76, 151, "Marges latérales   49,5", 10, grey)
    text(76, 159, "Haut et bas   66", 10, grey)
    scale(263, 100)
    text(
        18,
        273,
        "Recouper le papier aux limites du tracé. Superposer les croix des feuilles voisines sur 20 mm.",
        9,
    )
    text(
        18,
        279,
        "Vérifier la fenêtre assemblée avant de la reporter sur le carton seul, au bord étroit du biseau.",
        9,
    )
    pdf.showPage()
pdf.save()
