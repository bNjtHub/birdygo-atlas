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


def add_second_seal(files, model, settings):
    # Clone A's TPU preset once. The B mesh is loaded by refresh below.
    plate = settings.findall("plate")[-1]
    name = "09 Joint TPU 95A - B"
    existing = next((x for x in settings.findall("object") if meta(x, "name") == name), None)
    if existing is not None:
        return
    resources = model.find("{*}resources")
    build = model.find("{*}build")
    example = next(
        x for x in settings.findall("object") if meta(x, "name") == "09 Joint TPU 95A - A"
    )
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
    path = "3D/Objects/gasket_B.model"
    contents = ET.fromstring(files[file])
    raw = contents.find("./{*}resources/{*}object")
    raw.set("id", pid)
    component.set(f"{{{prod}}}path", "/" + path)
    item = deepcopy(build.find(f"{{*}}item[@objectid='{sample_id}']"))
    item.set("objectid", idx)
    for node in [group, component, raw, item]:
        node.set(f"{{{prod}}}UUID", str(uuid4()))
    files[path] = ET.tostring(contents, encoding="utf-8", xml_declaration=True)
    rel = "3D/_rels/3dmodel.model.rels"
    links = ET.fromstring(files[rel])
    link = deepcopy(links[0])
    link.set("Target", "/" + path)
    link.set("Id", "rel-seal-B")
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


def arrange_seals(files, model, settings, count):
    # Local bed coordinates in mm, seen from the front of the printer.
    # On the six-plate project each insert fits inside its own gasket.
    plate = settings.findall("plate")[-1]
    set_value(
        plate,
        "plater_name",
        "TPU 95A - A gauche, B droite et inserts" + (" et cales" if count == 6 else ""),
    )
    positions = {
        "09 Joint TPU 95A - A": (64, 128),
        "09 Joint TPU 95A - B": (192, 128),
    }
    if count == 6:
        positions = {
            "09 Joint TPU 95A - A": (44, 92),
            "09 Joint TPU 95A - B": (128, 92),
            "Micro 3.6 mm": (44, 92),
            "Alim 5 mm": (128, 92),
            "Cale-bas-droite": (212, 92),
            "Cale-bas-gauche": (44, 203),
            "Cale-haut-gauche": (128, 203),
            "Cale-haut-droite": (212, 203),
        }
    for obj in settings.findall("object"):
        if meta(obj, "name") == "09 Joint TPU 95A":
            for node in (obj, obj.find("part")):
                set_value(node, "name", "09 Joint TPU 95A - A")
    add_second_seal(files, model, settings)
    for obj in settings.findall("object"):
        label = meta(obj, "name")
        if label not in positions:
            continue
        x, y = positions.pop(label)
        idx = obj.get("id")
        for item in model.findall(f"./{{*}}build/{{*}}item[@objectid='{idx}']") + settings.findall(
            f"./assemble/assemble_item[@object_id='{idx}']"
        ):
            v = item.get("transform").split()
            v[-3:-1] = [str(x + (614.4 if count == 6 else 307.2)), str(y - 307.2)]
            item.set("transform", " ".join(v))
    assert not positions


def plate_project(filename, label, template, parts):
    """Build a single plate using the matching station preset."""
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
        cfg = next(x for x in original.findall("object") if meta(x, "name") == template)
        idx = cfg.get("id")
        resources = model.find("{*}resources")
        build = model.find("{*}build")
        source = resources.find(f"{{*}}object[@id='{idx}']")
        item = build.find(f"{{*}}item[@objectid='{idx}']")
        contents = ET.fromstring(
            z.read(source.find("./{*}components/{*}component").get(f"{{{prod}}}path").lstrip("/"))
        )
    resources.clear()
    for element in list(build):
        build.remove(element)
    link = deepcopy(links[0])
    links.clear()
    plate = ET.Element("plate")
    for k, v in {
        "plater_id": 1,
        "plater_name": label,
        "locked": "false",
        "filament_map_mode": "Auto For Flush",
        "filament_maps": "1 1 1 1 1",
        "filament_volume_maps": "0 0 0 0 0",
    }.items():
        set_value(plate, k, v)
    for n, (name, file, cx) in enumerate(parts, 1):
        oid, pid = str(n * 2), str(n * 2 - 1)
        obj, group, placement, data = map(deepcopy, (cfg, source, item, contents))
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
        placement.set("transform", f"1 0 0 0 1 0 0 0 1 {cx} 128 {mesh.extents[2] / 2}")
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
    settings.append(plate)
    ET.SubElement(settings, "assemble")
    files[rel] = links_xml(links)
    export(files, model, settings, base / filename, 1)


