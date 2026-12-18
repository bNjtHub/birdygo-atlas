"""Render short loops from the actual workshop meshes after running build.py."""

import base64
import os
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

here = Path(__file__).parent
model = sys.argv[1]
pose = {
    "cadre": "yaw = angle; pitch = .17; zoom = 1.08;",
    "station-audio": "root.rotation.y = -angle; zoom = .94;",
}[model]
url = f"http://127.0.0.1:4367/atlas/{model}/"
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROMIUM"),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
    )
    page = browser.new_page(viewport={"width": 512, "height": 512})

    def prepare(route):
        response = route.fetch()
        html = (
            response.text()
            .replace("\r\n", "\n")
            .replace(
                "\n})()\n</script></html>",
                """
setLayout('view');
document.getElementById('viewButtons')?.style.setProperty('display','none');
renderer.setSize(512,512,false);
renderer.setClearColor(0xffffff,1);
window.snapshot = phase => {
 const angle = -.94*Math.cos(phase*Math.PI);
 """
                + pose
                + """
 draw();
 return renderer.domElement.toDataURL().split(',')[1];
}
})()
</script></html>""",
            )
        )
        route.fulfill(response=response, body=html)

    page.route(url, prepare)
    page.on("pageerror", lambda e: print(e, flush=True))
    page.goto(url)
    page.wait_for_function("typeof window.snapshot==='function'")
    if model == "cadre":
        for index, name in [(1, "cadre-dos"), (12, "boitier-ee02")]:
            page.locator("#viewButtons button").nth(index).evaluate("button => button.click()")
            data = page.evaluate("document.querySelector('canvas').toDataURL().split(',')[1]")
            (here / f"{name}.png").write_bytes(base64.b64decode(data))
        page.locator("#viewButtons button").first.evaluate("button => button.click()")
    with subprocess.Popen(
        [
            os.getenv("FFMPEG", "ffmpeg"),
            "-v",
            "error",
            "-y",
            "-f",
            "image2pipe",
            "-framerate",
            "24",
            "-i",
            "-",
            "-filter_complex",
            "[0]split[f][b];[b]reverse,trim=start_frame=1:end_frame=96,setpts=PTS-STARTPTS[r];[f][r]concat=n=2:v=1:a=0",
            "-pix_fmt",
            "yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "17",
            "-movflags",
            "+faststart",
            str(here / f"{model}.mp4"),
        ],
        stdin=subprocess.PIPE,
    ) as encoder:
        for i in range(97):
            data = base64.b64decode(page.evaluate("t=>window.snapshot(t)", i / 96))
            if i == 30:
                (here / f"{model}.png").write_bytes(data)
            encoder.stdin.write(data)
    assert encoder.returncode == 0
    browser.close()
