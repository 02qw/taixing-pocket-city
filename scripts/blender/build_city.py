"""
Build the Blender edition of 泰兴 · 掌心小城 and export a WebGL/WebGPU-ready GLB.

Run through the local Blender MCP server:
  python scripts/blender/mcp_call.py --code-file scripts/blender/build_city.py
"""
import sys, os, time, json, traceback, math
ROOT = r"C:\Users\shee_\OneDrive\Desktop\AdobeAI\家乡文创和AI"
BL = os.path.join(ROOT, "scripts", "blender")
if BL not in sys.path:
    sys.path.insert(0, BL)

# When executed repeatedly inside the same live Blender session (via MCP),
# reload our local modules so edits on disk are picked up.
for _m in list(sys.modules):
    if _m in ("tx_helpers", "tx_common", "tx_districts"):
        del sys.modules[_m]

import bpy
import tx_helpers
import tx_common
import tx_districts
from tx_helpers import clear_scene, make_materials, new_group
from tx_common import build_base, build_tile_base, S
from tx_districts import (
    build_yinxing, build_huangqiao, build_qinyun, build_jiangan, build_wenmai,
    build_yanhuo, build_gensi, build_center, build_park,
)

T0 = time.time()
def log(msg):
    print(f"[build {time.time()-T0:6.1f}s] {msg}")


def join_group(group, final_name, exclude_prefix=("Water_",), exclude_names=()):
    meshes = [o for o in group.children
              if o.type == "MESH" and not o.name.startswith(exclude_prefix) and o.name not in exclude_names]
    if not meshes:
        return None
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in meshes:
        o.select_set(True)
    active = meshes[0]
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    active.name = final_name
    active.data.name = final_name
    for o in bpy.context.selected_objects:
        o.select_set(False)
    active.select_set(True)
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return active


def export_glb(root, path):
    for o in bpy.context.selected_objects:
        o.select_set(False)

    def sel(o):
        o.select_set(True)
        for c in o.children:
            sel(c)
    sel(root)
    bpy.context.view_layer.objects.active = root
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        use_selection=True,
        export_apply=True,
        export_yup=True,
        export_texcoords=False,
        export_normals=True,
        export_tangents=False,
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
        export_extras=True,
        export_animations=False,
        export_skins=False,
        export_morph=False,
        export_optimize_animation_size=False,
    )


def main():
    clear_scene()
    make_materials()
    log("materials ready")
    root = new_group("CityRoot")
    base = build_base(root)
    log("base built")

    districts = [
        ("yinxing", "tile_yinxing", 0, -1, build_yinxing, "CeramicTile"),
        ("huangqiao", "tile_huangqiao", -1, 0, build_huangqiao, "CeramicTileAlt"),
        ("qinyun", "tile_qinyun", 1, 0, build_qinyun, "CeramicTile"),
        ("jiangan", "tile_jiangan", 0, 1, build_jiangan, "CeramicTileWarm"),
        ("wenmai", "tile_wenmai", 1, -1, build_wenmai, "CeramicTileAlt"),
        ("yanhuo", "tile_yanhuo", -1, 1, build_yanhuo, "CeramicTile"),
        ("gensi", "tile_gensi", -1, -1, build_gensi, "CeramicTileWarm"),
    ]
    tile_groups = {}
    for did, name, gx, gz, builder, topmat in districts:
        g = new_group(name, root, loc=(gx * S, 0, gz * S))
        build_tile_base(g, topmat)
        st = time.time()
        try:
            builder(g)
        except Exception as e:
            log(f"ERROR building {did}: {e}")
            traceback.print_exc()
        log(f"tile {did} built in {time.time()-st:.1f}s ({len(g.children)} children)")
        tile_groups[did] = g

    # center plaza
    center = new_group("tile_center", root, loc=(0, 0, 0))
    build_tile_base(center, "CeramicTileWarm")
    try:
        build_center(center)
    except Exception as e:
        log(f"ERROR building center: {e}")
        traceback.print_exc()
    tile_groups["center"] = center
    log(f"center built ({len(center.children)} children)")

    # park
    park = new_group("tile_park", root, loc=(S, 0, S))
    build_tile_base(park, "CeramicTileAlt")
    try:
        build_park(park)
    except Exception as e:
        log(f"ERROR building park: {e}")
        traceback.print_exc()
    tile_groups["park"] = park
    log(f"park built ({len(park.children)} children)")

    # Boats (named groups; animated by JS)
    try:
        tx_common.build_boat(root, "Boat_RiverA", (2.55, 0.035, 4.86), heading=0.15)
        tx_common.build_boat(root, "Boat_RiverB", (-2.45, 0.035, 4.62), heading=math.pi - 0.1)
    except Exception as e:
        log(f"ERROR building boats: {e}")
        traceback.print_exc()

    # Joining static meshes per tile (keep Water_* and nested groups)
    try:
        join_group(base, "BaseModel")
        log("base joined")
    except Exception as e:
        log(f"join base error: {e}")
        traceback.print_exc()
    for key, g in tile_groups.items():
        try:
            if key == "center":
                # keep CenterGinkgo nested group separate
                join_group(g, "CenterModel", exclude_names=("CenterGinkgo",))
            else:
                join_group(g, f"{key.capitalize()}Model")
            log(f"{key} joined; children={[c.name for c in g.children]}")
        except Exception as e:
            log(f"join {key} error: {e}")
            traceback.print_exc()

    # center ginkgo nested group (if present) – join its children
    for key, g in tile_groups.items():
        for child in list(g.children):
            if child.type == "EMPTY" and child.name.startswith("CenterGinkgo"):
                join_group(child, "CenterGinkgoMesh")

    # cleanup: remove any stray empties that are not groups we need (keep CenterGinkgo)
    # export
    glb = os.path.join(ROOT, "src", "assets", "taixing-city.glb")
    os.makedirs(os.path.dirname(glb), exist_ok=True)
    export_glb(root, glb)
    log(f"exported GLB: {glb} ({os.path.getsize(glb)/1024:.0f} KB)")

    blend = os.path.join(BL, "taixing-city.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    log(f"saved blend: {blend}")

    # quick stats
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    tris = 0
    for o in meshes:
        tris += sum(len(p.vertices) - 2 for p in o.data.polygons)
    log(f"objects={len(bpy.data.objects)} meshes={len(meshes)} tris≈{tris}")
    log("DONE")


main()
