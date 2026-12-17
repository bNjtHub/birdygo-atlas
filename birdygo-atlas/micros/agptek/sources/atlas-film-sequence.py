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
s = s.replace("const bytes=s=>", "const signature=[];const bytes=s=>").replace(
    "mesh(flat,mat(parseInt(key.split(':')[0],16)));",
    "const obj=mesh(flat,mat(parseInt(key.split(':')[0],16)));if(key!=='13233A')signature.push(obj);",
)
s += "\nconst ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};\nconst result=document.createElement('canvas'),w=1080,h=1920;result.width=w;result.height=h;const ctx=result.getContext('2d');\nconst plane=new T.Plane(V(1,0,0),0);renderer.localClippingEnabled=true;signature.forEach(o=>{o.material.clippingPlanes=[plane];o.material.clipShadows=true});\nrenderer.setSize(w,h,false);window.ready=document.fonts.load('850 90px Nunito');\nwindow.frame=t=>{\n const shell=ease(t/.85),sig=ease((t-1.6)/1.6),arrive=ease((t-3.85)/2.1),lock=ease((t-5.95)/.35),wide=ease((t-3.1)/2.1);\n plane.constant=-8+56*sig;signature.forEach(o=>o.visible=sig>0);\n set.visible=t>=3.85;set.position.set(17*(1-arrive),72*(1-arrive)+5*(1-lock),-170*(1-arrive));set.rotation.y=.35*(1-arrive);\n opened.forEach(o=>o.visible=lock<.6);closed.forEach(o=>o.visible=lock>=.6);\n const glance=ease((t-1.25)/1.5)*(1-wide),end=ease((t-6.1)/3);\n const az=(-34+23*ease(t/4)-13*ease((t-4)/5))*Math.PI/180;\n const el=(11-16*ease(t/3)-5*wide+4*end)*Math.PI/180;\n const span=251-7*shell-68*glance+10*wide-5*end,target=V(-20*glance,24-8*glance,34-20*glance-5*end);\n camera.top=span/2;camera.bottom=-span/2;camera.right=span*w/h/2;camera.left=-camera.right;\n camera.position.copy(target).add(V(220*Math.sin(az)*Math.cos(el),220*Math.cos(az)*Math.cos(el),220*Math.sin(el)));camera.up.set(0,0,1);camera.lookAt(target);camera.updateProjectionMatrix();renderer.render(scene,camera);\n ctx.drawImage(canvas,0,0,w,h);\n ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#13233a';ctx.font='850 89px Nunito';\n for(const [text,start,y] of [['Quelque chose',6.55,1440],['se prépare…',6.95,1540]]){\n const u=ease((t-start)/.65);ctx.save();ctx.globalAlpha=u;ctx.fillText(text,w/2,y+24*(1-u));ctx.restore();}\n return result.toDataURL('image/jpeg',.95).split(',')[1];\n};\n</script></html>\n"
fnt = base64.b64encode((work / "nunito-site.woff2").read_bytes()).decode()
s = s.replace(
    "<style>",
    "<style>@font-face{font-family:Nunito;src:url(data:font/woff2;base64,"
    + fnt
    + ') format("woff2");font-weight:200 1000}',
)
q = work / "atlas-film-sequence.html"
q.write_text(s, encoding="utf8")
ff = imageio_ffmpeg.get_ffmpeg_exe()
dest = Path("medias") / "BirdyGo-Atlas-teaser-silencieux.mp4"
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
            "-an",
            "-t",
            "9.6",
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
            "-movflags",
            "+faststart",
            str(dest),
        ],
        stdin=subprocess.PIPE,
    )
    for i in range(240):
        frame = base64.b64decode(page.evaluate("time=>window.frame(time)", i / 25))
        run.stdin.write(frame)
        if i in (0, 22, 78, 128, 168, 220):
            (work / f"sequence-frame-{i}.jpg").write_bytes(frame)
    run.stdin.close()
    assert run.wait() == 0
    br.close()
print(dest, dest.stat().st_size)
