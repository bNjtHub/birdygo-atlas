import base64
import json
from pathlib import Path

import numpy as np

p = Path
src = p("micros/agptek/sources/atlas-front.py").read_text("utf8")
exec(src[: src.index("svg = (", src.index("signature = at_origin"))])
raw = readstl(out / "casquette-AGPTEK-murale.stl")
groups = {}


def pack(tri):
    verts, idx = np.unique(
        np.round(tri.reshape(-1, 3) * 1000).astype("<i4"), axis=0, return_inverse=True
    )
    enc = lambda x: base64.b64encode(x.tobytes()).decode()
    return [enc(verts), enc(idx.astype("<u2"))]


groups["13233A"] = pack(np.stack([raw[:, :, 0] - 52, raw[:, :, 2], 80 - raw[:, :, 1]], axis=2))
sx, sy, _, _ = (tiny + a + b + c + dot).bounds()


def conv(s):
    return (
        s.scale((0.067, 0.067))
        .translate((0.4, -0.9))
        .translate(tuple(-np.array(mark.bounds()[:2])))
        .scale((0.285, 0.285))
    )


body = path("body") + path("tail")
up = path("upper").offset(6) - body
lo = path("lower").offset(6) - body - up
pieces = {
    "19A7B3": tiny - conv(up + lo),
    "F4C542": dot + c + conv(up),
    "E3A22B": conv(lo),
    "EEF1EC": a,
    "4FC3CC": b,
}
# Colour in the recessed wing strokes and eye using the paths of the original bird.
for col, s in pieces.items():
    ob = s.translate((-sx, -sy)).extrude(0.6)
    me = ob.to_mesh()
    v = me.vert_properties[me.tri_verts, :3]
    groups[col] = pack(
        np.stack([6.5 + w - 52 - v[:, :, 0], 4 + v[:, :, 2], 5.5 + h - v[:, :, 1]], axis=2)[
            :, ::-1, :
        ]
    )
wingpart = {}
for i, el in enumerate(bird.find(".//*[@id='wing']")):
    x1, y1, x2, y2 = map(float, re.findall(r"[0-9.]+", el.get("d")))
    wingpart[i] = (el.get("stroke"), conv(capsule(x1, y1, x2, y2, 15)))
wingpart[4] = ("#FFFFFF", conv(circle(171, 166.6, 5.4)))
for i, (col, s) in wingpart.items():
    ob = s.translate((-sx, -sy)).extrude(0.02)
    me = ob.to_mesh()
    v = me.vert_properties[me.tri_verts, :3]
    groups[col[1:] + ":" + str(i)] = pack(
        np.stack([6.5 + w - 52 - v[:, :, 0], 4 + v[:, :, 2], 5.5 + h - v[:, :, 1]], axis=2)[
            :, ::-1, :
        ]
    )
