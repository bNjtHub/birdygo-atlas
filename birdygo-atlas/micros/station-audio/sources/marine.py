"""Render the site logo finish from the assembled model without changing the STL files."""

import json
import sys
from base64 import b64encode
from pathlib import Path

from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parents[1] / "vues"
model = (out / "Atlas-station-audio.html").read_text("utf8")
scene = model[model.index("<script>") : model.index("let o=new T.Mesh")]
doc = (
    """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>BirdyGo Atlas · Marine et blanc</title>
<style>body{margin:0;text-align:center;background:#e6ebf0;color:#142d50;font:16px Segoe UI,sans-serif}
header{padding-top:3vh;letter-spacing:3px;font-weight:700;font-size:14px}
canvas{width:100%;height:72vh;display:block;touch-action:none}button{background:white;border:0;border-radius:20px;margin:3px;padding:9px 16px;color:inherit;font:inherit;cursor:pointer}button.active{background:#142d50;color:white}p{font-size:14px}</style>
<header>BIRDYGO ATLAS　 /　 LOGO DU SITE · THÈME CLAIR</header><canvas></canvas>
<button>Trois-quarts</button><button>Face</button><button>Logo</button><button>Profil</button><button>Sans bonnette</button>
<p>Glisser pour tourner · Molette pour zoomer · Teintes indicatives</p>"""
    + scene.replace("2.1));", "1.65));")
    .replace("2.1],[3", "1.9],[3")
    .replace(
        "for(const [id,color,data]",
        """const navy=0x13233a;
const stamp=document.createElement('canvas');stamp.width=3480;stamp.height=1280;
const ctx=stamp.getContext('2d');ctx.fillStyle='#fff';ctx.fillRect(0,0,3480,1280);
const logo=new T.CanvasTexture(stamp);logo.colorSpace=T.SRGBColorSpace;logo.anisotropy=8;
const svg=new Image();svg.onload=()=>{ctx.drawImage(svg,0,0,3480,1280);logo.needsUpdate=true;draw()};svg.src='data:image/svg+xml;base64,__SVG__';
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
let key=s.children.find(l=>l.isDirectionalLight);
key.position.multiplyScalar(75);key.castShadow=true;
Object.assign(key.shadow.camera,{left:-135,right:135,top:135,bottom:-135,near:1,far:800});
key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0002;key.shadow.normalBias=.09;
for(const [id,color,data]""",
    )
    + """
if(![0,1,2,3,5,6,7,9,10,11,13].includes(id))continue;
const screw=(id===1||id===5)&&color===0xabbccc;
const inlay=id===1&&!screw&&color!==0x163550;
if(inlay){
 const a=geo.attributes.position;
 for(let k=0;k<a.count;k++)a.setZ(k,a.getZ(k)>41.45?42:41.4)
}
let shade=screw?0xa9b3bf:id===1&&!inlay?0xfafaf8:[0,1,5,10,11].includes(id)?navy:[6,7,13].includes(id)?0x202634:id===9?0x34383d:color;
let map=null;
if(id===1&&!screw){
 let a=geo.attributes.position,uv=[];
 for(let k=0;k<a.count;k++)uv.push(((a.getX(k)+32.67)/.825+3.388)/87,1-((36-a.getY(k))/.825+4.987)/32);
 geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 if(inlay&&a.getY(0)<12)shade=0x19a7b3;
 else {shade=0xffffff;map=logo}
}
let o=new T.Mesh(geo,new T.MeshStandardMaterial({map,color:shade,roughness:screw?.32:.66,metalness:screw?.62:0}));
o.castShadow=o.receiveShadow=true;g[id].add(o);
if(screw){
 geo.computeBoundingBox();let a=geo.boundingBox,b=a.getCenter(new T.Vector3());
 for(let i=0;i<2;i++){let slot=new T.Mesh(new T.BoxGeometry(3,.66,.05),new T.MeshBasicMaterial({color:0x303743}));
 slot.position.set(b.x,b.y,a.max.z);slot.rotation.z=.45+i*Math.PI/2;o.add(slot)}
}
}
let seed=42;function rand(){seed=seed*16807%2147483647;return seed/2147483647}
let lines=[],colors=[];
for(let i=0;i<39000;i++){
 let z=rand()*1.7-.7,a=rand()*6.283,h=Math.sqrt(1-z*z),x=h*Math.cos(a),y=h*Math.sin(a),l=21+rand()*2.9;
 lines.push(x*20.8,-49+y*20.8,90+z*17.68,x*l+rand()-.5,-49+y*l-rand()*1.6,90+z*l*.85+rand()-.5);
 let t=.025+.25*rand()**3;colors.push(.015,.02,.025,t,t*1.05,t*1.1)
}
let fur=new T.BufferGeometry();fur.setAttribute('position',new T.Float32BufferAttribute(lines,3));fur.setAttribute('color',new T.Float32BufferAttribute(colors,3));g[9].add(new T.LineSegments(fur,new T.LineBasicMaterial({vertexColors:true})));
let mode,zoom,p;
const buttons=document.querySelectorAll('button');
function draw(){let a=c.clientWidth/c.clientHeight,h=Math.max(mode===2?24:95,(mode===2?48:80)/a)/zoom;
Object.assign(cam,{top:h,bottom:-h,left:-a*h,right:a*h});cam.position.z=500;cam.updateProjectionMatrix();r.setSize(c.clientWidth,c.clientHeight,false);r.render(s,cam)}
function view(i){mode=i;zoom=1;root.rotation.set(...[[.23,-.59],[0,0],[.09,-.18],[.12,1.26],[.32,.56]][i],0,'YXZ');
g.forEach((v,j)=>{v.visible=j!==9||i!==4;v.position.set(0,i===2?-20:16,i===2?-42:-39)});
buttons.forEach((b,j)=>b.className=i===j?'active':'');draw()}
buttons.forEach((b,i)=>b.onclick=()=>view(i));
"""
    + model[model.index("c.onpointerdown=") :].replace("view(4)", "view(0)")
)
svg = (out.parents[3] / "src/fugleramme/web/static/birdygo-atlas.svg").read_text("utf8")
svg = svg.split("@media")[0] + "</style>" + svg.split("</style>")[1]
svg = svg.replace('width="87mm" height="32mm"', 'width="3480" height="1280"')
name = "Marine-Blanc"
detail = "Marine-Logo"
if "--ams" in sys.argv:
    name, detail = "Atlas-AMS-4", "Atlas-AMS-4-Logo"
    # Render the exported inlays themselves, including the negative space of the eye.
    import trimesh as tm

    items = []
    for path in sorted((out.parent / "impression/AMS-4").glob("*.stl")):
        number, slot, _ = path.stem.split("-")
        vertices = tm.load(path).triangles.astype("<f4")
        items.append((number, int(slot), b64encode(vertices.tobytes()).decode()))
    assert len(items) == 6
    doc = doc.replace(
        "const inlay=", "if(id===10||(!screw&&(id===1||id===5)))continue;const inlay="
    ).replace("screw?0xa9b3bf", "screw?0x22252b")
    doc = doc.replace(
        "let seed=42;",
        """
for (const [part,slot,encoded] of """
        + json.dumps(items)
        + """){
 const geom=new T.BufferGeometry();
 geom.setAttribute('position',new T.BufferAttribute(new Float32Array(Uint8Array.from(atob(encoded),x=>x.charCodeAt(0)).buffer),3));
 if(part==='02')geom.rotateX(Math.PI).translate(0,0,42);
 else geom.translate(0,0,2.8/Math.hypot(1,.1)).rotateX(Math.PI/2+Math.atan(.1));
 geom.computeVertexNormals();
 const piece=new T.Mesh(geom,new T.MeshStandardMaterial({color:[navy,0xffffff,0x19a7b3,0xf4c542][slot-1],roughness:.7}));
 piece.castShadow=piece.receiveShadow=true;g[part==='02'?1:5].add(piece)
}
let seed=42;""",
    )
    doc = (
        doc.replace("LOGO DU SITE · THÈME CLAIR", "AMS · 4 COULEURS")
        .replace("Marine et blanc", "Aperçu AMS")
        .replace("Teintes indicatives", "Marine · Blanc · Turquoise · Jaune")
    )
doc = doc.replace("__SVG__", b64encode(svg.encode()).decode())
target = out / f"{name}.html"
target.write_text(doc, encoding="utf8")
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        channel="msedge", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    )
    page = browser.new_page(viewport={"width": 800, "height": 1200})
    page.on("pageerror", lambda e: print(e))
    page.goto(target.as_uri())
    page.wait_for_function("svg.complete && svg.naturalWidth > 0", timeout=4000)
    page.evaluate("""() => {c.style.width='800px';c.style.height='864px';draw()}""")
    page.locator("canvas").screenshot(path=out / f"{name}.png")
    page.locator("button").nth(2).click()
    page.evaluate("""() => {c.style.height='440px';draw()}""")
    page.locator("canvas").screenshot(path=out / f"{detail}.png")
    for i in [1, 3, 4, 0]:
        page.locator("button").nth(i).click()
        assert page.locator("button.active").count() == 1
    browser.close()
