"""Render preview images of the Blender city (not exported in the GLB).

Usage:
  blender -b scripts/blender/taixing-city.blend --python scripts/blender/render_preview.py
Environment:
  BL_RENDER_ENGINE = CYCLES (default) | BLENDER_EEVEE | BLENDER_WORKBENCH
  BL_RENDER_OUT    = output directory (default docs/assets/blender)
  BL_RENDER_VIEWS  = comma list: city, closeup, top, detail  (default city)
  BL_RENDER_SIZE   = WIDTHxHEIGHT (default 1500x1125)
"""
import bpy
import math
import os
import sys
from mathutils import Vector

ROOT = r"C:\Users\shee_\OneDrive\Desktop\AdobeAI\家乡文创和AI"
ENGINE = os.environ.get("BL_RENDER_ENGINE", "CYCLES")
OUT_DIR = os.environ.get("BL_RENDER_OUT", os.path.join(ROOT, "docs", "assets", "blender"))
VIEWS = [v.strip() for v in os.environ.get("BL_RENDER_VIEWS", "city").split(",") if v.strip()]
SIZE = os.environ.get("BL_RENDER_SIZE", "1500x1125").split("x")
os.makedirs(OUT_DIR, exist_ok=True)


def V(x, y, z):
    return Vector((x, -z, y))


def look_at(obj, target):
    d = target - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def add_area(name, pos3, energy, size, color=(1.0, 0.96, 0.9)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = V(*pos3)
    look_at(obj, V(0, 0.4, 0.4))
    return obj


def setup_scene():
    scene = bpy.context.scene
    # remove existing cameras/lights/preview helpers
    for o in list(bpy.data.objects):
        if o.type in {"CAMERA", "LIGHT"} or o.name.startswith("Preview"):
            bpy.data.objects.remove(o, do_unlink=True)
    # ground
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.56))
    ground = bpy.context.object
    ground.name = "PreviewGround"
    mat = bpy.data.materials.get("PreviewGroundMat") or bpy.data.materials.new("PreviewGroundMat")
    mat.use_nodes = True
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.80, 0.77, 0.71, 1.0)
    b.inputs["Roughness"].default_value = 0.95
    ground.data.materials.append(mat)
    # world
    world = bpy.data.worlds.new("PreviewWorld")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.93, 0.91, 0.87, 1.0)
    bg.inputs["Strength"].default_value = 0.36
    scene.world = world
    # camera
    cam_data = bpy.data.cameras.new("PreviewCamera")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("PreviewCamera", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    # lights (positions in Three-like coords)
    add_area("PreviewKey", (4.5, 11.5, 7.5), 880, 6.0, (1.0, 0.95, 0.88))
    add_area("PreviewFill", (-7.5, 6.0, 4.5), 210, 7.0, (0.88, 0.93, 1.0))
    add_area("PreviewRim", (1.5, 8.0, -8.0), 380, 5.0, (1.0, 0.93, 0.85))
    # render engine
    if ENGINE == "CYCLES":
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = int(os.environ.get("BL_CYCLES_SAMPLES", "40"))
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 4
        scene.cycles.diffuse_bounces = 2
        scene.cycles.glossy_bounces = 2
        scene.cycles.transmission_bounces = 2
    elif ENGINE == "BLENDER_EEVEE":
        scene.render.engine = "BLENDER_EEVEE"
        try:
            scene.eevee.taa_render_samples = 48
        except Exception:
            pass
    else:
        scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = int(SIZE[0])
    scene.render.resolution_y = int(SIZE[1])
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.35
    try:
        scene.view_settings.look = "AgX - Medium High Contrast" if ENGINE == "CYCLES" else scene.view_settings.look
    except Exception:
        pass
    return cam


def set_camera(cam, target_three, offset_three, ortho_scale):
    target = V(*target_three)
    cam.location = target + V(*offset_three)
    look_at(cam, target)
    cam.data.ortho_scale = ortho_scale


def render(name):
    scene = bpy.context.scene
    scene.render.filepath = os.path.join(OUT_DIR, name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)


def main():
    cam = setup_scene()
    for view in VIEWS:
        if view == "city":
            set_camera(cam, (0.0, 0.55, 0.35), (18, 18, 18), 12.7)
            render("city-isometric.png")
        elif view == "closeup":
            set_camera(cam, (0.2, 0.6, -0.06), (18, 18, 18), 8.2)
            render("city-closeup.png")
        elif view == "top":
            set_camera(cam, (0.0, 0.3, 0.4), (0.01, 24, 0.01), 12.2)
            render("city-top.png")
        elif view == "detail":
            # closer on the front-left / riverfront
            set_camera(cam, (-0.4, 0.6, 0.4), (15, 15, 15), 6.6)
            render("city-detail.png")
        elif view == "yinxing":
            set_camera(cam, (0.0, 1.2, -2.36), (13, 13, 13), 4.2)
            render("district-yinxing.png")
    print("PREVIEW_DONE")


main()
