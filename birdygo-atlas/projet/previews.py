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
    "cadre": "yaw = phase * 2 * Math.PI - .42; pitch = .17; zoom = .96;",
    "station-audio": "root.rotation.y = .94*Math.cos(phase*Math.PI); zoom = .94;",
}[model]
port = os.getenv("PREVIEW_PORT", "4367")
url = f"http://127.0.0.1:{port}/atlas/{model}/"
frames = 288 if model == "cadre" else 97
filters = []
if model == "station-audio":
    filters = [
        "-filter_complex",
        "[0]split[f][b];[b]reverse,trim=start_frame=1:end_frame=96,setpts=PTS-STARTPTS[r];[f][r]concat=n=2:v=1:a=0",
    ]
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROMIUM"),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
    )
    page = browser.new_page(
        viewport={"width": 512, "height": 512}, device_scale_factor=2 if model == "cadre" else 1
    )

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
const poster = document.createElement('canvas');
poster.width = poster.height = 512;
window.capturePreview = () => {
 poster.getContext('2d').drawImage(renderer.domElement, 0, 0, 512, 512);
 return poster.toDataURL().split(',')[1];
};
window.coverView = () => { yaw = Math.PI - .28; pitch = .58; draw(); };
window.snapshot = phase => {
 """
                + pose
                + """
 draw();
 return window.capturePreview();
}
})()
</script></html>""",
            )
        )
        if model == "cadre":
            # Supersample the frame to avoid blue pinholes along the mat edges.
            html = html.replace("canvas,antialias:true", "canvas,antialias:false")
        route.fulfill(response=response, body=html)

    page.route(url, prepare)
    page.on("pageerror", lambda e: print(e, flush=True))
    page.goto(url)
    page.wait_for_function("typeof window.snapshot==='function'")
    if model == "cadre":
        for index, name in [(1, "cadre-dos"), (12, "boitier-ee02")]:
            page.locator("#viewButtons button").nth(index).evaluate("button => button.click()")
            if name == "boitier-ee02":
                page.evaluate("window.coverView()")
            data = page.evaluate("window.capturePreview()")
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
            *filters,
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
        for i in range(frames):
            phase = i / (frames if model == "cadre" else frames - 1)
            data = base64.b64decode(page.evaluate("t=>window.snapshot(t)", phase))
            if i == (0 if model == "cadre" else 70):
                (here / f"{model}.png").write_bytes(data)
            encoder.stdin.write(data)
    assert encoder.returncode == 0
    browser.close()
