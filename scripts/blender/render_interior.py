"""Render preview stills of the Qinyun interior Blender scene (not exported)."""
import bpy
import math
import os
from mathutils import Vector

ROOT = r"C:\Users\shee_\OneDrive\Desktop\AdobeAI\家乡文创和AI"
OUT_DIR = os.environ.get("BL_RENDER_OUT", os.path.join(ROOT, "docs", "assets", "interior"))
ENGINE = os.environ.get("BL_RENDER_ENGINE", "BLENDER_EEVEE")
VIEW = os.environ.get("BL_INTERIOR_VIEW", "hero")
SIZE = os.environ.get("BL_RENDER_SIZE", "1600x1000").split("x")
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
    look_at(obj, V(-0.2, 1.2, -0.4))
    return obj


def setup():
    scene = bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type in {"CAMERA", "LIGHT"} or o.name.startswith("Preview"):
            bpy.data.objects.remove(o, do_unlink=True)
    # soft ground beyond the plinth
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.36))
    ground = bpy.context.object
    ground.name = "PreviewGround"
    mat = bpy.data.materials.get("PreviewGroundMat") or bpy.data.materials.new("PreviewGroundMat")
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (0.82, 0.79, 0.73, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.95
    ground.data.materials.append(mat)
    world = bpy.data.worlds.new("InteriorPreviewWorld")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.72, 0.82, 0.84, 1.0)
    bg.inputs["Strength"].default_value = 0.55
    scene.world = world
    cam_data = bpy.data.cameras.new("InteriorPreviewCam")
    cam_data.type = "PERSP"
    cam_data.lens = 48
    cam = bpy.data.objects.new("InteriorPreviewCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    add_area("PreviewKey", (-7.5, 11.0, 6.0), 1500, 7.0, (1.0, 0.93, 0.82))
    add_area("PreviewFill", (8.5, 5.2, 7.5), 420, 8.0, (0.82, 0.9, 1.0))
    add_area("PreviewRim", (2.5, 7.5, -9.0), 520, 6.0, (1.0, 0.9, 0.78))
    # warm interior fill lights (mimic the lantern/window self-emission)
    warm1 = bpy.data.lights.new("PreviewWarm1", "POINT")
    warm1.energy = 180
    warm1.color = (1.0, 0.62, 0.3)
    warm1.shadow_soft_size = 0.7
    o = bpy.data.objects.new("PreviewWarm1", warm1)
    scene.collection.objects.link(o)
    o.location = V(0.2, 1.35, -2.1)
    warm2 = bpy.data.lights.new("PreviewWarm2", "POINT")
    warm2.energy = 70
    warm2.color = (1.0, 0.66, 0.35)
    warm2.shadow_soft_size = 0.5
    o2 = bpy.data.objects.new("PreviewWarm2", warm2)
    scene.collection.objects.link(o2)
    o2.location = V(3.5, 1.4, -1.4)
    scene.render.engine = ENGINE
    if ENGINE == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = int(os.environ.get("BL_CYCLES_SAMPLES", "48"))
        scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 4
    scene.render.resolution_x = int(SIZE[0])
    scene.render.resolution_y = int(SIZE[1])
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = -0.35
    return cam


def set_camera(cam, target, az, polar, dist, lens=48):
    t = V(*target)
    d = Vector((math.sin(polar) * math.sin(az), math.cos(polar), math.sin(polar) * math.cos(az)))
    cam.location = t + Vector((d.x, -d.z, d.y)) * dist
    cam.data.lens = lens
    look_at(cam, t)


def main():
    cam = setup()
    views = {
        "hero": ((0.0, 1.65, -0.45), 0.78, 1.12, 21.0, 34),
        "lake": ((-1.8, 1.1, 0.4), 0.9, 1.15, 10.5, 50),
        "atelier": ((0.4, 1.9, -1.4), 0.62, 1.13, 10.0, 50),
        "gate": ((-3.4, 1.4, -2.2), 0.34, 1.22, 10.5, 38),
    }
    target, az, polar, dist, lens = views.get(VIEW, views["hero"])
    set_camera(cam, target, az, polar, dist, lens)
    scene = bpy.context.scene
    name = os.environ.get("BL_RENDER_NAME", f"qinyun-blender-{VIEW}.png")
    scene.render.filepath = os.path.join(OUT_DIR, name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)


if __name__ == "__main__":
    main()
