import base64
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg as ff
from playwright.sync_api import sync_playwright

p = Path(__file__).resolve().parent
work = p / "render"
work.mkdir(exist_ok=True)
demo = "demo" in sys.argv
dest = work / "silent.mp4"
js = """
{
setLayout('view');
const stage=document.createElement('canvas'),pen=stage.getContext('2d');
stage.width=1080;stage.height=1920;
const brand=new Image(),paper=new Image();
const shadow=document.createElement('canvas'),shade=shadow.getContext('2d');
shadow.width=1080;shadow.height=1530;
const logoFont=new FontFace('AtlasNunito','url(/atlas/story-font.woff2)',{weight:'200 1000'});
document.fonts.add(logoFont);const readyFont=logoFont.load();

brand.src='/atlas/atlas.svg';paper.src='/atlas/paper.png';
const serif=new FontFace('Book','url(/assets/fonts/Fraunces-Variable-latin2.woff2)',{weight:'100 900'});
document.fonts.add(serif);const loadBook=serif.load();
const ease=t=>t<=0?0:t>=1?1:t*t*(3-2*t);
let lastShot=-1;
window.take=async ([shot,clock])=>{
 const t=shot===0?Math.max(0,clock-3):clock;
 await Promise.all([readyFont,loadBook,paper.decode(),brand.decode(),document.fonts.ready]);
 const modelCanvas=renderer.domElement;
 modelCanvas.style.cssText='position:absolute!important;flex:none!important;width:720px!important;height:1020px!important';
 if(lastShot<0)renderer.setPixelRatio(1.5);renderer.setClearColor(0xffffff,0);
 const u=ease(t);
 /* camera */
 lastShot=shot;
 draw();
 if(t<.001)console.log(modelCanvas.width,modelCanvas.height);
 if(modelCanvas.width*17!==modelCanvas.height*12)throw Error('aspect ratio');
 pen.fillStyle='#f6f3e9';pen.fillRect(0,0,1080,1920);
 const pan=shot?ease(t/2):0;
 pen.save();
 if(shot && t<2)pen.drawImage(window.previous,-1080*pan,0);
 if(shot)pen.translate(1080*(1-pan),0);
 shade.clearRect(0,0,1080,1530);shade.drawImage(modelCanvas,0,0);
 shade.globalCompositeOperation='source-in';shade.fillStyle='#19283c';shade.fillRect(0,0,1080,1530);shade.globalCompositeOperation='source-over';
 pen.save();pen.globalAlpha=.14;pen.drawImage(shadow,-60,192);pen.restore();
 pen.drawImage(modelCanvas,0,94);pen.restore();
 const time=clock+[0,16,31][shot];
 if((shot===0&&clock===16)||(shot===1&&clock===15))return stage.toDataURL('image/jpeg',.97).split(',')[1];
 pen.drawImage(brand,389,45,302,111);
 const cards=[
 [0,3.8,'Qui chante','dans le jardin ?'],
 [3.8,8.35,'Les oiseaux du jour','sur un écran à encre électronique.'],
 [8.35,12.7,'Quatre cales imprimées en 3D','maintiennent l’écran dans le cadre.'],
 [12.7,16.3,'Au dos, la carte EE02','reçoit la planche en Wi-Fi.'],
 [16.3,19.5,'Et dehors ?',''],
 [19.5,23.5,'Sous son abri, le micro','capte les chants du jardin.'],
 [23.5,27.6,'La station transmet le son','au serveur en Wi-Fi.'],
 [27.6,31.7,'BirdNET-Go reconnaît','les espèces à leur chant.'],
 [31.7,35.6,'Atlas compose la planche','au fil des découvertes.'],
 [35.6,40,'Du chant à l’image.','birdygo.app/atlas']
 ];
 for(const [a,b,line,sub] of cards){
  if(time<a||time>=b)continue;
  const enter=ease((time-a)/.45),exit=ease((b-time)/.36);
  pen.save();pen.globalAlpha=enter*exit;pen.translate(540,1600+(1-enter)*18);
  pen.textAlign='center';pen.fillStyle='#13233a';pen.font='640 '+(a===0||a===35.6?88:68)+'px Book';
  pen.fillText(line,0,sub?0:30,986);
  pen.fillStyle='#096e75';pen.font=a===0?'650 88px Book':a===35.6?'800 48px AtlasNunito':'650 53px AtlasNunito';
  pen.fillText(sub,0,94,980);
  pen.restore();
 }
 return stage.toDataURL('image/jpeg',.955).split(',')[1];
}
}
"""
poses = [
    """
 mode=2;
 const s=Math.max(0,t-2);
 const open=ease((s-5.3)/2.8),close=ease((s-9.65)/2.9),spread=open-close;
 $('spread').value=spread*100;window.movieSpread=spread;
 const yawMic=-.18+.58*ease(s/5.15)-.36*ease((s-10.0)/2.95);
 root.rotation.set(.16+.075*spread,yawMic,0,'YXZ');
 zoom=1.44/(1+.76*spread);
 position();
 for(const g of groups){
   g.position.x+=(g.position.z+46)*.85-6*spread;
   g.position.y-=(g.position.z+46)*.78-14*spread;
 }
 const arrival=spread;
 for(const id of [3,9]){groups[id].position.y-=arrival*30;groups[id].position.z+=arrival*8;}
""",
    """
 if(lastShot!==shot)select(0);
 if(!window.initial)window.initial=[wood,mat,screen,guides,back,direct,controls,stand,amsLid,usbLid].map(o=>[o,o.position.clone()]);
 const e=shot===2?0:ease((t-5.3)/2.8)-ease((t-9.65)/2.9);
 const offsets=[-154,-92,-25,-25,59,59,59,178,65,65];
 window.initial.forEach(([obj,pos],k)=>{obj.position.copy(pos);obj.position.z+=offsets[k]*e});
 lead.position.set(0,-Math.sin(tilt)*59*e,Math.cos(tilt)*59*e);
 ribbon.visible=true;
 yaw=t<5?t*Math.PI/5:Math.PI+1.09*(1-Math.pow(1-Math.min(1,(t-5)/3.47),2))-.56*ease((t-9.6)/3.2);
 pitch=tilt+.14*e;
 zoom=.968-.305*e;
 if(shot===2){yaw=-.33+.33*ease((clock-1.6)/3.2);pitch=tilt;}
""",
]
cmd = [ff.get_ffmpeg_exe(), "-loglevel", "error", "-y"]
if not demo:
    enc = subprocess.Popen(
        cmd
        + [
            "-f",
            "image2pipe",
            "-framerate",
            "24",
            "-i",
            "-",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-threads",
            "4",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            "-movflags",
            "+faststart",
            str(dest),
        ],
        stdin=subprocess.PIPE,
    )
