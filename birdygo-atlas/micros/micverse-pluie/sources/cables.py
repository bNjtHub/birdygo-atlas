import base64
import json
from io import BytesIO
from pathlib import Path

import numpy as np
import trimesh as tm
from manifold3d import Manifold as M, Mesh
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

here = Path(__file__).parent
out = here.parent / "vues"
data = (out / "Atlas-Micverse-Pluie.html").read_text(encoding="utf8")
parts = json.loads(data.split("for(const [id,color,data] of ")[1].split("){\nlet geo")[0])


def curve(points):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return CubicSpline(d, points)(np.linspace(0, d[-1], int(d[-1] * 2) + 1))


p = [[1, -31, 14.6], [1, -35, 15], [3, -37, 19], [8, -34, 24], [14, -29, 25], [19, -21, 25]]


def lane(i):
    a = np.deg2rad(240 - i * 60)
    return 23.6 + 4.1 * np.cos(a), 29.4 + 4.4 * np.sin(a)


levels = [lane(i) for i in range(6)]
for i, (r, z) in enumerate(levels):
    r2 = [21, 21, 21, 25.8, 25.8, 25.8][i]
    z2 = [25, 29.3, 33.6, 33.6, 29.3, 25][i]
    p.extend([[r, -11, z], [r2, 3, z2]])
    p.extend([[r2 * np.cos(t), 18 + r2 * np.sin(t), z2] for t in np.linspace(0, np.pi, 13)])
    p.extend([[-r2, 3, z2], [-r, -11, z]])
    if i < 5:
        for t in np.linspace(0, np.pi, 13)[1:-1]:
            rr, h = lane(i + t / np.pi)
            p.append([-rr * np.cos(t), -11 - rr * np.sin(t), h])
p.extend(
    [
        [-23, -21, 25],
        [-17, -29, 24.5],
        [-10, -33, 23],
        [-5, -36, 20],
        [-3, -41, 15],
        [-3, -44, 14.6],
        [-3, -47, 14.6],
        [-3, -52, 14.6],
        [-3, -56, 14.6],
        [-3, -65, 14.6],
    ]
)
wire = curve(p)
wire[wire[:, 1] < -51, ::2] = [-3, 14.6]
d = np.linalg.norm(np.diff(wire, axis=0), axis=1).sum()
low = (1500 - d + 65 + 58 - 9 * np.pi / 2 - 15.2 * np.pi - 4) / 2
print("inside, loop y", d, low)
points = [[-3, -65, 14.6], [-3, -95, 14.6], [-3, -low + 7, 14.6], [-3, -low, 14.6]]
points.extend(
    [
        [-3 + 3 * t / np.pi, -low - 15.2 * np.sin(t), 29.8 - 15.2 * np.cos(t)]
        for t in np.linspace(0, np.pi, 19)[1:]
    ]
)
points.extend([[0, -low + 7, 45], [0, -90, 45]])
points.extend([[0, -58 + 9 * np.sin(t), 54 - 9 * np.cos(t)] for t in np.linspace(0, np.pi / 2, 9)])
points.append([0, -49, 58])
outer = curve(points)
pairs = cKDTree(wire).query_pairs(3.6, output_type="ndarray")
bad = pairs[np.diff(pairs).ravel() > 12]
print("close", len(bad), wire[bad[:1]])


def vertices(b):
    return np.frombuffer(base64.b64decode(b), dtype=np.float32).reshape(-1, 3)


for j, color, b in parts:
    if j in [0, 7, 13, 12, 4] and color != 0x192939:
        tri = tm.Trimesh(vertices(b), np.arange(len(vertices(b))).reshape(-1, 3))
        m = M(Mesh(tri.vertices.astype("float32"), tri.faces.astype("uint32")))
        # Allow for the inscribed 64-sided bore in the fitted TPU model.
        gap = 1.696 if j == 13 else 1.70
        hits = [q for q in wire[::5] if m.min_gap(M.sphere(0.1, 8).translate(q), 2) < gap]
        assert not hits, (j, hits[0])

