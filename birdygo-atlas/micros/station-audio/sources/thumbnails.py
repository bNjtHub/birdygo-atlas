"""Generate plate previews from the 3MF meshes when Studio runs without OpenGL."""

import base64
import json
import os
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from playwright.sync_api import sync_playwright

station = Path(__file__).resolve().parents[1]
atlas = station.parents[1]
render = """
items=>{
 const T=THREE, s=new T.Scene(), r=new T.WebGLRenderer({alpha:true,antialias:false});
 const cam=new T.OrthographicCamera(-128,128,128,-128,1,1600);
 const sun=new T.DirectionalLight(0xffffff,2.1);
 sun.position.set(-2,-3,5);
 s.add(sun,new T.AmbientLight(0xffffff,1.35));
 const objects=items.map(([id,color,data])=>{
   const geo=new T.BufferGeometry();
   const pos=new Float32Array(Uint8Array.from(atob(data),c=>c.charCodeAt(0)).buffer);
   geo.setAttribute("position",new T.BufferAttribute(pos,3));
   geo.computeVertexNormals();
   const obj=new T.Mesh(geo);
   s.add(obj);
   return [obj,new T.MeshLambertMaterial({color}),new T.MeshBasicMaterial({color}),
     new T.MeshBasicMaterial({color:((id&255)<<16)|(id&65280)|((id>>16)&255)})];
 });
 const image=(mode,size,top=false)=>{
    for(const obj of objects)obj[0].material=obj[mode];
    r.setSize(size,size,false);
    r.outputColorSpace=mode===3?T.LinearSRGBColorSpace:T.SRGBColorSpace;
    cam.position.set(...(top?[0,0,500]:[300,-420,500]));
    cam.up.set(...(top?[0,1,0]:[0,0,1]));
    cam.zoom=top?1:.76;
    cam.lookAt(0,0,top?0:8);
    cam.updateProjectionMatrix(); r.render(s,cam);
    return r.domElement.toDataURL().split(",")[1];
 };
 const result=[image(1,512),image(1,128),image(2,512),image(1,512,true),image(3,512,true)];
 r.dispose();r.forceContextLoss();return result;
}
"""


def meta(node, k):
    return node.find(f"metadata[@key='{k}']").get("value")


def transform(node, verts):
    matrix = np.fromstring(node.get("transform"), sep=" ").reshape(4, 3)
    return verts @ matrix[:3] + matrix[3]


def preview(project, page):
    with ZipFile(project) as z:
        files = {k: z.read(k) for k in z.namelist()}
    model = ET.fromstring(files["3D/3dmodel.model"])
    config = ET.fromstring(files["Metadata/model_settings.config"])
    colors = json.loads(files["Metadata/project_settings.config"])["filament_colour"]
    for plate in config.findall("plate"):
        n = meta(plate, "plater_id")
        if len(config.findall("plate")) > 2 and n not in (
            "1",
            "3",
            str(len(config.findall("plate"))),
        ):
            continue
        items = []
        for instance in plate.findall("model_instance"):
            ident = int(meta(instance, "identify_id"))
            idx = meta(instance, "object_id")
            obj = config.find(f"object[@id='{idx}']")
            item = model.find(f"./{{*}}build/{{*}}item[@objectid='{idx}']")
            offset = np.fromstring(item.get("transform"), sep=" ")[-3:-1]
            center = 128 + np.round((offset - 128) / 307.2) * 307.2
            group = model.find(f"./{{*}}resources/{{*}}object[@id='{idx}']")
            for c in group.findall("./{*}components/{*}component"):
                pid = c.get("objectid")
                part = obj.find(f"part[@id='{pid}']")
                slot = part.find("metadata[@key='extruder']")
                color = colors[
                    int(slot.get("value") if slot is not None else meta(obj, "extruder")) - 1
                ]
                path = c.get(
                    "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"
                )
                data = ET.fromstring(files[path.lstrip("/")])
                mesh = data.find(f"./{{*}}resources/{{*}}object[@id='{pid}']/{{*}}mesh")
                verts = np.array(
                    [[float(v.get(k)) for k in "xyz"] for v in mesh.find("{*}vertices")]
                )
                faces = np.array(
                    [[int(t.get("v" + k)) for k in "123"] for t in mesh.find("{*}triangles")]
                )
                xyz = transform(item, transform(c, verts))
                xyz[:, :2] -= center
                assert np.max(np.abs(xyz[:, :2])) <= 128 and xyz[:, 2].min() >= -0.001
                items.append(
                    [ident, color, base64.b64encode(xyz[faces].astype("<f4").tobytes()).decode()]
                )
        paths = [f"plate_{n}", f"plate_{n}_small", f"plate_no_light_{n}", f"top_{n}", f"pick_{n}"]
        for filename, encoded, key in zip(
            paths,
            page.evaluate(render, items),
            ["thumbnail_file", None, "thumbnail_no_light_file", "top_file", "pick_file"],
            strict=True,
        ):
            path = f"Metadata/{filename}.png"
            files[path] = base64.b64decode(encoded)
            if key and plate.find(f"metadata[@key='{key}']") is None:
                node = ET.Element("metadata", key=key, value=path)
                plate.insert(len(plate.findall("metadata")), node)
    files["Metadata/model_settings.config"] = ET.tostring(
        config, encoding="utf-8", xml_declaration=True
    )
    with ZipFile(project, "w", ZIP_DEFLATED) as z:
        for name, value in files.items():
            z.writestr(name, value)


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=os.environ.get("ATLAS_CHROMIUM"),
            args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader"],
        )
        page = browser.new_page()
        page.add_script_tag(path=atlas / "sources/three.min.js")
        for path in [
            station / "impression/AMS-4/BirdyGo-Atlas-AMS.3mf",
            station / "impression/Joint-TPU-X1C.3mf",
            station / "impression/Cuve-X1C.3mf",
            atlas / "impression/BirdyGo-Atlas-Station-audio-X1C.3mf",
            atlas / "impression/BirdyGo-Atlas-Complet-X1C.3mf",
        ]:
            preview(path, page)
        browser.close()
