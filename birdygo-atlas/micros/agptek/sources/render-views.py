from pathlib import Path

from playwright.sync_api import sync_playwright

out = Path("micros/agptek/vues").resolve()
url = (out / "BirdyGo-Atlas-montage-3D.html").as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    page = browser.new_page(viewport={"width": 1280, "height": 920})
    for view, query in [("montage", "photo"), ("detail", "photo-detail")]:
        page.goto(f"{url}?{query}")
        page.locator("canvas").screenshot(path=out / f"BirdyGo-Atlas-{view}-3D.png")
    browser.close()
