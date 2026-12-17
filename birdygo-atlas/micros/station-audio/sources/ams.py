"""Build the face and visor inlays and a Bambu project after build.py."""

import json
import os
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
import trimesh as tm
from manifold3d import CrossSection as C, Manifold as M, Mesh

base = Path(__file__).resolve().parents[1] / "impression"
out = base / "AMS-4"
out.mkdir(exist_ok=True)
colors = ["#13233A", "#FFFFFF", "#19A7B3", "#F4C542"]
names = ["Marine", "Blanc", "Turquoise", "Jaune"]


def load(index):
    return tm.load(next(base.glob(f"{index:02}-*.stl")))


t = load(2)
lid = M(Mesh(t.vertices.astype("f"), t.faces.astype("uint32")))
blank = lid.slice(2).simplify(0.001)
logo = (blank - lid.slice(3.7)).simplify(0.002)


white, teal, yellow = C(), C(), C()
for piece in logo.decompose():
    x, y, _, _ = piece.bounds()
    if x < -30:
        # Split the beak at the cheek and recover the eye and wing cutouts.
        mask = C([[(-34, 27), (-28.2, 27), (-29, 29), (-29.1, 30.2), (-28.8, 33), (-34, 33)]])
        teal += piece - mask
        yellow += piece ^ mask
        holes = sorted(
            (C([a[::-1]]) for a in piece.to_polygons() if a[:, 0].min() > -30),
            key=lambda h: h.bounds()[0],
        )
        assert len(holes) == 5
        white += holes[1] + holes[3] + holes[4]
        yellow += holes[2]
    elif y < 12 or x > 20:
        teal += piece
    elif y < 23 or x > 17:
        yellow += piece
    else:
        white += piece


def inlay(section):
    return section.mirror((0, 1)).extrude(0.6)


# Inset the turquoise line 0.85 mm from the outer contour, clear of the screw bores.
outline = C([max(blank.to_polygons(), key=len)])
rim = outline.offset(-0.85) - outline.offset(-2.35)
assert abs((rim ^ blank).area() - rim.area()) < 0.001
teal += rim
full = blank.mirror((0, 1)).extrude(4)
parts = [full - inlay(white + teal + yellow), inlay(white), inlay(teal), inlay(yellow)]


def export_parts(number, original, pieces):
    assert abs(sum(a.volume() for _, a in pieces) - original.volume()) < 0.001
    result = []
    for slot, part in pieces:
        assert part.volume() > 1
        for _, other in pieces[: len(result)]:
            assert (part ^ other).volume() < 0.001
        m = part.to_mesh()
        path = out / f"{number:02}-{slot}-{names[slot - 1]}.stl"
        tm.Trimesh(m.vert_properties[:, :3], m.tri_verts).export(path)
        t = tm.load(path)
        print(path.name, t.volume, t.is_volume, len(t.split()), t.area_faces.min())
        assert (
            t.is_volume
            and t.is_watertight
            and t.area_faces.min() > 0
            and abs(t.bounds[0, 2]) < 0.001
        )
        result.append((slot, names[slot - 1], t))
    return result


facade = export_parts(2, full, list(enumerate(parts, 1)))
# The sloped roof is on the bed. Split the last 4.8 mm along the slope
# through the roof only, keeping the ribs and the microphone holder navy.
t = load(3)
hood = M(Mesh(t.vertices.astype("f"), t.faces.astype("uint32")))
top = float(t.vertices[t.vertices[:, 1] > 100, 2][t.vertices[t.vertices[:, 1] > 100, 2] < 4].max())
front = float(t.vertices[t.vertices[:, 2] < 0.001, 1].max())
mask = (
    M.cube((100, 10, top + 1))
    .translate((-50, front - 4.8, -1))
    .transform([[1, 0, 0, 0], [0, 1, 0.1, 0], [0, 0, 1, 0]])
)
visor = export_parts(3, hood, [(1, hood - mask), (4, hood ^ mask)])

template = base.parents[1] / "parabole/impression/BirdyGo-Atlas-Parabole-250-orientable-X1C.3mf"
with ZipFile(template) as z:
    profile = json.loads(z.read("Metadata/project_settings.config"))
    files = {k: z.read(k) for k in ["[Content_Types].xml", "_rels/.rels"]}
assert profile["filament_type"] == ["PETG"]
for k, v in profile.items():
    if (
        isinstance(v, list)
        and len(v) == 1
        and (
            k.startswith(
                (
                    "filament_",
                    "nozzle_temperature",
                    "hot_plate_temp",
                    "cool_plate_temp",
                    "textured_plate_temp",
                    "eng_plate_temp",
                    "fan_",
                    "slow_down_",
                )
            )
        )
    ):
        profile[k] = v * 4
profile.update(
    filament_colour=colors,
    filament_self_index=["1", "2", "3", "4"],
    inherits_group=[""] * 6,
    different_settings_to_system=[""] * 6,
    flush_volumes_matrix=[
        str(v) for v in [0, 700, 460, 620, 300, 0, 320, 300, 350, 600, 0, 540, 350, 480, 400, 0]
    ],
    enable_support="0",
    brim_type="no_brim",
    wall_loops="5",
    top_shell_layers="6",
    bottom_shell_layers="6",
    wall_generator="arachne",
    initial_layer_height="0.2",
    wipe_tower_x=["15", "52"],
    wipe_tower_y=["205", "11"],
)
# Use the installed X1C machine templates for startup and tool changes.
studio = Path(os.environ.get("BAMBUSTUDIO", "C:/Program Files/Bambu Studio/bambu-studio.exe"))
install = studio.parent.parent if studio.parent.name == "bin" else studio.parent
machine = install / "resources/profiles/BBL/machine"
for key in (
    "machine_start_gcode",
    "machine_end_gcode",
    "change_filament_gcode",
    "layer_change_gcode",
    "time_lapse_gcode",
):
    f = machine / f"{profile['printer_settings_id']} template {key}.json"
    profile[key] = json.loads(f.read_text("utf8"))[key]
