from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[2] / "outputs/compact-v2"


im = Image.new("RGB", (1800, 1270), "#f1f6f7")
d = ImageDraw.Draw(im)
navy = "#142f4b"
teal = "#007769"


def txt(x, y, s, size=32, col=navy, b=False, a="lm"):
    d.text(
        (x, y),
        s,
        font=ImageFont.truetype("segoeuib.ttf" if b else "segoeui.ttf", size),
        anchor=a,
        fill=col,
    )


txt(
    78,
    66,
    "BIRDYGO    /    ATLAS S3                                         CÂBLAGE    •    01",
    28,
    teal,
    True,
)
txt(74, 146, "Relier le micro à la carte ESP32-S3", 60, navy, True)
txt(
    78,
    222,
    "Schéma logique • Repère les noms imprimés sur les cartes. L’ordre ci-dessous ne représente pas la position des broches.",
    28,
)
for x, title, sub in [
    (76, "ESP32-S3", "Hailege  N16R8"),
    (1224, "INMP441", "Module I²S  •  mono gauche"),
]:
    d.rounded_rectangle((x, 290, x + 500, 913), 34, navy)
    txt(x + 42, 351, title, 44, "white", True)
    txt(x + 42, 404, sub, 27, "#91dfdb")
for i, (l, r, name, color) in enumerate(
    [
        ("3V3", "VDD", "Alimentation  3,3 V", "#be4034"),
        ("GND", "GND", "Masse", "#3a4b60"),
        ("GPIO 4", "SCK", "Horloge  BCLK", "#99600f"),
        ("GPIO 5", "WS", "Sélection  LRCLK", "#007e75"),
        ("GPIO 6", "SD", "Audio vers le S3", "#3c64bc"),
        ("GND", "L/R", "Canal gauche", "#3a4b60"),
    ]
):
    y = 484 + 73 * i
    d.line((535, y, 1265, y), color, 9)
    for x in [535, 1265]:
        d.ellipse((x - 13, y - 13, x + 13, y + 13), color, "white", 4)
    txt(486, y, l, 34, "white", True, "rm")
    txt(1311, y, r, 34, "white", True)
    d.rounded_rectangle((698, y - 27, 1102, y + 27), 25, "white")
    txt(900, y, name, 27, color, True, "mm")
    x = 627 if i == 4 else 1173
    h = -1 if i == 4 else 1
    d.polygon([(x + h * 13, y), (x - h * 12, y - 14), (x - h * 12, y + 14)], color)
d.rounded_rectangle((76, 960, 1724, 1218), 30, "white")
txt(115, 1010, "USB-C  5 V  →  carte ESP32-S3 uniquement", 34, navy, True)
txt(
    115,
    1070,
    "Coupe l’alimentation avant le câblage. Ne branche jamais VDD sur la broche 5 V.",
    31,
    "#af392f",
    True,
)
txt(
    115,
    1128,
    "Utilise deux broches GND de la carte ou relie L/R au GND directement sur le micro.",
    29,
)
txt(
    115,
    1176,
    "Logiciel à configurer en réception I²S standard, canal gauche, 48 kHz, deux créneaux de 32 bits.",
    29,
)
im.save(OUT / "Cablage.png")

shots = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 700, "height": 1020})
    page.goto((OUT / "Atlas-S3-Compact.html").as_uri())
    for k in [4, 0, 6]:
        page.locator("button").nth(k).click()
        shots[k] = Image.open(BytesIO(page.locator("canvas").screenshot()))
    browser.close()
a = Image.new("RGB", (1740, 698), "#eaf1f2")
d = ImageDraw.Draw(a)
for i, (k, t) in enumerate(
    [(4, "01    Façade gravée"), (0, "02    Support à clips"), (6, "03    Passe-câble")]
):
    a.paste(shots[k].resize((580, 575)), (i * 580, 91))
    d.text(
        (i * 580 + 290, 58),
        t,
        font=ImageFont.truetype("segoeuib.ttf", 31),
        fill="#153650",
        anchor="mm",
    )
a.save(OUT / "Apercu.png")
