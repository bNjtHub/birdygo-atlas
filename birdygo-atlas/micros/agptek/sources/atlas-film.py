import base64
import subprocess
from pathlib import Path

import imageio_ffmpeg
from playwright.sync_api import sync_playwright

p = Path
out = p("micros/agptek/vues")
work = p("sources")
s = (out / "BirdyGo-Atlas-montage-3D.html").read_text("utf8")
s = s[: s.index("let angle=-19")]
s = s.replace("set(2048,2048)", "set(1024,1024)")
s += """
const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
const result=document.createElement('canvas');result.width=720;result.height=1280;const ctx=result.getContext('2d');
const logo=new Image();logo.src='data:image/svg+xml;base64,LOGO';
window.ready=Promise.all([document.fonts.load('850 80px Nunito'),logo.decode()]);
window.frame=t=>{
 const w=720,h=1280,entry=ease((t-.45)/2.8),lock=ease((t-3.25)/.35),reveal=ease((t-4)/.7);
 set.position.set(26*(1-entry),52*(1-entry)+5*(1-lock),-146*(1-entry));
 set.rotation.y=.35*(1-entry);opened.forEach(o=>o.visible=lock<.55);closed.forEach(o=>o.visible=lock>=.55);
 const az=(-26+12*ease(t/8))*Math.PI/180,e=(-4-4*ease(t/6))*Math.PI/180,span=244-8*ease(t/8);
 const target=V(0,24,31);camera.top=span/2;camera.bottom=-span/2;camera.right=span*w/h/2;camera.left=-camera.right;
 camera.position.copy(target).add(V(220*Math.sin(az)*Math.cos(e),220*Math.cos(az)*Math.cos(e),220*Math.sin(e)));camera.up.set(0,0,1);camera.lookAt(target);camera.updateProjectionMatrix();renderer.setSize(w,h,false);renderer.render(scene,camera);
 ctx.drawImage(canvas,0,0,w,h);
 // Brand signature sits above the wall fixture, with the reveal below it.
 ctx.save();ctx.globalAlpha=.95;ctx.drawImage(logo,195,124,330,330*32/87);ctx.restore();
 ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#13233a';ctx.font='850 63px Nunito';
 ctx.save();ctx.globalAlpha=reveal;ctx.fillText('Quelque chose',w/2,1004+(1-reveal)*18);ctx.restore();
 const last=ease((t-4.55)/.75);ctx.save();ctx.globalAlpha=last;ctx.fillText('se prépare…',w/2,1077+(1-last)*18);ctx.restore();
 return result.toDataURL('image/jpeg',.94).split(',')[1];
};
</script></html>"""
s = s.replace("LOGO", base64.b64encode((Path("logos") / "BirdyGo-Atlas.svg").read_bytes()).decode())
fnt = base64.b64encode((work / "nunito-site.woff2").read_bytes()).decode()
s = s.replace(
    "<style>",
    "<style>@font-face{font-family:Nunito;src:url(data:font/woff2;base64,"
    + fnt
    + ') format("woff2");font-weight:200 1000}',
)
q = work / "atlas-film.html"
q.write_text(s, encoding="utf8")
ff = imageio_ffmpeg.get_ffmpeg_exe()
dest = Path("medias") / "BirdyGo-Atlas-teaser-vertical.mp4"
with sync_playwright() as pw:
    br = pw.chromium.launch(
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--no-sandbox"]
    )
    page = br.new_page(viewport={"width": 720, "height": 1280})
    page.goto(q.resolve().as_uri())
    page.evaluate("window.ready")
    run = subprocess.Popen(
        [
            ff,
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "image2pipe",
            "-framerate",
            "25",
            "-vcodec",
            "mjpeg",
            "-i",
            "pipe:0",
            "-i",
            str(Path("micros/agptek/sources/atlas-teaser-voix.wav")),
            "-af",
            "adelay=4550:all=1,apad",
            "-t",
            "8",
            "-vf",
            "scale=1080:1920:flags=lanczos,setsar=1",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(200):
        frame = base64.b64decode(page.evaluate("time=>window.frame(time)", i / 25))
        run.stdin.write(frame)
        if i in (0, 40, 90, 155):
            (work / f"film-frame-{i}.jpg").write_bytes(frame)
    run.stdin.close()
    assert run.wait() == 0
    br.close()
print(dest, dest.stat().st_size)
