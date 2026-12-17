"""Refresh station meshes in existing X1C multi-plate projects after ams.py."""

import os
import subprocess
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import trimesh as tm

station = Path(__file__).resolve().parents[1]
projects = station.parents[1] / "impression"
base = station / "impression"
studio = Path(os.environ.get("BAMBUSTUDIO", "C:/Program Files/Bambu Studio/bambu-studio.exe"))
core = "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
prod = "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"
ET.register_namespace("", core)
ET.register_namespace("p", prod)
ET.register_namespace("BambuStudio", "http://schemas.bambulab.com/package/2021")

sources = {
    "Cuve": 1,
    "09 Joint TPU 95A": 9,
    "Plateau cable": 8,
    "Rail gauche": 6,
    "Rail droit": 6,
    "Tirette": 7,
    "Casquette": 3,
    "Facade": 2,
}


def meta(node, k):
    return node.find(f"metadata[@key='{k}']").get("value")


def write_mesh(node, mesh, origin):
    assert mesh.is_volume
    block = node.find("{*}mesh")
    block.clear()
    points = ET.SubElement(block, "vertices")
    for x, y, z in mesh.vertices - origin:
        ET.SubElement(points, "vertex", x=f"{x:.8g}", y=f"{y:.8g}", z=f"{z:.8g}")
    faces = ET.SubElement(block, "triangles")
    for a, b, c in mesh.faces:
        ET.SubElement(faces, "triangle", v1=str(a), v2=str(b), v3=str(c))


def links_xml(links):
    # Studio expects unprefixed Relationship elements.
    ET.register_namespace("", "http://schemas.openxmlformats.org/package/2006/relationships")
    data = ET.tostring(links, encoding="utf-8", xml_declaration=True)
    ET.register_namespace("", core)
    return data


def set_value(obj, key, value):
    field = obj.find(f"metadata[@key='{key}']")
    if field is None:
        field = ET.Element("metadata", key=key)
        obj.insert(0, field)
    field.set("value", str(value))


def add_seal(files, model, settings, count):
    # Reuse the TPU preset of a grommet, on the same plate and external spool.
    plate = settings.findall("plate")[-1]
    set_value(
        plate,
        "plater_name",
        "TPU 95A - Joint et passe-cables" + (" et cales" if count == 6 else ""),
    )
    if count == 6:
        # Keep the four 74 mm frame spacers clear of the 76 mm centre gasket.
        for cfg in settings.findall("object"):
            label = meta(cfg, "name")
            if not label.startswith("Cale-"):
                continue
            index = cfg.get("id")
            item = model.find(f"./{{*}}build/{{*}}item[@objectid='{index}']")
            values = item.get("transform").split()
            values[-3] = str(742.4 + (82 if label.endswith("droite") else -82))
            item.set("transform", " ".join(values))
    name = "09 Joint TPU 95A"
    existing = next((x for x in settings.findall("object") if meta(x, "name") == name), None)
    if existing is not None:
        return
    resources = model.find("{*}resources")
    build = model.find("{*}build")
    example = next(x for x in settings.findall("object") if meta(x, "name") == "Micro 3.6 mm")
    sample_id = example.get("id")
    idx = str(2 + max(int(c.get("id")) for c in resources))
    pid = str(int(idx) - 1)
    cfg = deepcopy(example)
    cfg.set("id", idx)
    set_value(cfg, "name", name)
    part = cfg.find("part")
    part.set("id", pid)
    part.set("uuid", str(uuid4()))
    set_value(part, "name", name)
    settings.insert(len(settings.findall("object")), cfg)
    group = deepcopy(resources.find(f"{{*}}object[@id='{sample_id}']"))
    group.set("id", idx)
    component = group.find("./{*}components/{*}component")
    component.set("objectid", pid)
    file = component.get(f"{{{prod}}}path").lstrip("/")
    path = "3D/Objects/gasket.model"
    contents = ET.fromstring(files[file])
    raw = contents.find("./{*}resources/{*}object")
    raw.set("id", pid)
    component.set(f"{{{prod}}}path", "/" + path)
    item = deepcopy(build.find(f"{{*}}item[@objectid='{sample_id}']"))
    item.set("objectid", idx)
    v = item.get("transform").split()
    # Both original projects put the two inserts at +/-12 mm about the plate centre.
    v[-3] = str(float(v[-3]) + 12)
    item.set("transform", " ".join(v))
    for node in [group, component, raw, item]:
        node.set(f"{{{prod}}}UUID", str(uuid4()))
    files[path] = ET.tostring(contents, encoding="utf-8", xml_declaration=True)
    rel = "3D/_rels/3dmodel.model.rels"
    links = ET.fromstring(files[rel])
    link = deepcopy(links[0])
    link.set("Target", "/" + path)
    link.set("Id", "rel-seal")
    links.append(link)
    files[rel] = links_xml(links)
    resources.append(group)
    build.append(item)
    instance = deepcopy(plate.find("model_instance"))
    set_value(instance, "object_id", idx)
    set_value(
        instance,
        "identify_id",
        1 + max(int(meta(o, "identify_id")) for o in settings.findall("./plate/model_instance")),
    )
    plate.append(instance)


