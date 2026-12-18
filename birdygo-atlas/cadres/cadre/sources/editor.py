"""Package the local configurator after build.mjs (requires numpy and manifold3d)."""

import base64
import html
import json
import re
import subprocess
import sys
import zipfile
from io import BytesIO
from pathlib import Path

here = Path(__file__).resolve().parent
views = here.parent / "vues"
shared = here.parents[2] / "sources"
source = html.unescape((views / "Montage.html").read_text(encoding="utf8"))
fflate = here / "node_modules/fflate"


def extract(pattern):
    match = re.search(pattern, source)
    if not match:
        raise ValueError(f"Missing assembly data for {pattern}")
    return match[1]


def read(path):
    return path.read_text(encoding="utf8")


logo = read(here.parents[3] / "src/fugleramme/web/static/birdygo-atlas.svg")
logo = logo.replace("@media (prefers-color-scheme: dark)", "@media all")
model = read(here / "editor.html")
badge = here.parent / "impression/Pied-B"
manifold = here / "node_modules/manifold-3d"


def encode(path):
    return base64.b64encode(path.read_bytes()).decode()


projects = here.parents[2] / "impression"
settings = "Metadata/project_settings.config"
with zipfile.ZipFile(projects / "Cadre-Renforce-X1C.3mf") as archive:
    profile = json.loads(archive.read(settings))
profile.update(wipe_tower_x=["15"], wipe_tower_y=["205"])


def spacer_profile():
    speeds = {
        key: ["25", "25"]
        for key in (
            "inner_wall_speed",
            "outer_wall_speed",
            "internal_solid_infill_speed",
            "sparse_infill_speed",
            "top_surface_speed",
        )
    }
    changes = dict(
        speeds,
        layer_height="0.20",
        wall_loops="3",
        sparse_infill_pattern="alignedrectilinear",
        sparse_infill_density="100%",
        brim_type="no_brim",
    )
    # Studio restores system defaults for settings absent from this list.
    flags = profile["different_settings_to_system"].copy()
    flags[0] = ";".join(sorted(set(flags[0].split(";")) | changes.keys()))
    # Keep one filament on the spacer plate, with one purge matrix entry.
    count = len(profile["filament_type"])
    filament = {
        key: values[:1]
        for key, values in profile.items()
        if isinstance(values, list) and len(values) == count
    }
    parents = profile["inherits_group"]
    return {
        **profile,
        **filament,
        **changes,
        "flush_volumes_matrix": profile["flush_volumes_matrix"][:1],
        "inherits_group": [parents[0], parents[1], parents[-1]],
        "different_settings_to_system": [flags[0], flags[1], flags[-1]],
        "print_settings_id": "BirdyGo Atlas PETG X1C",
    }


def badge_project():
    data = BytesIO()
    with (
        zipfile.ZipFile(badge / "Logo-BirdyGo-AMS.3mf") as src,
        zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as dest,
    ):
        config = json.loads(src.read(settings))
        for key in profile["different_settings_to_system"][0].split(";"):
            config[key] = profile[key]
        for key in ("inherits_group", "different_settings_to_system"):
            config[key][0] = profile[key][0]
        config["print_settings_id"] = profile["print_settings_id"]
        for name in src.namelist():
            dest.writestr(name, json.dumps(config) if name == settings else src.read(name))
    return base64.b64encode(data.getvalue()).decode()


subprocess.run([sys.executable, here / "direct.py"], check=True)
controls = json.loads(subprocess.check_output(["node", "controls.mjs"], cwd=here, text=True))
closed = {key: controls.pop(key) for key in ("base", "back")}
covers = here.parent / "impression/Boitier-EE02"
values = {
    "COVER_PLATES": json.dumps(
        [encode(covers / name) for name in ("02-Capot-et-glissiere.3mf", "Capot-Atlas-AMS.3mf")]
    ),
    "PRINT_TIPS": read(here.parents[2] / "projet/impression-cadre.html"),
    "FIT_PANEL": read(here / "fit.html"),
    "FIT_JS": read(here / "fit-pdf.js") + chr(10) + read(here / "fit.js"),
    "PLAIN": encode(badge / "Pied-central-B-sans-logo.stl"),
    "FOOT_PROJECTS": json.dumps(
        [encode(badge / f"Pied-central-B{suffix}.3mf") for suffix in ("", "-sans-logo")]
    ),
    "OVAL": encode(badge / "Pied-central-B.stl"),
    "MANIFOLD_JS": encode(manifold / "manifold.js"),
    "MANIFOLD_WASM": encode(manifold / "manifold.wasm"),
    "MANIFOLD_LICENSE": read(manifold / "LICENSE"),
    "BADGE_PROJECT": badge_project(),
    "PROFILES": json.dumps([profile, spacer_profile()], separators=(",", ":")),
    "COMBOS": json.dumps({"Pied-Logo-X1C.3mf": encode(projects / "Pied-Logo-X1C.3mf")}),
    "BADGE": json.dumps(
        [
            [color, base64.b64encode(part.read_bytes()).decode()]
            for color, part in zip(
                ["#13233a", "#ffffff", "#19a7b3", "#f4c542"],
                sorted(badge.glob("Logo-*.stl")),
                strict=True,
            )
        ]
    ),
    "POSTER": base64.b64encode((views / "Face.png").read_bytes()).decode(),
    "SHEETS": subprocess.check_output(
        [
            sys.executable,
            shared / "sheets.py",
            here.parent / "Guide-cadre-A4.pdf",
            here.parent / "Passe-partout-A4.pdf",
            here.parent / "Gabarit-USB-C-A4.pdf",
        ],
        text=True,
    ).strip(),
    "LOGO": base64.b64encode(logo.encode()).decode(),
    "CONTROLS": json.dumps(controls),
    "CORNERS": subprocess.check_output(["node", "corners.mjs"], cwd=here, text=True),
    "LICENSE": read(shared / "LICENSE-three.txt") + "\n" + read(fflate / "LICENSE"),
    "THREE": read(shared / "three.min.js"),
    "ZIP": read(fflate / "umd/index.js"),
    "META": extract(r"for\(const \[name,col,n,t\] of (\[.*\])\)"),
    "BIN": extract(r"const bin=Uint8Array.from\(atob\('([^']+)"),
    "BIRD": extract(r'const textures=await Promise.all\(\["(data:image/webp;base64,[^"]+)'),
    "PARTS": json.dumps(
        {
            **closed,
            **json.loads(read(here / "direct.json")),
            **{key: json.loads(read(here / f"{key}.json")) for key in ("lid", "catch")},
        }
    ),
}
for name, data in values.items():
    model = model.replace(f"__{name}__", data)
(views / "Editeur-cadre.html").write_text(model, encoding="utf8")