def clip_projects():
    for name, file in [
        ("Casquette", "03-Casquette.stl"),
        ("Test-pince", "gabarits/Test-pince.stl"),
    ]:
        plate_project(name + "-X1C.3mf", name + " - PETG", "Cuve", [(name, file, 128)])


def housing_project():
    plate_project("Cuve-X1C.3mf", "Cuve rainuree - PETG", "Cuve", [("Cuve", "01-Cuve.stl", 128)])


def seal_project():
    plate_project(
        "Joint-TPU-X1C.3mf",
        "TPU 95A externe - A gauche et B droite",
        "09 Joint TPU 95A",
        [
            ("A - 76 x 122 mm", "09-Joint-TPU.stl", 64),
            ("B - 76 x 122 mm", "09-Joint-TPU-B.stl", 192),
        ],
    )


def remove_old_slider(files, model, settings):
    slider = next((o for o in settings.findall("object") if meta(o, "name") == "Tirette"), None)
    if slider is None:
        return
    idx = slider.get("id")
    resources = model.find("{*}resources")
    group = resources.find(f"{{*}}object[@id='{idx}']")
    path = group.find("./{*}components/{*}component").get(f"{{{prod}}}path")
    resources.remove(group)
    settings.remove(slider)
    build = model.find("{*}build")
    build.remove(build.find(f"{{*}}item[@objectid='{idx}']"))
    for plate in settings.findall("plate"):
        for inst in plate.findall("model_instance"):
            if meta(inst, "object_id") == idx:
                plate.remove(inst)
    assembly = settings.find("assemble")
    for item in assembly.findall(f"assemble_item[@object_id='{idx}']"):
        assembly.remove(item)
    assert all(c.get(f"{{{prod}}}path") != path for c in resources.findall(".//{*}component"))
    del files[path.lstrip("/")]
    key = "3D/_rels/3dmodel.model.rels"
    links = ET.fromstring(files[key])
    for link in list(links):
        if link.get("Target").lstrip("/") == path.lstrip("/"):
            links.remove(link)
    files[key] = links_xml(links)


def refresh(project, count, *, alternative=None, both=False):
    with ZipFile(project) as z:
        files = {k: z.read(k) for k in z.namelist()}
    model = ET.fromstring(files["3D/3dmodel.model"])
    settings = ET.fromstring(files["Metadata/model_settings.config"])
    remove_old_slider(files, model, settings)
    lookup = sources.copy()
    if both:
        arrange_seals(files, model, settings, count)
        del lookup["09 Joint TPU 95A"]
        lookup.update({"09 Joint TPU 95A - A": 9, "09 Joint TPU 95A - B": 9})
    updated = set()
    for obj in settings.findall("object"):
        name = meta(obj, "name")
        if name not in lookup:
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
            n = lookup[name]
            if n == 9:
                single_b = alternative and not both
                source = base / (
                    "09-Joint-TPU-B.stl"
                    if single_b or name.endswith(" - B")
                    else "09-Joint-TPU.stl"
                )
                if single_b:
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
    assert updated == set(lookup)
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


def both_projects():
    refresh(
        projects / "BirdyGo-Atlas-Station-audio-X1C.3mf",
        4,
        alternative=projects / "BirdyGo-Atlas-Station-audio-AB-X1C.3mf",
        both=True,
    )
    refresh(projects / "BirdyGo-Atlas-Complet-X1C.3mf", 6, both=True)


if __name__ == "__main__":
    station_b()
    refresh(projects / "BirdyGo-Atlas-Station-audio-X1C.3mf", 4)
    both_projects()
    seal_project()
    housing_project()
    clip_projects()