profile.update(
    initial_layer_line_width="0.42",
    initial_layer_speed=["25", "25"],
    initial_layer_infill_speed=["45", "45"],
    enable_arc_fitting="0",
)
root = ET.Element(
    "model", unit="millimeter", xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
)
ET.SubElement(root, "metadata", name="Application").text = "BambuStudio-02.09.02.65"
ET.SubElement(root, "metadata", name="BambuStudio:3mfVersion").text = "1"
resources = ET.SubElement(root, "resources")
build = ET.SubElement(root, "build")
settings = ET.Element("config")
plates = []


def meta(el, **kw):
    for k, v in kw.items():
        ET.SubElement(el, "metadata", key=k, value=str(v))


for i, name in enumerate(
    ["Facade AMS - logo contre le plateau", "Cuve et casquette - marine et jaune"], 1
):
    plate = ET.Element("plate")
    meta(
        plate,
        plater_id=i,
        plater_name=name,
        locked="false",
        filament_map_mode="Auto For Flush",
        filament_maps="1 1 1 1",
        filament_volume_maps="0 0 0 0",
    )
    plates.append(plate)


def add(plate, name, items, x, y, support=False):
    idx = len(build) + 1
    oid = str(10 * idx)
    cfg = ET.SubElement(settings, "object", id=oid)
    meta(cfg, name=name, extruder=1)
    if support:
        meta(cfg, enable_support=1, support_type="normal(auto)", support_on_build_plate_only=0)
    bounds = np.array([a.bounds for _, _, a in items])
    center = (bounds[:, 0].min(0) + bounds[:, 1].max(0)) / 2
    group = ET.Element("object", id=oid, type="model")
    comp = ET.SubElement(group, "components")
    for j, (slot, label, t) in enumerate(items, 1):
        pid = str(10 * idx + j)
        obj = ET.SubElement(resources, "object", id=pid, type="model")
        mesh = ET.SubElement(obj, "mesh")
        verts = ET.SubElement(mesh, "vertices")
        faces = ET.SubElement(mesh, "triangles")
        for a, b, c in t.vertices - center:
            ET.SubElement(verts, "vertex", x=f"{a:.7f}", y=f"{b:.7f}", z=f"{c:.7f}")
        for a, b, c in t.faces:
            ET.SubElement(faces, "triangle", v1=str(a), v2=str(b), v3=str(c))
        ET.SubElement(comp, "component", objectid=pid)
        part = ET.SubElement(cfg, "part", id=pid, subtype="normal_part")
        meta(part, name=label, extruder=slot, matrix="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1")
    resources.append(group)
    ET.SubElement(
        build,
        "item",
        objectid=oid,
        transform=f"1 0 0 0 1 0 0 0 1 {x + plate * 307.2} {y} {center[2]}",
        printable="1",
    )
    meta(
        ET.SubElement(plates[plate], "model_instance"),
        object_id=oid,
        instance_id=0,
        identify_id=100 + idx,
    )


add(0, "02 Facade Atlas", facade, 128, 128)
for n, name, x, y in [
    (1, "Cuve", 76, 120),
    (3, "Casquette", 191, 68),
    (6, "Rail gauche", 48, 217),
    (6, "Rail droit", 74, 217),
    (7, "Tirette", 104, 216),
    (8, "Plateau cable", 193, 170),
]:
    add(1, name, visor if n == 3 else [(1, name, load(n))], x, y, n == 3)
settings.extend(plates)
ET.SubElement(settings, "assemble")
files["_rels/.rels"] = (
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel" Target="/3D/3dmodel.model"/></Relationships>'
)
files["3D/3dmodel.model"] = ET.tostring(root, encoding="utf-8", xml_declaration=True)
files["Metadata/model_settings.config"] = ET.tostring(
    settings, encoding="utf-8", xml_declaration=True
)
files["Metadata/project_settings.config"] = json.dumps(profile, indent=2)
# Reopen with Studio to normalize the project and create plate thumbnails.
with TemporaryDirectory() as temp:
    folder = Path(temp)
    source = folder / "Atlas.3mf"
    name = "BirdyGo-Atlas-AMS.3mf"
    with ZipFile(source, "w", ZIP_DEFLATED) as z:
        for key, data in files.items():
            z.writestr(key, data)
    subprocess.run(
        [studio, "--outputdir", folder, "--export-3mf", name, source],
        cwd=folder,
        check=True,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    project = folder / name
    with ZipFile(project) as z:
        assert z.testzip() is None
        cfg = ET.fromstring(z.read("Metadata/model_settings.config"))
        assert len(cfg.findall("plate")) == 2
        slots = [
            sorted(node.get("value") for node in obj.findall("./part/metadata[@key='extruder']"))
            for obj in cfg.findall("./object")
            if len(obj.findall("part")) > 1
        ]
        assert sorted(slots) == [["1", "2", "3", "4"], ["1", "4"]], slots
        assert json.loads(z.read("Metadata/project_settings.config"))["filament_colour"] == colors
    (out / name).write_bytes(project.read_bytes())