last = None
with sync_playwright() as pw:
    b = pw.chromium.launch(
        channel="msedge",
        args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"],
    )
    for idx, shots in [(1, [0]), (0, [1]), (1, [2])]:
        name = ["station-audio", "cadre"][idx]
        pg = b.new_page(viewport={"width": 1000, "height": 1000})
        pg.on("pageerror", lambda e: print(e, flush=True))
        url = "https://film.invalid/atlas/" + name + "/"

        def prep(route, *, idx=idx):
            editor = [
                "micros/station-audio/vues/Editeur-station-audio.html",
                "cadres/cadre/vues/Editeur-cadre.html",
            ][idx]
            s = (p.parent / editor).read_text("utf8")
            mark = "\n})()\n</script></html>"
            if idx == 1:
                image = (p / "portrait.e6").read_bytes()
                start = s.index("img.src=", s.index("const display=box(screen"))
                end = s.index(";await img.decode()", start)
                s = (
                    s[:start]
                    + """{
     const pix=atob('"""
                    + base64.b64encode(image[20:]).decode()
                    + """'),cv=document.createElement('canvas');
     cv.width=1200;cv.height=1600;
     const ctx=cv.getContext('2d'),buf=ctx.createImageData(1200,1600),rgba=new Uint32Array(buf.data.buffer);
     const palette=[0xff1a1814,0xfffaffff,0xff1bc7f5,0xff222bab,0,0xffa45a39,0xff367d36];
     for(let j=0;j<pix.length;j++){
       const i=(j%480000),dest=Math.floor(i/300)*1200+(i%300)*2+(j>=480000?600:0);
       rgba[dest]=palette[pix.charCodeAt(j)>>4];rgba[dest+1]=palette[pix.charCodeAt(j)&15];
     }
     ctx.putImageData(buf,0,0);img.src=cv.toDataURL();
    }"""
                    + s[end:]
                )
            if idx == 0:
                s = s.replace("+$('spread').value/100", "(window.movieSpread??0)")
            assert mark in s
            route.fulfill(
                content_type="text/html; charset=utf-8",
                body=s.replace(mark, js.replace("/* camera */", poses[idx]) + mark),
            )

        pg.route("**/*", lambda r: r.abort())
        for asset in ["atlas.svg", "paper.png", "Fraunces-Variable-latin2.woff2"]:
            pg.route(
                "**/" + asset,
                lambda r: r.fulfill(path=p / r.request.url.split("/")[-1]),
            )
        pg.route(
            "**/story-font.woff2",
            lambda r: r.fulfill(path=p.parent / "sources/nunito-site.woff2"),
        )
        pg.route(url, prep)
        pg.goto(url)
        pg.wait_for_function("typeof window.take==='function'", timeout=5000)
        if last is not None:
            pg.evaluate(
                """async data=>{window.previous=new Image();window.previous.src='data:image/jpeg;base64,'+data;await window.previous.decode()}""",
                last,
            )
        for shot in shots:
            print(shot, flush=True)
            samples = [
                [1, 5, 8, 11.6, 15, 16],
                [1, 4, 7, 10.5, 14, 15],
                [0.9, 2, 3, 4, 6, 7.9],
            ][shot]
            for i in range(len(samples) if demo else [385, 361, 192][shot]):
                sec = samples[i] if demo else i / 24
                last = pg.evaluate("arg=>window.take(arg)", [shot, sec])
                data = base64.b64decode(last)
                if demo:
                    (work / f"sc{shot * 6 + i:02}.jpg").write_bytes(data)
                elif shot == 2 or i < [384, 360][shot]:
                    enc.stdin.write(data)
        pg.close()
    b.close()
if demo:
    subprocess.run(
        cmd
        + [
            "-i",
            str(work / "sc%02d.jpg"),
            "-vf",
            "scale=144:256,tile=6x3",
            "-frames:v",
            "1",
            str(work / "sc.jpg"),
        ],
        check=True,
    )
else:
    enc.stdin.close()
    if enc.wait():
        raise RuntimeError("Video encoding failed")

if not demo:
    subprocess.run([sys.executable, str(p / "score.py")], check=True)
    subprocess.run(
        cmd
        + [
            "-i",
            str(dest),
            "-i",
            str(work / "musique.wav"),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            str(work / "atlas-face.mp4"),
        ],
        check=True,
    )