assert len(bad) == 0
objects = []
for j, color, b in parts:
    if (
        j == 12
        and color == 0x192939
        or j == 3
        and color == 0x182634
        or j == 2
        and color == 0x202C38
        and vertices(b)[:, 1].min() < -40
    ):
        continue
    if j == 2 and color == 0x192230:
        color = 0x465269
    if j == 2 and color == 0x202C38:
        color = 0xF07317
    if j == 13:
        color = 0x587AE4
    if j == 8:
        color = 0xFFCB49
    if j == 4:
        color = 0x50758A
    objects.append([j, color, b])
    if j in [0, 7, 8, 13]:
        a = vertices(b)
        tri = tm.Trimesh(a, np.arange(len(a)).reshape(-1, 3))
        cut = M(Mesh(tri.vertices.astype("float32"), tri.faces.astype("uint32"))) ^ M.cube(
            [44, 25, 40]
        ).translate([-21, -65, 0])
        m = cut.to_mesh()
        if len(m.tri_verts):
            objects.append(
                [
                    14 + j,
                    color,
                    base64.b64encode(
                        m.vert_properties[m.tri_verts, :3].astype("float32").tobytes()
                    ).decode(),
                ]
            )
v = (here / "viewer.html").read_text(encoding="utf8")
engine = (
    v[v.index("const T=") : v.index("let mode")]
    .replace("[0,1,2,3,4,5,6,7,8,9,10,11,12,13]", "Array.from({length:32})")
    .replace("__PARTS__", json.dumps(objects))
    .replace("id<2&&data.length>50000", "[0,7,8,12,13,14,21,22,27].includes(id)")
)
print("total", d + np.linalg.norm(np.diff(outer, axis=0), axis=1).sum())
doc = (
    """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>BirdyGo Atlas · Montage des câbles</title><style>
body{background:#edf3f4;margin:0;color:#153752;text-align:center;font:16px Segoe UI,sans-serif}header{font-weight:bold;font-size:13px;letter-spacing:2px;color:#007367;padding:12px}canvas{width:100%;height:55vh;display:block;touch-action:none}nav{display:flex;justify-content:center;flex-wrap:wrap;gap:4px}button{color:inherit;background:white;font:inherit;border:none;border-radius:20px;padding:7px 12px;cursor:pointer}button.active{background:#143855;color:white}h2{font-size:21px;margin:6px}p{margin:5px auto;max-width:740px;padding:0 12px}small{display:block;color:#546578;margin:9px}input{width:210px;accent-color:#e66a17;vertical-align:middle}</style>
<header>BIRDYGO ATLAS　 /　 MICVERSE PLUIE　 •　 1,50 m</header><nav></nav><canvas></canvas><h2></h2><p></p><div id=trace>USB　<input type=range min=0 max=1000 value=1000>　Micro</div><small>Glisser pour tourner · Molette pour zoomer · Orange = micro · Gris = alimentation · Chemin indicatif</small>
<script>"""
    + (here.parents[2] / "sources/three.min.js").read_text(encoding="utf8")
    + "</script><script>"
    + engine
    + """
const path=new T.CatmullRomCurve3(__PATH__.map(a=>new T.Vector3(...a)));
function tube(group,curve,n,rad,color){
let geo=new T.TubeGeometry(curve,n,rad,12,false);
group.add(new T.Mesh(geo,new T.MeshStandardMaterial({color})));return geo}
for (let [x,radius,col] of [[-3,1.8,0xf16a19],[15,2.5,0x465269]]){
tube(g[x<0?17:18],new T.LineCurve3(new T.Vector3(x,-18,14.6),new T.Vector3(x,-100,14.6)),4,radius,col)}
const cord=tube(g[15],path,1500,1.8,0xf16a19);
for(let x of [-24,24]){
let u=new T.Mesh(new T.BoxGeometry(12,2.4,.85),new T.MeshStandardMaterial({color:0x00b7a3}));
for(let z of [19.9,36.3]){let a=u.clone();a.position.set(x,3,z);g[16].add(a)}
for(let i of [-5.5,5.5]){let a=u.clone();a.rotation.y=1.5708;a.scale.x=1.42;a.position.set(x+i,3,28);g[16].add(a)}}
const views=[
['1 · Préparation','Ouvrir chaque insert à vide','Après impression, fais une coupe droite au milieu du bord arrondi jusqu’au trou, sur toute l’épaisseur. Écarte la fente pour y placer la gaine. Garde le bord plat intact.',[0,13,7],[6,-59,37,42,-.8,-.4]],
['2 · Micro','Glisser le bleu à gauche','Cuve ouverte face à toi, place le rebord large à l’intérieur. Descends l’insert 04 avec le câble du micro dans le U gauche, arrondi vers le fond de la cuve.',[0,13,7],[6,-59,26,34,-.78,-.44]],
['3 · Alimentation','Installer le turquoise à droite','Place le 05 avec le câble 5 V dans le U droit. Vérifie que les fentes se referment et que les deux bords plats arrivent presque au ras du rebord.',[0,13,7],[6,-59,21,30,-.85,-.35]],
['4 · Coupe','Les rebords restent dans la cuve','Vue intérieure de la paroi basse. Les épaulements larges retiennent les inserts vers l’extérieur. Le joint continu de façade passe sur les deux plats.',[14,21,27],[2,-56,19,29,.84,-.58]],
['5 · Plateau','Préparer le plateau 08','Passe deux liens fins dans les paires de fentes. Oriente la découpe vers les ports USB et les quatre tubes vers le couvercle. Présente le plateau au-dessus des plots.',[0,2,4,7,8,12,13],[0,0,33,81,.35,-.65]],
['6 · Enroulement','Former six tours ovales souples','Branche le micro sur USB. Range le surplus en deux rangées de trois tours. Les deux brins ressortent par la découpe du bas. Déplace le curseur pour suivre le fil.',[12,2,4],[0,1,24,55,.16,-.23]],
['7 · Liens','Maintenir les boucles sur le plateau','Ferme les deux liens turquoise sans écraser la gaine. Emboîte le plateau sur les quatre plots et garde le joint périphérique dégagé.',[0,2,4,6,7,8,12,13,16],[0,0,20,73,.18,-.36]],
['8 · Trajet','Du port USB au Micverse','Environ 1,27 m dedans, 23 cm dehors dans cet exemple. Laisse la boucle descendre sous la cuve avant de remonter au micro. Ajuste selon la souplesse réelle du câble.',[0,2,3,4,5,6,7,8,10,11,12,13,16],[0,-46,42,119,-.15,-.96]]];
const bar=document.querySelector('input');let mode,zoom,p;
function draw(){let a=c.clientWidth/c.clientHeight,h=views[mode][4][3]*Math.max(1,1/a)/zoom;Object.assign(cam,{top:h,bottom:-h,left:-a*h,right:a*h});cam.position.z=500;cam.updateProjectionMatrix();r.setSize(c.clientWidth,c.clientHeight,false);r.render(s,cam)}
function view(i){mode=i;zoom=1;let [name,title,copy,ids,[x,y,z,h,rx,ry]]=views[i];
g.forEach((v,j)=>{v.visible=i<4?ids.includes(j)||j===17||j===18:ids.includes(j)||j===15;v.position.set(-x,-y,-z+(i===4&&j===12?38:i===0?[7,13,17,18].includes(j)?31:0:i===1&&[7,18].includes(j)?17:0))});
root.rotation.set(rx,ry,0,'YXZ');
document.querySelector('h2').textContent=title;document.querySelector('p').textContent=copy;
document.querySelector('#trace').hidden=i<5;bar.value=1000;
cord.setDrawRange(i<5?1250*72:0,i<5?106*72:1500*72);
document.querySelectorAll('button').forEach((b,j)=>b.className=i===j?'active':'');draw()}
bar.oninput=()=>{cord.setDrawRange(0,Math.floor(bar.value*1.5)*72);draw()};
views.forEach(([n])=>{let b=document.createElement('button');b.textContent=n;document.querySelector('nav').append(b)});
""".replace("__PATH__", json.dumps(np.vstack([wire[::4], outer[::4]]).round(3).tolist()))
    + v[v.index("document.querySelectorAll('button').forEach((b,i)") :].replace(
        "view(4)", "view(0)"
    )
)
html = out / "Montage-cables.html"
html.write_text(doc, encoding="utf8")
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        channel="msedge", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    )
    page = browser.new_page(viewport={"width": 680, "height": 1200})
    page.on("pageerror", lambda e: print(e))
    page.goto(html.as_uri())
    for name, ids, titles in [
        ("Passage", [1, 2, 3], ["04   Micro · TPU", "05   Alimentation · TPU", "Coupe du montage"]),
        (
            "Rangement",
            [4, 5, 6],
            ["08   Plateau amovible", "Six tours ovales", "Deux liens souples"],
        ),
    ]:
        panel = Image.new("RGB", (1440, 535), "#edf3f4")
        for k, i in enumerate(ids):
            page.locator("button").nth(i).click(timeout=3000)
            panel.paste(
                Image.open(BytesIO(page.locator("canvas").screenshot())).resize((480, 466)),
                (480 * k, 62),
            )
            ImageDraw.Draw(panel).text(
                (240 + 480 * k, 32),
                titles[k],
                font=ImageFont.truetype("segoeuib.ttf", 24),
                anchor="mm",
                fill="#153752",
            )
        panel.save(out / (name + ".png"))
    page.locator("button").nth(7).click()
    page.locator("input").fill("450")
    browser.close()
