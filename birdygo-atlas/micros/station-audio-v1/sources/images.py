import os
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parents[1] / "vues"


shots = {}
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        **(
            {"executable_path": os.environ["ATLAS_CHROMIUM"]}
            if "ATLAS_CHROMIUM" in os.environ
            else {"channel": "msedge"}
        ),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
    )
    page = browser.new_page(viewport={"width": 700, "height": 1020})
    page.set_content((OUT / "Atlas-station-audio-v1.html").read_text(encoding="utf8"))
    for k in [4, 0, 6, 7, 8]:
        page.locator("button").nth(k).click()
        shots[k] = Image.open(BytesIO(page.locator("canvas").screenshot()))
    browser.close()
a = Image.new("RGB", (1740, 698), "#eaf1f2")
d = ImageDraw.Draw(a)
for i, (k, t) in enumerate(
    [(4, "01    Micverve sous visière"), (0, "02    Support à clips"), (6, "03    Guides intégrés")]
):
    a.paste(shots[k].resize((580, 575)), (i * 580, 91))
    d.text(
        (i * 580 + 290, 58),
        t,
        font=ImageFont.truetype(os.environ.get("ATLAS_FONT", "segoeuib.ttf"), 31),
        fill="#153650",
        anchor="mm",
    )
a.save(OUT / "Apercu.png")


panel = Image.new("RGB", (1400, 785), "#eaf1f2")
d = ImageDraw.Draw(panel)
for i, (k, title) in enumerate([(8, "01    Visière et clips"), (7, "02    Intérieur du capot")]):
    panel.paste(shots[k], (700 * i, 80))
    d.text(
        (700 * i + 350, 45),
        title,
        font=ImageFont.truetype(os.environ.get("ATLAS_FONT", "segoeuib.ttf"), 31),
        fill="#153650",
        anchor="mm",
    )
panel.save(OUT / "Clips-visiere.png")
