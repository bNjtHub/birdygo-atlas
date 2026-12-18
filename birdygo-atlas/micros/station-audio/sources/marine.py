import os

"""Render the site logo finish from the assembled model without changing the STL files."""

import json
from base64 import b64encode
from pathlib import Path

import trimesh as tm
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parents[1] / "vues"
items = []
for path in sorted((out.parent / "impression/AMS-4").glob("*.stl")):
    number, slot, _ = path.stem.split("-")
    vertices = tm.load(path).triangles.astype("<f4")
    items.append((number, int(slot), b64encode(vertices.tobytes()).decode()))
assert len(items) == 6

model = (out / "Atlas-station-audio.html").read_text("utf8")
scene = model[model.index("<script>") : model.index("let o=new T.Mesh")]
doc = (
    """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>BirdyGo Atlas · Aperçu AMS</title>
<style>body{margin:0;text-align:center;background:#e6ebf0;color:#142d50;font:16px Segoe UI,sans-serif}
header{padding-top:3vh;letter-spacing:3px;font-weight:700;font-size:14px}
canvas{width:100%;height:72vh;display:block;touch-action:none}button{background:white;border:0;border-radius:20px;margin:3px;padding:9px 16px;color:inherit;font:inherit;cursor:pointer}button.active{background:#142d50;color:white}p{font-size:14px}</style>
<header>BIRDYGO ATLAS　 /　 AMS · 4 COULEURS</header><canvas></canvas>
<button>Trois-quarts</button><button>Face</button><button>Logo</button><button>Profil</button><button>Sans bonnette</button>
<p>Glisser pour tourner · Molette pour zoomer · Marine · Blanc · Turquoise · Jaune</p>"""
    + scene.replace("2.1));", "1.65));")
    .replace("2.1],[3", "1.9],[3")
    .replace(
        "for(const [id,color,data]",
        """const navy=0x13233a;
r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
let key=s.children.find(l=>l.isDirectionalLight);
key.position.multiplyScalar(75);key.castShadow=true;
Object.assign(key.shadow.camera,{left:-135,right:135,top:135,bottom:-135,near:1,far:800});
key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0002;key.shadow.normalBias=.09;
for(const [id,color,data]""",
    )
    + """
// Replace the original facade, visor and integrated tab with their printable AMS parts.
if(![0,1,2,3,5,6,7,9,13].includes(id))continue;
const screw=(id===1||id===5)&&color===0xabbccc;
if((id===1||id===5)&&!screw)continue;
const shade=screw?0x22252b:id===0?navy:[6,7,13].includes(id)?0x202634:id===9?0x34383d:color;
let o=new T.Mesh(geo,new T.MeshStandardMaterial({color:shade,roughness:screw?.32:.66,metalness:screw?.62:0}));
o.castShadow=o.receiveShadow=true;g[id].add(o);
if(screw){
 geo.computeBoundingBox();let a=geo.boundingBox,b=a.getCenter(new T.Vector3());
 for(let i=0;i<2;i++){let slot=new T.Mesh(new T.BoxGeometry(3,.66,.05),new T.MeshBasicMaterial({color:0x303743}));
 slot.position.set(b.x,b.y,a.min.z>60?a.min.z:a.max.z);slot.rotation.z=.45+i*Math.PI/2;o.add(slot)}
}
}
for (const [part,slot,encoded] of __AMS_PARTS__){
 const geom=new T.BufferGeometry();
 geom.setAttribute('position',new T.BufferAttribute(new Float32Array(Uint8Array.from(atob(encoded),x=>x.charCodeAt(0)).buffer),3));
 if(part==='02')geom.rotateX(Math.PI).translate(0,0,42);
 else geom.translate(0,0,2.8/Math.hypot(1,.1)).rotateX(Math.PI/2+Math.atan(.1));
 geom.computeVertexNormals();
 const piece=new T.Mesh(geom,new T.MeshStandardMaterial({color:[navy,0xffffff,0x19a7b3,0xf4c542][slot-1],roughness:.7}));
 piece.castShadow=piece.receiveShadow=true;g[part==='02'?1:5].add(piece)
}
let seed=42;function rand(){seed=seed*16807%2147483647;return seed/2147483647}
let lines=[],colors=[];
for(let i=0;i<39000;i++){
 let z=rand()*1.7-.7,a=rand()*6.283,h=Math.sqrt(1-z*z),x=h*Math.cos(a),y=h*Math.sin(a),l=22+rand()*2.9;
 lines.push(x*21.8,-49+y*21.8,90+z*18.53,x*l+rand()-.5,-49+y*l-rand()*1.6,90+z*l*.85+rand()-.5);
 let t=.06+.69*rand()**2*(.68+.32*Math.sin(a*7+z*4));colors.push(.015,.02,.025,t,t*1.05,t*1.1)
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
name, detail = "Atlas-AMS-4", "Atlas-AMS-4-Logo"
doc = doc.replace("__AMS_PARTS__", json.dumps(items))
target = out / f"{name}.html"
target.write_text(doc, encoding="utf8")
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        **(
            {"executable_path": os.environ["ATLAS_CHROMIUM"]}
            if "ATLAS_CHROMIUM" in os.environ
            else {"channel": "msedge"}
        ),
        args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
    )
    page = browser.new_page(viewport={"width": 800, "height": 1200})
    page.on("pageerror", lambda e: print(e))
    page.set_content(target.read_text(encoding="utf8"))
    page.evaluate("""() => {c.style.width='800px';c.style.height='864px';draw()}""")
    page.locator("canvas").screenshot(path=out / f"{name}.png")
    page.locator("button").nth(2).click()
    page.evaluate("""() => {c.style.height='440px';draw()}""")
    page.locator("canvas").screenshot(path=out / f"{detail}.png")
    for i in [1, 3, 4, 0]:
        page.locator("button").nth(i).click()
        assert page.locator("button.active").count() == 1
    browser.close()