def plate_project(filename, layouts):
    """Reuse the station's PETG and external TPU presets, with one material per plate."""
    with ZipFile(projects / "BirdyGo-Atlas-Station-audio-X1C.3mf") as z:
        files = {
            k: z.read(k)
            for k in ("[Content_Types].xml", "_rels/.rels", "Metadata/project_settings.config")
        }
        original = ET.fromstring(z.read("Metadata/model_settings.config"))
        model = ET.fromstring(z.read("3D/3dmodel.model"))
        rel = "3D/_rels/3dmodel.model.rels"
        links = ET.fromstring(z.read(rel))
        settings = ET.Element("config")
        templates = {}
        for material, template in [("PETG", "Cuve"), ("TPU 95A externe", "09 Joint TPU 95A")]:
            cfg = next(x for x in original.findall("object") if meta(x, "name") == template)
            idx = cfg.get("id")
            resources = model.find("{*}resources")
            build = model.find("{*}build")
            source = resources.find(f"{{*}}object[@id='{idx}']")
            item = build.find(f"{{*}}item[@objectid='{idx}']")
            contents = ET.fromstring(
                z.read(
                    source.find("./{*}components/{*}component").get(f"{{{prod}}}path").lstrip("/")
                )
            )
            templates[material] = cfg, source, item, contents
    resources.clear()
    for element in list(build):
        build.remove(element)
    link = deepcopy(links[0])
    links.clear()
    plates = []
    n = 0
    assert len(layouts) in (2, 4)
    for index, (label, material, parts) in enumerate(layouts):
        plate = ET.Element("plate")
        for k, v in {
            "plater_id": index + 1,
            "plater_name": f"{label} - {material}",
            "locked": "false",
            "filament_map_mode": "Auto For Flush",
            "filament_maps": "1 1 1 1 1",
            "filament_volume_maps": "0 0 0 0 0",
        }.items():
            set_value(plate, k, v)
        for name, file, x in parts:
            n += 1
            cx = x + 307.2 * (index % 2)
            cy = 128 - 307.2 * (index // 2)
            oid, pid = str(n * 2), str(n * 2 - 1)
            obj, group, placement, data = map(deepcopy, templates[material])
            mesh = tm.load(base / file)
            obj.set("id", oid)
            set_value(obj, "name", name)
            obj.find("metadata[@face_count]").set("face_count", str(len(mesh.faces)))
            part = obj.find("part")
            part.set("id", pid)
            part.set("uuid", str(uuid4()))
            set_value(part, "name", name)
            part.find("mesh_stat").set("face_count", str(len(mesh.faces)))
            settings.append(obj)
            path = f"3D/Objects/object_{n}.model"
            raw = data.find("./{*}resources/{*}object")
            raw.set("id", pid)
            write_mesh(raw, mesh, mesh.bounds.mean(0))
            group.set("id", oid)
            comp = group.find("./{*}components/{*}component")
            comp.set("objectid", pid)
            comp.set(f"{{{prod}}}path", "/" + path)
            placement.set("objectid", oid)
            placement.set("transform", f"1 0 0 0 1 0 0 0 1 {cx} {cy} {mesh.extents[2] / 2}")
            for node in [group, comp, raw, placement]:
                node.set(f"{{{prod}}}UUID", str(uuid4()))
            resources.append(group)
            build.append(placement)
            files[path] = ET.tostring(data, encoding="utf-8", xml_declaration=True)
            reference = deepcopy(link)
            reference.set("Target", "/" + path)
            reference.set("Id", f"rel-{n}")
            links.append(reference)
            instance = ET.SubElement(plate, "model_instance")
            for k, v in {"object_id": oid, "instance_id": 0, "identify_id": 100 + n}.items():
                set_value(instance, k, v)
        plates.append(plate)
    settings.extend(plates)
    ET.SubElement(settings, "assemble")
    files[rel] = links_xml(links)
    export(files, model, settings, base / filename, len(layouts))


fixture = (
    "Gabarit visse",
    "PETG",
    [
        ("Socle rainure", "gabarits/Test-rainure-PETG.stl", 90),
        ("Couvercle 4 mm", "gabarits/Test-couvercle-PETG.stl", 166),
    ],
)


def housing_project():
    plate_project(
        "Cuve-X1C.3mf",
        [
            fixture,
            ("Cuve rainuree", "PETG", [("Cuve", "01-Cuve.stl", 128)]),
        ],
    )


def sample_project():
    tpu = "TPU 95A externe"
    plate_project(
        "Joint-TPU-X1C.3mf",
        [
            fixture,
            (
                "Essais A gauche et B droite",
                tpu,
                [
                    ("A - 32 mm", "gabarits/Test-joint-TPU.stl", 94),
                    ("B - 32 mm", "gabarits/Test-joint-TPU-B.stl", 162),
                ],
            ),
            ("Joint A", tpu, [("A - 76 x 122 mm", "09-Joint-TPU.stl", 128)]),
            ("Joint B", tpu, [("B - 76 x 122 mm", "09-Joint-TPU-B.stl", 128)]),
        ],
    )


def refresh(project, count, *, alternative=None):
    with ZipFile(project) as z:
        files = {k: z.read(k) for k in z.namelist()}
    model = ET.fromstring(files["3D/3dmodel.model"])
    settings = ET.fromstring(files["Metadata/model_settings.config"])
    add_seal(files, model, settings, count)
    updated = set()
    for obj in settings.findall("object"):
        name = meta(obj, "name")
        if name not in sources:
            continue
        idx = obj.get("id")
        group = model.find(f"./{{*}}resources/{{*}}object[@id='{idx}']")
        components = group.findall("./{*}components/{*}component")
        paths = {c.get(f"{{{prod}}}path").lstrip("/") for c in components}
        assert len(paths) == 1
        path = paths.pop()
        contents = ET.fromstring(files[path])
        meshes = []
        for c in components:
            pid = c.get("objectid")
            part = obj.find(f"part[@id='{pid}']")
            n = sources[name]
            if n == 9:
                source = base / ("09-Joint-TPU-B.stl" if alternative else "09-Joint-TPU.stl")
                if alternative:
                    for node in [obj, part]:
                        set_value(node, "name", f"{name} - B")
                    set_value(
                        settings.findall("plate")[-1],
                        "plater_name",
                        "TPU 95A - Joint B et passe-cables",
                    )
            elif n in [2, 3]:
                slot = meta(part, "extruder")
                source = next((base / "AMS-4").glob(f"{n:02}-{slot}-*.stl"))
            else:
                source = next(base.glob(f"{n:02}-*.stl"))
            mesh = tm.load(source)
            meshes.append((mesh, part, c, pid))
        bounds = np.array([mesh.bounds for mesh, *_ in meshes])
        low = bounds[:, 0].min(0)
        origin = (low + bounds[:, 1].max(0)) / 2
        total = 0
        for mesh, part, c, pid in meshes:
            center = mesh.bounds.mean(0)
            x, y, z = center - origin
            c.set("transform", f"1 0 0 0 1 0 0 0 1 {x} {y} {z}")
            part.find("metadata[@key='matrix']").set(
                "value", f"1 0 0 {x} 0 1 0 {y} 0 0 1 {z} 0 0 0 1"
            )
            part.find("mesh_stat").set("face_count", str(len(mesh.faces)))
            total += len(mesh.faces)
            write_mesh(contents.find(f"./{{*}}resources/{{*}}object[@id='{pid}']"), mesh, center)
        obj.find("metadata[@face_count]").set("face_count", str(total))
        files[path] = ET.tostring(contents, encoding="utf-8", xml_declaration=True)
        for item in model.findall(f"./{{*}}build/{{*}}item[@objectid='{idx}']") + settings.findall(
            f"./assemble/assemble_item[@object_id='{idx}']"
        ):
            v = item.get("transform").split()
            assert v[:9] == ["1", "0", "0", "0", "1", "0", "0", "0", "1"]
            v[-1] = str(origin[2] - low[2])
            item.set("transform", " ".join(v))
        updated.add(name)
    assert updated == set(sources)
    export(files, model, settings, alternative or project, count)


def export(files, model, settings, project, count):
    files["3D/3dmodel.model"] = ET.tostring(model, encoding="utf-8", xml_declaration=True)
    files["Metadata/model_settings.config"] = ET.tostring(
        settings, encoding="utf-8", xml_declaration=True
    )
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        source = folder / "input.3mf"
        with ZipFile(source, "w", ZIP_DEFLATED) as z:
            for k, v in files.items():
                z.writestr(k, v)
        subprocess.run(
            [studio, "--outputdir", folder, "--export-3mf", project.name, source],
            cwd=folder,
            check=True,
        )
        output = folder / project.name
        with ZipFile(output) as z:
            cfg = ET.fromstring(z.read("Metadata/model_settings.config"))
            assert len(cfg.findall("plate")) == count
            assert len(cfg.findall("object")) == len(settings.findall("object"))
            assert all(len(o.findall("part")) for o in cfg.findall("object"))
            assert z.testzip() is None
        project.write_bytes(output.read_bytes())


def station_b():
    refresh(
        projects / "BirdyGo-Atlas-Station-audio-X1C.3mf",
        4,
        alternative=projects / "BirdyGo-Atlas-Station-audio-B-X1C.3mf",
    )


if __name__ == "__main__":
    station_b()
    refresh(projects / "BirdyGo-Atlas-Station-audio-X1C.3mf", 4)
    refresh(projects / "BirdyGo-Atlas-Complet-X1C.3mf", 6)
    sample_project()
    housing_project()