s = p("micros/agptek/sources/casquette-view.html").read_text("utf8")
start = s.index("const set=new T.Group()")
end = s.index("const arrow=new")
original = (
    s[start:end]
    .replace("1+random()*2", "1.25+random()*2.2")
    .replace("V(.4,.1,-1.2)", "V(.4,.1,-1.8)")
    .replace(".045+random()*.29", ".02+random()*.18")
)
js = (
    """
const T=THREE;
const canvas=document.querySelector('canvas'),scene=new T.Scene(),camera=new T.OrthographicCamera(-1,1,1,-1,.1,1200);
const renderer=new T.WebGLRenderer({canvas,antialias:true,preserveDrawingBuffer:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
scene.background=new T.Color(0xe4e6e2);
const V=(x,y,z)=>new T.Vector3(x,y,z),mat=(color)=>new T.MeshStandardMaterial({color,roughness:.72});
const steel=mat(0x838991),rubber=mat(0x26282a),bronze=mat(0xab8256);steel.metalness=.45;
function mesh(g,m,p=scene){const o=new T.Mesh(g,m);o.castShadow=true;o.receiveShadow=true;p.add(o);return o;}
const bytes=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer;
for(const [key,[positions,indices]] of Object.entries(GROUPS)){
 const g=new T.BufferGeometry(),pts=Float32Array.from(new Int32Array(bytes(positions)),n=>n*.001);
 g.setAttribute('position',new T.BufferAttribute(pts,3));g.setIndex(new T.BufferAttribute(new Uint16Array(bytes(indices)),1));
 const flat=g.toNonIndexed();flat.computeVertexNormals();mesh(flat,mat(parseInt(key.split(':')[0],16)));
}
""".replace("GROUPS", json.dumps(groups, separators=(",", ":")))
    + original
    + """
opened.forEach(o=>o.visible=false);
const wall=mesh(new T.BoxGeometry(750,5,700),mat(0xe5e7e2));wall.position.set(0,-2.8,25);
for(const x of [-35,35]){
 const head=rod(V(x,4,22),V(x,5.4,22),3.7,steel,scene,3.2);
 for(const angle of [0,Math.PI/2]){
 const groove=mesh(new T.BoxGeometry(4,.22,.62),rubber);groove.position.set(x,5.44,22);groove.rotation.y=angle+.35;}}
scene.add(new T.HemisphereLight(0xfffcf6,0xc0cede,1.9));
const light=new T.DirectionalLight(0xfff1de,2.25);light.position.set(-80,120,145);light.target.position.set(0,20,30);scene.add(light,light.target);
light.castShadow=true;light.shadow.mapSize.set(2048,2048);Object.assign(light.shadow.camera,{left:-105,right:105,top:100,bottom:-100,near:1,far:350});light.shadow.normalBias=.09;light.shadow.bias=-.0002;
const fill=new T.DirectionalLight(0xe1f2ff,.8);fill.position.set(100,100,35);scene.add(fill);
let angle=-19,el=-6,zoom=false;
function draw(){const w=canvas.clientWidth,h=canvas.clientHeight;if(!w||!h)return;
renderer.setSize(w,h,false);const aspect=w/h,span=zoom?Math.max(33,73/aspect):Math.max(113,151/aspect);
camera.top=span/2;camera.bottom=-span/2;camera.right=span*aspect/2;camera.left=-camera.right;
const focus=zoom?V(-20,5,11):V(0,26,34),r=220,az=angle*Math.PI/180,e=el*Math.PI/180;
camera.position.copy(focus).add(V(r*Math.sin(az)*Math.cos(e),r*Math.cos(az)*Math.cos(e),r*Math.sin(e)));
camera.up.set(0,0,1);camera.lookAt(focus);camera.updateProjectionMatrix();renderer.render(scene,camera);}
const full=document.querySelector('#full'),detail=document.querySelector('#detail');
function view(d){zoom=d;angle=d?-19:-19;el=d?-4:-6;full.setAttribute('aria-pressed',String(!d));detail.setAttribute('aria-pressed',String(d));draw()}
full.onclick=()=>view(false);detail.onclick=()=>view(true);
let last=null;canvas.onpointerdown=e=>{last=[e.clientX,e.clientY];canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{if(last){angle=Math.max(-75,Math.min(75,angle+(e.clientX-last[0])*.35));el=Math.max(-40,Math.min(45,el+(e.clientY-last[1])*.35));last=[e.clientX,e.clientY];draw()}};
canvas.onpointerup=canvas.onpointercancel=()=>last=null;canvas.onkeydown=e=>{if(e.key.startsWith('Arrow')){e.preventDefault();angle+=({'ArrowLeft':-5,'ArrowRight':5}[e.key]||0);el+=({'ArrowUp':4,'ArrowDown':-4}[e.key]||0);draw()}};
if(location.search.includes('photo'))document.body.classList.add('photo');
new ResizeObserver(draw).observe(canvas);view(location.search.includes('detail'));
"""
)
html = """<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BirdyGo Atlas · Micro extérieur</title><style>*{box-sizing:border-box}body{margin:0;background:#e4e6e2;color:#13233a;font:16px system-ui}main{display:grid;height:100dvh;grid-template-rows:1fr auto}canvas{width:100%;height:100%;min-height:0;touch-action:none;cursor:grab}nav{background:#eef1ec;padding:14px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:12px}button{border:1px solid #87959b;color:inherit;background:transparent;border-radius:20px;padding:8px 18px;font:inherit;cursor:pointer}button[aria-pressed=true]{background:#13233a;color:#fff}.photo nav{display:none}.photo main{grid-template-rows:1fr}</style><main><canvas aria-label="Casquette BirdyGo Atlas avec micro, bonnette et logo en relief" tabindex="0"></canvas><nav><button id="full">Montage</button><button id="detail">Gros plan du logo</button><small>Glisser pour tourner · Flèches au clavier</small></nav></main>"""
(out.parent / "vues" / "BirdyGo-Atlas-montage-3D.html").write_text(
    html
    + "<script>"
    + p("sources/three.min.js").read_text("utf8")
    + "</script><script>"
    + js
    + "</script></html>",
    encoding="utf8",
)
