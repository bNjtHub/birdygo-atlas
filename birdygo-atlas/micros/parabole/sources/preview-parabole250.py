import base64
from pathlib import Path

import numpy as np
from playwright.sync_api import sync_playwright

out = Path("micros/parabole/vues")
stem = "BirdyGo-parabole-250-assemblage"


def asset(name):
    t = np.frombuffer(
        (out.parent / "impression" / ("BirdyGo-parabole-250-" + name + ".stl")).read_bytes(),
        dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]),
        offset=84,
    )["v"]
    v, i = np.unique(t.reshape(-1, 3), axis=0, return_inverse=True)
    return (
        "["
        + ",".join(
            "'" + base64.b64encode(b).decode() + "'"
            for b in [v.astype("<f4").tobytes(), i.astype("<u2").tobytes()]
        )
        + "]"
    )


page = """<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>BirdyGo Atlas · Parabole 250</title><style>*{box-sizing:border-box}body{margin:0;background:#f2f1e9;color:#203e3c;font-family:Segoe UI,Arial,sans-serif}canvas{display:block;width:100vw;height:100dvh;touch-action:none;cursor:grab}header,footer{position:absolute;left:4vw}header{top:4vh;pointer-events:none}h1{font-size:clamp(23px,3vw,42px);margin:0;letter-spacing:-.04em}p{margin:5px 0;font-size:15px}footer{bottom:3vh;display:flex;gap:8px;align-items:center;flex-wrap:wrap}button{border:1px solid #879c94;background:#fff9;border-radius:20px;padding:8px 14px;color:#203e3c;cursor:pointer}button[aria-pressed=true]{background:#234e49;color:white}</style><header><h1>BirdyGo Atlas</h1><p>Parabole Ø 250 mm · Bras compact · poteau carré 40 × 40 mm (exemple)</p></header><footer><button id="all">Ensemble</button><button id="detail">Fixation du micro</button><button id="fur" aria-pressed="true">Bonnette</button><button id="back">Fixation arrière</button><button id="exploded">Vue éclatée</button></footer><script>THREELIB</script><script>
const T=THREE,scene=new T.Scene(),render=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});document.body.appendChild(render.domElement);scene.background=new T.Color(0xf2f1e9);render.setPixelRatio(Math.min(2,devicePixelRatio));render.outputColorSpace=T.SRGBColorSpace;
const group=new T.Group();scene.add(group);const vec=(x,y,z)=>new T.Vector3(x,y,z),mat=(color,metalness=0)=>new T.MeshStandardMaterial({color,roughness:.72,metalness});
function mesh(g,m,parent=group){const o=new T.Mesh(g,m);parent.add(o);return o}
function geom(pair){let bytes=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)).buffer;let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(bytes(pair[0])),3));g.setIndex(new T.BufferAttribute(new Uint16Array(bytes(pair[1])),1));g.computeVertexNormals();return g}
let q=geom(QUART);q.translate(-62.5,0,0);q.rotateY(Math.PI/2);for(let i=0;i<4;i++){mesh(q,mat([0x739c91,0x81a99b,0x799f94,0x88aa9e][i])).rotation.z=i*Math.PI/2}
let fit=new T.Group();group.add(fit);fit.rotation.z=Math.PI/4;
let arm=geom(ARM);arm.translate(-10,-6,62.5);mesh(arm,mat(0x2e524e),fit)
function rod(p,b,r,m,parent=fit,sides=20){let delta=b.clone().sub(p),o=mesh(new T.CylinderGeometry(r,r,delta.length(),sides),m,parent);o.position.copy(p.clone().lerp(b,.5));o.quaternion.setFromUnitVectors(vec(0,1,0),delta.normalize());return o}
let metal=mat(0x88969b,.7),dark=mat(0x252c30,.45);
for(let x of [123,133]){rod(vec(x,0,55),vec(x,0,67),1.5,metal);rod(vec(x,0,66.4),vec(x,0,68.4),3,metal,fit,6);rod(vec(x,0,54.5),vec(x,0,57),3,metal,fit,6)}
for(let i=0;i<4;i++){let axis=new T.Group();axis.rotation.z=i*Math.PI/2;group.add(axis);for(let x of [40,102]){let z=x*x/250-7;rod(vec(x,-5,z),vec(x,i===0?16:5,z),1.5,metal,axis);rod(vec(x,-5,z),vec(x,-3,z),3,metal,axis,6);rod(vec(x,i===0?11:3,z),vec(x,i===0?14:5.5,z),3,metal,axis,6)}}
function cable(points,r,m){let path=new T.CatmullRomCurve3(points.map(v=>vec(...v)));return mesh(new T.TubeGeometry(path,90,r,10,false),m,fit)}
// Indicative lavalier clip: jaws grip the thin end, body lies below the arm.
cable([[-6,0,65.6],[-9.8,0,65.4],[-11,0,63.4],[-9,0,61.1],[0,0,60],[6,0,57.5]],1.15,dark)
rod(vec(0,0,51),vec(13,0,56.5),3.7,dark);cable([[12,0,56.5],[19,1,56],[24,4,58],[39,4,60],[82,4,60.8],[111,5,60],[126,10,57],[139,11,45],[142,12,30]],1,mat(0x242829))
const puff=new T.Group();fit.add(puff);puff.position.set(-1,0,50);let core=mesh(new T.SphereGeometry(1,40,30),mat(0x3e4444),puff);core.scale.set(10,9,9)
let seed=17;function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}let pts=[],colors=[];for(let i=0;i<10500;i++){let z=2*rand()-1,a=rand()*6.28318,b=Math.sqrt(1-z*z),nx=b*Math.cos(a),ny=b*Math.sin(a),l=1+rand()*2.2,s=rand()*.15+.035;pts.push(nx*9.9,ny*8.9,z*8.9,nx*(10+l)-.5,ny*(9+l),z*(9+l)-.5);colors.push(s,s,s,s*1.6,s*1.65,s*1.65)}
let hairs=new T.BufferGeometry();hairs.setAttribute('position',new T.Float32BufferAttribute(pts,3));hairs.setAttribute('color',new T.Float32BufferAttribute(colors,3));puff.add(new T.LineSegments(hairs,new T.LineBasicMaterial({vertexColors:true})))
POLE_MODEL
scene.add(new T.HemisphereLight(0xfffcf2,0xaab8ad,2));let light=new T.DirectionalLight(0xfff5dd,2.4);light.position.set(-150,250,350);scene.add(light);let fill=new T.DirectionalLight(0xffffff,.8);fill.position.set(200,-100,-50);scene.add(fill)
let cam=new T.PerspectiveCamera(32,1,1,2000);cam.up.set(0,1,0);let target=vec(0,0,26),yaw=-.73,pitch=.20,dist=765;function draw(){let w=innerWidth,h=innerHeight;render.setSize(w,h,false);cam.aspect=w/h;cam.updateProjectionMatrix();let r=dist*Math.max(1,1.05/cam.aspect);cam.position.copy(target).add(vec(Math.sin(yaw)*Math.cos(pitch)*r,Math.sin(pitch)*r,Math.cos(yaw)*Math.cos(pitch)*r));cam.lookAt(target);render.render(scene,cam)}
function view(mode){parts(mode===3);target=mode===1?vec(1,0,57):(mode===2?vec(55,10,-10):vec(10,0,0));yaw=[-.73,-.85,2.00,-1.30][mode];pitch=mode===2?-.40:mode===1?.06:.20;dist=[765,160,490,900][mode];draw()}
document.getElementById('all').onclick=()=>view(0);detail.onclick=()=>view(1);back.onclick=()=>view(2);exploded.onclick=()=>view(3);fur.onclick=()=>{puff.visible=!puff.visible;fur.setAttribute('aria-pressed',puff.visible);draw()};let c=render.domElement,xy;c.onpointerdown=e=>{xy=[e.clientX,e.clientY];c.setPointerCapture(e.pointerId)};c.onpointermove=e=>{if(!xy)return;yaw-=(e.clientX-xy[0])*.009;pitch=Math.max(-1.5,Math.min(1.5,pitch+(e.clientY-xy[1])*.009));xy=[e.clientX,e.clientY];draw()};c.onpointerup=c.onpointercancel=()=>xy=null;c.onwheel=e=>{e.preventDefault();dist=Math.max(80,Math.min(1600,dist*Math.exp(e.deltaY*.001)));draw()};onresize=draw;draw();
</script></html>"""
page = (
    page.replace(
        "POLE_MODEL", Path("micros/parabole/sources/pole-preview.js").read_text(encoding="utf8")
    )
    .replace("THREELIB", Path("sources/three.min.js").read_text(encoding="utf8"))
    .replace("geom(QUART)", "geom(" + asset("quart") + ")")
    .replace("geom(ARM)", "geom(" + asset("bras") + ")")
)
page = page.replace("geom(BRACKET)", "geom(" + asset("support-carre") + ")")
dest = out / (stem + ".html")
dest.write_text(page, encoding="utf8")
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    p = b.new_page(viewport={"width": 1060, "height": 760})
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.goto(dest.resolve().as_uri())
    p.wait_for_selector("canvas")
    p.locator("footer").evaluate("e=>e.style.visibility='hidden'")
    p.screenshot(path=str(out / (stem + ".png")))
    p.locator("footer").evaluate("e=>e.style.visibility=''")
    p.click("#back")
    p.screenshot(path=str(out / "BirdyGo-bras-discret-arriere.png"))
    p.click("#exploded")
    p.screenshot(path=str(out / "BirdyGo-parabole-250-fixation.png"))
    p.click("#all")
    p.click("#detail")
    p.click("#fur")
    assert p.locator("#fur").get_attribute("aria-pressed") == "false"
    assert not errors, errors
    b.close()
