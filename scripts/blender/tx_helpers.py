"""
泰兴 · 掌心小城 —— Blender 建模辅助库
所有建模坐标使用与 Three.js 一致的“三轴风格”：
    x = 向右，y = 向上，z = 朝向镜头（正面）
导出 glTF 时 Blender -> Three.js 的映射为 (x, z, -y)，
本库内部的 V(x,y,z) 已处理为 Blender 的 (x, -z, y)。
"""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix, Euler
from mathutils.geometry import tessellate_polygon

TAU = math.pi * 2

# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------
PALETTE = {
    "CeramicBase":     dict(color="#E8E1D5", rough=0.58, metal=0.0),
    "CeramicTile":     dict(color="#F2EEE5", rough=0.58, metal=0.0),
    "CeramicTileAlt":  dict(color="#ECE6DA", rough=0.6, metal=0.0),
    "CeramicTileWarm": dict(color="#F4F0E8", rough=0.56, metal=0.0),
    "CeramicInset":    dict(color="#FBF9F4", rough=0.5, metal=0.0),
    "CeramicWhite":    dict(color="#FCFBF7", rough=0.42, metal=0.0),
    "CeramicTrim":     dict(color="#D7CFC1", rough=0.6, metal=0.0),
    "Plaster":         dict(color="#F2ECE2", rough=0.88, metal=0.0),
    "PlasterWarm":     dict(color="#E8DDCC", rough=0.88, metal=0.0),
    "RoadStone":       dict(color="#CEC8BC", rough=0.92, metal=0.0),
    "RoadMarking":     dict(color="#F8F3E9", rough=0.8, metal=0.0),
    "StoneLight":      dict(color="#DCD5C8", rough=0.85, metal=0.0),
    "StoneGray":       dict(color="#B9B4AA", rough=0.88, metal=0.0),
    "StoneDark":       dict(color="#8D887F", rough=0.86, metal=0.0),
    "SlateRoof":       dict(color="#525A63", rough=0.62, metal=0.0),
    "SlateDark":       dict(color="#3E454E", rough=0.58, metal=0.0),
    "SlateLight":      dict(color="#6A737E", rough=0.64, metal=0.0),
    "WoodWarm":        dict(color="#B6895C", rough=0.8, metal=0.0),
    "WoodDark":        dict(color="#654637", rough=0.78, metal=0.0),
    "WoodLight":       dict(color="#D3B388", rough=0.8, metal=0.0),
    "Bamboo":          dict(color="#D9BD89", rough=0.82, metal=0.0),
    "Brass":           dict(color="#C69B4B", rough=0.33, metal=0.68),
    "Gold":            dict(color="#E0AE4F", rough=0.3, metal=0.58),
    "BrassLine":       dict(color="#C7AA73", rough=0.4, metal=0.5),
    "RedLacquer":      dict(color="#A73E2E", rough=0.5, metal=0.0),
    "RedFabric":       dict(color="#B8432F", rough=0.92, metal=0.0, double=True),
    "RedCurtain":      dict(color="#C44A35", rough=0.95, metal=0.0, double=True),
    "CreamFabric":     dict(color="#F2E9D8", rough=0.92, metal=0.0, double=True),
    "LeafGoldA":       dict(color="#E2A235", rough=0.76, metal=0.0, double=True),
    "LeafGoldB":       dict(color="#F0C251", rough=0.76, metal=0.0, double=True),
    "LeafGoldDeep":    dict(color="#C27D1C", rough=0.78, metal=0.0, double=True),
    "LeafSage":        dict(color="#91A889", rough=0.9, metal=0.0),
    "LeafGreen":       dict(color="#66866F", rough=0.9, metal=0.0),
    "LeafDeep":        dict(color="#476653", rough=0.9, metal=0.0),
    "LeafPine":        dict(color="#2E5144", rough=0.9, metal=0.0),
    "LeafPineLight":   dict(color="#416957", rough=0.9, metal=0.0),
    "Trunk":           dict(color="#8B7461", rough=0.9, metal=0.0),
    "TrunkDark":       dict(color="#665243", rough=0.9, metal=0.0),
    "WindowWarm":      dict(color="#E8C993", rough=0.35, metal=0.0, emission="#FFBF69", emission_strength=1.0),
    "WindowDark":      dict(color="#344149", rough=0.3, metal=0.0),
    "LanternWarm":     dict(color="#FFD8A2", rough=0.4, metal=0.0, emission="#FFA347", emission_strength=1.6),
    "LampGlow":        dict(color="#FFF5DE", rough=0.3, metal=0.0, emission="#FFDB99", emission_strength=1.8),
    "WaterPlaceholder":dict(color="#79B4B2", rough=0.18, metal=0.0),
    "Terracotta":      dict(color="#B65F46", rough=0.8, metal=0.0),
    "BlueCeramic":     dict(color="#5D8A99", rough=0.45, metal=0.0),
    "FlowerWhite":     dict(color="#F2E9DA", rough=0.8, metal=0.0),
    "FlowerGold":      dict(color="#E8B64A", rough=0.75, metal=0.0),
    "MetalGray":       dict(color="#7B7F84", rough=0.42, metal=0.62),
    "CableWhite":      dict(color="#F6F2EA", rough=0.5, metal=0.1),
    "ParkLawn":        dict(color="#A8BD9B", rough=0.95, metal=0.0),
    "Sandstone":       dict(color="#D9CAAD", rough=0.88, metal=0.0),
    "RibbonRed":       dict(color="#C03E2A", rough=0.72, metal=0.0, double=True),
    "ViolinAmber":     dict(color="#B86B33", rough=0.42, metal=0.0),
    "ViolinDark":      dict(color="#3B2A22", rough=0.5, metal=0.0),
}

MATS = {}


def _srgb_to_linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_lin(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    return (_srgb_to_linear(r), _srgb_to_linear(g), _srgb_to_linear(b), 1.0)


def make_materials():
    MATS.clear()
    for name, spec in PALETTE.items():
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is None:
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        base = hex_lin(spec["color"])
        bsdf.inputs["Base Color"].default_value = base
        bsdf.inputs["Roughness"].default_value = spec.get("rough", 0.7)
        bsdf.inputs["Metallic"].default_value = spec.get("metal", 0.0)
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = spec.get("spec", 0.5)
        em = spec.get("emission")
        if em:
            bsdf.inputs["Emission Color"].default_value = hex_lin(em)
            bsdf.inputs["Emission Strength"].default_value = spec.get("emission_strength", 1.0)
        else:
            bsdf.inputs["Emission Strength"].default_value = 0.0
        m.use_backface_culling = not spec.get("double", False)
        m.diffuse_color = base
        MATS[name] = m
    return MATS


def M(name):
    """Material lookup; allows using either a registry name or a raw material."""
    if hasattr(name, "use_nodes"):
        return name
    return MATS[name]


# ---------------------------------------------------------------------------
# Scene / coordinate helpers
# ---------------------------------------------------------------------------
def V(x, y, z):
    return Vector((x, -z, y))


def link_obj(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def new_group(name, parent=None, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = "PLAIN_AXES"
    e.empty_display_size = 0.3
    link_obj(e)
    e.location = V(*loc)
    if parent is not None:
        e.parent = parent
        e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in list(bpy.data.collections):
        if coll.users == 0 or coll.name != "Collection":
            try:
                bpy.data.collections.remove(coll)
            except Exception:
                pass
    for block in (bpy.data.meshes, bpy.data.curves, bpy.data.cameras, bpy.data.lights,
                  bpy.data.materials, bpy.data.images):
        for b in list(block):
            if b.users == 0:
                try:
                    block.remove(b)
                except Exception:
                    pass
    MATS.clear()


def set_active(obj):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)


def apply_mod(obj, mod):
    set_active(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def smooth_obj(obj, weighted=False):
    if obj.type != "MESH":
        return
    for p in obj.data.polygons:
        p.use_smooth = True
    if weighted:
        mod = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
        mod.keep_sharp = True
        mod.weight = 50
        apply_mod(obj, mod)


# ---------------------------------------------------------------------------
# Ico template & MeshBuilder
# ---------------------------------------------------------------------------
_ICO_CACHE = {}


def ico_template(subdiv=2):
    if subdiv in _ICO_CACHE:
        return _ICO_CACHE[subdiv]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    verts = [(v.co.x, v.co.z, -v.co.y) for v in bm.verts]
    faces = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    _ICO_CACHE[subdiv] = (verts, faces)
    return verts, faces


class MeshBuilder:
    """Accumulates many small parts of one material into a single mesh."""

    def __init__(self, name, mat, group=None, smooth=True, recalc=True):
        self.name = name
        self.mat = M(mat)
        self.group = group
        self.smooth = smooth
        self.recalc = recalc
        self.verts = []
        self.faces = []

    def add(self, verts, faces):
        base = len(self.verts)
        self.verts.extend(V(v[0], v[1], v[2]) for v in verts)
        self.faces.extend(tuple(base + i for i in f) for f in faces)

    # -- primitives ---------------------------------------------------------
    def add_ico(self, center, scale, rng=None, jitter=0.0, rot=None, subdiv=2):
        base_verts, base_faces = ico_template(subdiv)
        cx, cy, cz = center
        sx, sy, sz = scale
        R = rot if rot is not None else Matrix.Identity(3)
        vs = []
        for (x, y, z) in base_verts:
            k = 1.0 + (rng.uniform(-jitter, jitter) if (rng is not None and jitter) else 0.0)
            p = R @ Vector((x * sx * k, y * sy * k, z * sz * k))
            vs.append((p.x + cx, p.y + cy, p.z + cz))
        self.add(vs, base_faces)

    def add_tube(self, points, radii, sides=8, closed=False, cap=True):
        pts = [Vector(p) for p in points]
        if len(pts) < 2:
            return
        n = len(pts)
        if isinstance(radii, (int, float)):
            rad = [radii] * n
        elif len(radii) == 2:
            rad = [radii[0] + (radii[1] - radii[0]) * i / (n - 1) for i in range(n)]
        elif len(radii) != n:
            rl = list(radii)
            rad = [rl[round(i * (len(rl) - 1) / max(1, n - 1))] for i in range(n)]
        else:
            rad = list(radii)
        # tangent frames (parallel transport)
        rings = []
        prev_n = None
        for i in range(n):
            if closed:
                t = pts[(i + 1) % n] - pts[(i - 1) % n]
            elif i == 0:
                t = pts[1] - pts[0]
            elif i == n - 1:
                t = pts[-1] - pts[-2]
            else:
                t = pts[i + 1] - pts[i - 1]
            if t.length < 1e-8:
                t = Vector((0, 1, 0))
            t.normalize()
            if prev_n is None:
                ref = Vector((0, 1, 0)) if abs(t.y) < 0.88 else Vector((1, 0, 0))
                nrm = t.cross(ref)
            else:
                nrm = prev_n - t * prev_n.dot(t)
                if nrm.length < 1e-5:
                    ref = Vector((0, 1, 0)) if abs(t.y) < 0.88 else Vector((1, 0, 0))
                    nrm = t.cross(ref)
            nrm.normalize()
            b = t.cross(nrm).normalized()
            prev_n = nrm
            ring = []
            for j in range(sides):
                a = TAU * j / sides
                ring.append(pts[i] + nrm * (math.cos(a) * rad[i]) + b * (math.sin(a) * rad[i]))
            rings.append(ring)
        verts = []
        faces = []
        for ring in rings:
            verts.extend(ring)
        count = n if closed else n - 1
        for i in range(count):
            r0 = i * sides
            r1 = ((i + 1) % n) * sides
            for j in range(sides):
                a = r0 + j
                b = r0 + (j + 1) % sides
                c = r1 + (j + 1) % sides
                d = r1 + j
                faces.append((a, b, c, d))
        if cap and not closed:
            c0 = len(verts)
            verts.append(pts[0])
            c1 = len(verts)
            verts.append(pts[-1])
            for j in range(sides):
                faces.append((c0, (j + 1) % sides, j))
                base = (n - 1) * sides
                faces.append((c1, base + j, base + (j + 1) % sides))
        self.add(verts, faces)

    def add_ribbon(self, points, width, thickness=0.02, width_dir=None, side_smooth=True, taper=None):
        """Sweep a ribbon along points. width_dir: None -> horizontal flat ribbon;
        'vertical' -> vertical ribbon; or callable(tangent, i) -> Vector."""
        pts = [Vector(p) for p in points]
        n = len(pts)
        if n < 2:
            return
        left, right, up, down = [], [], [], []
        for i in range(n):
            if i == 0:
                t = pts[1] - pts[0]
            elif i == n - 1:
                t = pts[-1] - pts[-2]
            else:
                t = pts[i + 1] - pts[i - 1]
            if t.length < 1e-8:
                t = Vector((1, 0, 0))
            t.normalize()
            if width_dir is None:
                w = t.cross(Vector((0, 0, 1)))
                if w.length < 1e-4:
                    w = Vector((1, 0, 0))
            elif isinstance(width_dir, str) and width_dir == "vertical":
                w = Vector((0, 1, 0)) - t * t.y
            elif callable(width_dir):
                w = Vector(width_dir(t, i))
            else:
                w = Vector(width_dir)
            w.normalize()
            nrm = t.cross(w)
            if nrm.length < 1e-4:
                nrm = Vector((0, 1, 0))
            nrm.normalize()
            ww = width * (taper(i / (n - 1)) if taper else 1.0) / 2
            hh = thickness / 2
            left.append(pts[i] - w * ww)
            right.append(pts[i] + w * ww)
            up.append(pts[i] + nrm * hh)
            down.append(pts[i] - nrm * hh)
        verts = []
        faces = []
        # 4 corners per station: (-w,-h), (+w,-h), (+w,+h), (-w,+h)
        for i in range(n):
            verts.extend([left[i] - nrm * 0, right[i], up[i], down[i]])
        # We need coherent corners: rebuild using w & nrm would be cleaner; store from geometry:
        # vertices order: (L,-h) (R,-h) (R,+h) (L,+h)
        # recompute below
        verts = []
        for i in range(n):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
            if t.length < 1e-8:
                t = Vector((1, 0, 0))
            t.normalize()
            if width_dir is None:
                w = t.cross(Vector((0, 0, 1)))
                if w.length < 1e-4:
                    w = Vector((1, 0, 0))
            elif isinstance(width_dir, str) and width_dir == "vertical":
                w = Vector((0, 1, 0)) - t * t.y
            elif callable(width_dir):
                w = Vector(width_dir(t, i))
            else:
                w = Vector(width_dir)
            w.normalize()
            nr = t.cross(w)
            if nr.length < 1e-4:
                nr = Vector((0, 1, 0))
            nr.normalize()
            ww = width * (taper(i / (n - 1)) if taper else 1.0) / 2
            verts.extend([
                pts[i] - w * ww - nr * hh,
                pts[i] + w * ww - nr * hh,
                pts[i] + w * ww + nr * hh,
                pts[i] - w * ww + nr * hh,
            ])
        for i in range(n - 1):
            a = i * 4
            b = (i + 1) * 4
            faces.extend([(a, a + 1, b + 1, b), (a + 1, a + 2, b + 2, b + 1),
                          (a + 2, a + 3, b + 3, b + 2), (a + 3, a, b, b + 3)])
        faces.extend([(0, 3, 2, 1), ((n - 1) * 4, (n - 1) * 4 + 1, (n - 1) * 4 + 2, (n - 1) * 4 + 3)])
        self.add(verts, faces)

    def add_extruded_polygon(self, pts2d, thickness, center=(0, 0, 0), plane="xy", yaw=0.0, scale=1.0):
        """Extrude a simple 2D polygon. plane='xy' = standing (extrude in z); 'xz' = flat (extrude in y)."""
        pts = [Vector((p[0] * scale, p[1] * scale, 0)) for p in pts2d]
        tris = tessellate_polygon([pts])
        # ensure all faces exist; tessellate returns indices in pts
        if plane == "xy":
            def conv(x, y, z=0.0):
                return (x, y, z)
            tthick = thickness
            d = tthick / 2
            vs = [(p.x, p.y, d) for p in pts] + [(p.x, p.y, -d) for p in pts]
        else:  # xz flat
            def conv(x, y, z=0.0):
                return (x, z, y)
            d = thickness / 2
            vs = [(p.x, d, p.y) for p in pts] + [(p.x, -d, p.y) for p in pts]
        n = len(pts)
        faces = []
        for tri in tris:
            faces.append((tri[0], tri[1], tri[2]))
            faces.append((tri[0] + n, tri[2] + n, tri[1] + n))
        for i in range(n):
            j = (i + 1) % n
            faces.append((i, i + n, j + n, j))
        # apply yaw + center
        R = Matrix.Rotation(yaw, 3, "Y") if yaw else None
        cx, cy, cz = center
        out = []
        for (x, y, z) in vs:
            p = Vector((x, y, z))
            if R:
                p = R @ p
            out.append((p.x + cx, p.y + cy, p.z + cz))
        self.add(out, faces)

    def add_box_solid(self, center, dims, yaw=0.0, bevel=0.0):
        """Small bevelled box appended as raw geometry (no modifier)."""
        w, h, d = dims
        # build via bmesh for nicer bevel
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(w, h, d) * 0.45),
                            segments=2, affect="EDGES", clamp_overlap=True)
        R = Matrix.Rotation(yaw, 3, "Z")
        loc = V(*center)
        for v in bm.verts:
            v.co = R @ v.co + loc
        bm.verts.index_update()
        vs = [(v.co.x, v.co.y, v.co.z) for v in bm.verts]
        fs = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        self.verts.extend(Vector(v) for v in vs)
        base = len(self.verts) - len(vs)
        self.faces.extend(tuple(base + i for i in f) for f in fs)

    def build(self, parent_group=None, name=None):
        if not self.verts:
            return None
        mesh = bpy.data.meshes.new(name or self.name)
        mesh.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        mesh.validate()
        mesh.update()
        obj = bpy.data.objects.new(name or self.name, mesh)
        link_obj(obj)
        obj.data.materials.append(self.mat)
        if self.smooth:
            for p in obj.data.polygons:
                p.use_smooth = True
        if self.recalc:
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(obj.data)
            bm.free()
            obj.data.update()
        grp = parent_group or self.group
        if grp is not None:
            obj.parent = grp
        return obj


# ---------------------------------------------------------------------------
# Object-level primitives (modifiers applied immediately)
# ---------------------------------------------------------------------------
def add_box(name, dims, center, mat, group=None, bevel=0.035, seg=2, yaw=0.0, smooth=True, weighted=True):
    w, h, d = dims
    b = min(bevel, min(w, h, d) * 0.42)
    # Fast path for small detail boxes: no operator/modifier stack, just bmesh bevel.
    if (not smooth) or (not weighted):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
        if b > 0.001:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=seg, affect="EDGES", clamp_overlap=True, profile=0.5)
        Rm = Matrix.Rotation(yaw, 3, "Z") if yaw else None
        loc = V(*center)
        for v in bm.verts:
            v.co = (Rm @ v.co if Rm else v.co) + loc
        mesh = bpy.data.meshes.new(name + "_mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(name, mesh)
        link_obj(obj)
        if mat is not None:
            obj.data.materials.append(M(mat))
        if smooth:
            for p in obj.data.polygons:
                p.use_smooth = True
        if group is not None:
            obj.parent = group
        return obj
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(w, d, h), verts=bm.verts)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    if mat is not None:
        obj.data.materials.append(M(mat))
    if b > 0.001:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = b
        mod.segments = seg
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
        apply_mod(obj, mod)
    if smooth:
        smooth_obj(obj, weighted=(weighted and b > 0.001))
    else:
        for p in obj.data.polygons:
            p.use_smooth = False
    obj.rotation_euler = (0, 0, yaw)
    obj.location = V(*center)
    if group is not None:
        obj.parent = group
    return obj


def add_cyl(name, radius, height, center, mat, group=None, r_top=None, vertices=28,
            bevel=0.02, yaw=0.0, rot_blender=None, smooth=True, weighted=True):
    rb = radius
    rt = radius if r_top is None else r_top
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=vertices,
                          radius1=rb, radius2=rt, depth=height)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    link_obj(obj)
    if mat is not None:
        obj.data.materials.append(M(mat))
    if bevel > 0.001 and bevel < min(radius, height) * 0.45:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
        apply_mod(obj, mod)
    if smooth:
        smooth_obj(obj, weighted=(weighted and bevel > 0.001))
    if rot_blender is not None:
        obj.rotation_euler = rot_blender
    else:
        obj.rotation_euler = (0, 0, yaw)
    obj.location = V(*center)
    if group is not None:
        obj.parent = group
    return obj


def add_sphere_obj(name, radius, center, mat, group=None, scale=(1, 1, 1), subdiv=2,
                   jitter=0.0, seed=0, yaw=0.0):
    mb = MeshBuilder(name, mat, group, smooth=True)
    rng = random.Random(seed)
    R = Matrix.Rotation(yaw, 3, "Y") if yaw else None
    mb.add_ico(center, (radius * scale[0], radius * scale[1], radius * scale[2]), rng=rng, jitter=jitter, rot=R, subdiv=subdiv)
    return mb.build()


def add_tube_obj(name, points, radii, mat, group=None, sides=8, smooth=True, closed=False):
    mb = MeshBuilder(name, mat, group, smooth=smooth)
    mb.add_tube(points, radii, sides=sides, closed=closed)
    return mb.build()


def catmull(points, per_seg=6, closed=False):
    """Simple Catmull-Rom sampling in Three-like 3D coordinates."""
    pts = [Vector(p) for p in points]
    if len(pts) < 2:
        return pts
    out = []
    n = len(pts)
    segments = n if closed else n - 1
    for i in range(segments):
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[0] * 2 - pts[1]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else pts[-1] * 2 - pts[-2]
        for s in range(per_seg):
            t = s / per_seg
            t2, t3 = t * t, t * t * t
            p = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)
            out.append(p)
    if not closed:
        out.append(pts[-1])
    return out


# ---------------------------------------------------------------------------
# Roofs
# ---------------------------------------------------------------------------
def _roof_surface(x, z, a, b, r, H, p, uplift):
    nx = min(1.0, abs(x) / a)
    nz = min(1.0, abs(z) / b)
    t = max(nz, max(0.0, nx - r) / max(1e-6, 1.0 - r))
    t = min(1.0, t)
    h = H * (1.0 - t ** p)
    h += uplift * (nx * nz) ** 3 * (t ** 2.2)
    return h


def add_hip_roof(name, width, depth, height, center, group, mat="SlateRoof",
                 ridge_ratio=0.55, p=1.65, uplift=0.15, overhang=0.1, thickness=0.05,
                 yaw=0.0, ribs=True, rib_density=0.16, hip_ridges=True, ridge=True,
                 ridge_mat="SlateDark", finial=None, eave_lift=0.0, nx=22, nz=16):
    """Chinese-style curved hip roof with upturned corners, ridges and ribs.
    width/depth are the wall footprint; overhang extends the eaves."""
    a = width / 2 + overhang
    b = depth / 2 + overhang
    r = max(0.02, ridge_ratio * a)
    H = height
    cy = center[1]
    cosy, siny = math.cos(yaw), math.sin(yaw)

    def T(x, h, z):
        return (center[0] + x * cosy + z * siny, cy + h, center[2] - x * siny + z * cosy)

    def surf(x, z):
        return _roof_surface(x, z, a, b, r, H, p, uplift) + eave_lift * (abs(z) / b) ** 8

    mb = MeshBuilder(name, mat, group, smooth=True, recalc=True)
    verts, faces = [], []
    for i in range(nx + 1):
        x = -a + 2 * a * i / nx
        for j in range(nz + 1):
            z = -b + 2 * b * j / nz
            verts.append(T(x, surf(x, z), z))
    row = nz + 1
    for i in range(nx):
        for j in range(nz):
            v00 = i * row + j
            v10 = (i + 1) * row + j
            v11 = (i + 1) * row + j + 1
            v01 = i * row + j + 1
            faces.append((v00, v01, v11, v10))
    # underside, offset vertically by -thickness
    base = len(verts)
    for i in range(nx + 1):
        x = -a + 2 * a * i / nx
        for j in range(nz + 1):
            z = -b + 2 * b * j / nz
            verts.append(T(x, surf(x, z) - thickness, z))
    for i in range(nx):
        for j in range(nz):
            v00 = base + i * row + j
            v10 = base + (i + 1) * row + j
            v11 = base + (i + 1) * row + j + 1
            v01 = base + i * row + j + 1
            faces.append((v00, v10, v11, v01))
    # side walls along perimeter (top -> bottom)
    def idx(i, j):
        return i * row + j

    def wall(p_top_a, p_top_b, p_bot_a, p_bot_b):
        faces.append((p_top_a, p_top_b, p_bot_b, p_bot_a))

    for i in range(nx):
        wall(idx(i, 0), idx(i + 1, 0), base + idx(i, 0), base + idx(i + 1, 0))
        wall(idx(i + 1, nz), idx(i, nz), base + idx(i + 1, nz), base + idx(i, nz))
    for j in range(nz):
        wall(idx(nx, j + 1), idx(nx, j), base + idx(nx, j + 1), base + idx(nx, j))
        wall(idx(0, j), idx(0, j + 1), base + idx(0, j), base + idx(0, j + 1))
    mb.add(verts, faces)
    mb.build()

    mb_dark = MeshBuilder(name + "_details", ridge_mat, group, smooth=True, recalc=True)
    # ribs parallel to the z axis on front/back slopes
    if ribs:
        count = max(3, int(round(width / rib_density)))
        for k in range(count + 1):
            x = -a * 0.94 + (2 * a * 0.94) * k / count
            pts = []
            steps = 12
            for s in range(steps + 1):
                z = -b * 0.985 + (2 * b * 0.985) * s / steps
                xx = x
                pts.append(T(xx, surf(xx, z) + 0.014, z))
            mb_dark.add_tube(pts, 0.012, sides=5)
    # main ridge
    if ridge:
        pts = []
        for s in range(9):
            x = -r + 2 * r * s / 8
            pts.append(T(x, H + 0.035, 0))
        mb_dark.add_tube(pts, 0.038, sides=8)
        # upturned ridge ends
        for sx in (-1, 1):
            tip = []
            for s in range(5):
                f = s / 4
                x = sx * (r + 0.03 + f * 0.12)
                h = H + 0.035 + 0.02 * f + 0.10 * f * f
                tip.append(T(x, h, 0))
            mb_dark.add_tube(tip, [0.035, 0.03, 0.025, 0.018, 0.008], sides=6)
    # hip ridges: from ridge ends to eave corners, with upturned tips
    if hip_ridges:
        for sx in (-1, 1):
            for sz in (-1, 1):
                pts = []
                for s in range(9):
                    f = s / 8
                    x = sx * (r + (a - r) * f)
                    z = sz * (b * f)
                    pts.append(T(x, surf(x, z) + 0.022, z))
                # tip curls outward and up
                ex, ez = sx * a, sz * b
                for s in range(1, 4):
                    f = s / 3
                    pts.append(T(ex + sx * 0.08 * f, surf(ex, ez) + 0.022 + 0.09 * f * f, ez + sz * 0.07 * f))
                mb_dark.add_tube(pts, [0.032] * 8 + [0.026, 0.018, 0.008], sides=7)
    mb_dark.build()

    if finial:
        add_sphere_obj(name + "_finial", 0.065, T(0, H + 0.07, 0), finial, group, scale=(1, 0.85, 1), subdiv=2)
    return {"center": center, "a": a, "b": b, "r": r, "H": H, "yaw": yaw, "T": T, "surf": surf}


def add_pagoda_roof(name, radius, height, center, group, mat="SlateRoof", sides=6,
                    uplift=0.22, yaw=0.0, thickness=0.045, p=1.55, rings=9, seg_per_side=8,
                    finial_mat="Gold", ridge_mat="SlateDark", ribs=True):
    """Hex/octagonal pavilion roof with curved slopes and upturned corner tips."""
    cy = center[1]
    cosy, siny = math.cos(yaw), math.sin(yaw)
    step = TAU / sides

    def T(x, h, z):
        return (center[0] + x * cosy + z * siny, cy + h, center[2] - x * siny + z * cosy)

    def boundary(theta):
        a = ((theta + step / 2) % step) - step / 2
        return radius * math.cos(step / 2) / math.cos(a), abs(a) / (step / 2)

    def P(t, theta):
        rb, corner = boundary(theta)
        rr = rb * t
        h = height * (1 - t ** p) + uplift * (corner ** 2.2) * (t ** 3.2)
        return rr * math.cos(theta) + (0), h, rr * math.sin(theta)

    M = sides * seg_per_side
    mb = MeshBuilder(name, mat, group, smooth=True, recalc=True)
    verts = []
    faces = []
    # apex
    verts.append(T(0, height, 0))
    for r_i in range(1, rings + 1):
        t = r_i / rings
        for j in range(M):
            th = TAU * j / M
            x, h, z = P(t, th)
            verts.append(T(x, h, z))
    # top faces (apex fan + ring quads)
    for j in range(M):
        faces.append((0, 1 + j, 1 + (j + 1) % M))
    for r_i in range(1, rings):
        base0 = 1 + (r_i - 1) * M
        base1 = 1 + r_i * M
        for j in range(M):
            j2 = (j + 1) % M
            faces.append((base0 + j, base1 + j, base1 + j2, base0 + j2))
    # bottom copy (apex + rings shifted down)
    n_top = len(verts)
    verts.append(T(0, height - thickness, 0))
    for r_i in range(1, rings + 1):
        t = r_i / rings
        for j in range(M):
            th = TAU * j / M
            x, h, z = P(t, th)
            verts.append(T(x, h - thickness, z))
    for j in range(M):
        faces.append((n_top, n_top + 1 + (j + 1) % M, n_top + 1 + j))
    for r_i in range(1, rings):
        base0 = n_top + 1 + (r_i - 1) * M
        base1 = n_top + 1 + r_i * M
        for j in range(M):
            j2 = (j + 1) % M
            faces.append((base0 + j, base0 + j2, base1 + j2, base1 + j))
    # rim
    rim_top = 1 + (rings - 1) * M
    rim_bot = n_top + 1 + (rings - 1) * M
    for j in range(M):
        j2 = (j + 1) % M
        faces.append((rim_top + j, rim_top + j2, rim_bot + j2, rim_bot + j))
    mb.add(verts, faces)
    mb.build()

    mb_d = MeshBuilder(name + "_details", ridge_mat, group, smooth=True, recalc=True)
    # hip ridges along corner directions (vertices at theta = k*step)
    for k in range(sides):
        th = k * step
        pts = []
        for s in range(1, 10):
            t = 0.05 + 0.95 * s / 9
            x, h, z = P(t, th)
            pts.append(T(x, h + 0.02, z))
        # curled tip
        rb, _ = boundary(th)
        for s in range(1, 5):
            f = s / 4
            x = (rb + 0.08 * f) * math.cos(th)
            z = (rb + 0.08 * f) * math.sin(th)
            pts.append(T(x, uplift + 0.02 + 0.06 * f + 0.08 * f * f, z))
        mb_d.add_tube(pts, [0.03] * 8 + [0.026, 0.02, 0.013, 0.006], sides=7)
    mb_d.build()

    if ribs:
        mb_r = MeshBuilder(name + "_ribs", mat, group, smooth=True, recalc=True)
        per_side = max(2, seg_per_side // 2)
        for k in range(sides):
            for q in range(1, per_side + 1):
                th = k * step + step * q / (per_side + 1)
                pts = []
                for s in range(1, 9):
                    t = 0.1 + 0.9 * s / 8
                    x, h, z = P(t, th)
                    pts.append(T(x, h + 0.012, z))
                mb_r.add_tube(pts, 0.011, sides=5)
        mb_r.build()

    # finial: stacked ceramic/gold sphere + spike
    fx, fy, fz = T(0, height + 0.035, 0)
    add_sphere_obj(name + "_finial", 0.07, (fx, fy, fz), finial_mat, group, scale=(1, 0.95, 1), subdiv=2)
    add_cyl(name + "_finial_spike", 0.022, 0.15, (fx, fy + 0.12, fz), finial_mat, group, r_top=0.006, vertices=12, bevel=0.004)


# ---------------------------------------------------------------------------
# Nature
# ---------------------------------------------------------------------------
def _leaf_template_2d():
    # fan-shaped ginkgo leaf: base at (0,0), fan upwards; central notch
    return [(0, 0), (-0.1, 0.12), (-0.065, 0.21), (0, 0.135), (0.065, 0.21), (0.1, 0.12)], [
        (0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)
    ]


def add_ginkgo(group, x, z, height=1.7, radius=0.62, seed=1, base_y=0.28, leaf_density=1.0,
               trunk_radius=0.085, colors=("LeafGoldA", "LeafGoldB", "LeafGoldDeep"),
               style="full", accent_leaf=False):
    """A sculpted ginkgo tree: curved trunk, branching limbs, leaf clouds and fan-shaped leaves."""
    rng = random.Random(seed)
    cx, cz = x, z
    # trunk path - gentle S curve
    lean = rng.uniform(-0.08, 0.08)
    h_trunk = height * 0.62
    trunk_ctrl = [
        (cx, base_y, cz),
        (cx + lean * 0.3, base_y + h_trunk * 0.25, cz + rng.uniform(-0.03, 0.03)),
        (cx + lean, base_y + h_trunk * 0.5, cz + rng.uniform(-0.05, 0.05)),
        (cx + lean * 0.5, base_y + h_trunk * 0.78, cz + rng.uniform(-0.04, 0.04)),
        (cx + lean * 0.8, base_y + h_trunk, cz),
    ]
    trunk_pts = catmull(trunk_ctrl, per_seg=5)
    trunk = MeshBuilder(f"{group.name}_ginkgo_trunk_{seed}", "Trunk", group, smooth=True)
    n = len(trunk_pts)
    radii = [trunk_radius * (1.35 - 0.85 * i / (n - 1)) for i in range(n)]
    trunk.add_tube(trunk_pts, radii, sides=9)
    # root flare
    trunk.add_tube([(cx, base_y - 0.01, cz), (cx, base_y + 0.14, cz)], [trunk_radius * 1.55, trunk_radius * 1.12], sides=9)
    trunk.build()

    # branches and cluster centers
    cluster_centers = []
    top = trunk_pts[-1]
    # main crown pads
    cluster_specs = [
        (0.0, height * 0.87, 0.0, radius * 0.6, radius * 0.52),
        (radius * 0.66, height * 0.76, radius * 0.16, radius * 0.48, radius * 0.42),
        (-radius * 0.66, height * 0.77, radius * 0.08, radius * 0.48, radius * 0.42),
        (radius * 0.14, height * 0.75, radius * 0.6, radius * 0.46, radius * 0.42),
        (-radius * 0.12, height * 0.74, -radius * 0.6, radius * 0.47, radius * 0.43),
        (radius * 0.34, height * 0.95, -radius * 0.24, radius * 0.36, radius * 0.34),
        (-radius * 0.36, height * 0.92, radius * 0.24, radius * 0.35, radius * 0.33),
        (radius * 0.06, height * 0.69, radius * 0.18, radius * 0.38, radius * 0.34),
    ]
    if style == "slim":
        cluster_specs = cluster_specs[:5]
    pad_builders = {c: MeshBuilder(f"{group.name}_ginkgo_pad_{c}_{seed}", c, group, smooth=True) for c in colors}
    leaf_builders = {c: MeshBuilder(f"{group.name}_ginkgo_leaf_{c}_{seed}", c, group, smooth=True, recalc=False) for c in colors}

    branch_mb = MeshBuilder(f"{group.name}_ginkgo_branches_{seed}", "Trunk", group, smooth=True)
    for k, (bx, by, bz, rx, ry) in enumerate(cluster_specs):
        cc = Vector((cx + bx, base_y + by, cz + bz))
        cluster_centers.append((cc, rx, ry))
        # branch from trunk to cluster base
        tpos = min(0.95, max(0.45, (by - height * 0.3) / (height * 0.7)))
        start = trunk_pts[min(n - 1, int(tpos * (n - 1)))]
        mid = start.lerp(cc, 0.55) + Vector((rng.uniform(-0.05, 0.05), -0.02, rng.uniform(-0.05, 0.05)))
        end = cc - Vector((0, ry * 0.35, 0))
        branch = catmull([start, mid, end], per_seg=4)
        branch_mb.add_tube(branch, [trunk_radius * 0.52, trunk_radius * 0.2], sides=6)
    branch_mb.build()

    # canopy pads (ellipsoid leaf clouds) + fan leaves scattered around them
    leaf_t, leaf_f = _leaf_template_2d()
    for idx, (cc, rx, ry) in enumerate(cluster_centers):
        for k in range(3):
            off = Vector((rng.uniform(-rx * 0.32, rx * 0.32), rng.uniform(-ry * 0.24, ry * 0.24), rng.uniform(-rx * 0.32, rx * 0.32)))
            scale = (rx * rng.uniform(0.33, 0.47), ry * rng.uniform(0.3, 0.4), rx * rng.uniform(0.33, 0.47))
            cname = colors[0] if (idx + k) % 2 == 0 else colors[2]
            # inner core pads slightly more numerous; deterministic
            pad_builders[cname].add_ico(tuple(cc + off), scale, rng=rng, jitter=0.14, subdiv=2)
        # fan leaves around pad surface
        n_leaves = int((74 + idx * 5) * leaf_density)
        for li in range(n_leaves):
            # random direction biased outward/up
            theta = rng.uniform(0, TAU)
            phi = rng.uniform(-0.85, 0.95)
            dirv = Vector((math.cos(theta) * math.cos(phi), math.sin(phi), math.sin(theta) * math.cos(phi)))
            pos = cc + Vector((dirv.x * rx, dirv.y * ry, dirv.z * rx)) * rng.uniform(0.84, 1.16)
            scl = rng.uniform(0.21, 0.35) * (0.9 + leaf_density * 0.1)
            # orientation: leaf's up axis roughly along radial out/up; random roll
            yaw = rng.uniform(0, TAU)
            pitch = rng.uniform(-1.15, 0.45)
            roll = rng.uniform(-0.9, 0.9)
            Rm = Matrix.Rotation(yaw, 3, "Y") @ Matrix.Rotation(pitch, 3, "X") @ Matrix.Rotation(roll, 3, "Z")
            vs = []
            for (u, v) in leaf_t:
                p = Rm @ Vector((u * scl, v * scl, 0))
                vs.append((pos.x + p.x, pos.y + p.y, pos.z + p.z))
            cname = colors[rng.randrange(len(colors))]
            leaf_builders[cname].add(vs, leaf_f)
    # a couple of small top clusters
    for c in colors:
        if pad_builders[c].verts:
            pad_builders[c].build()
        if leaf_builders[c].verts:
            leaf_builders[c].build()
    if accent_leaf:
        # a few golden fallen leaves at the tree foot are added by district builder
        pass
    return {"height": height, "radius": radius, "top": (cx, base_y + height, cz)}


def add_broadleaf(group, x, z, height=1.1, radius=0.45, seed=2, base_y=0.28,
                  colors=("LeafSage", "LeafGreen", "LeafDeep"), style="rounded", leaf_density=0.5,
                  trunk_radius=0.055):
    rng = random.Random(seed)
    cx, cz = x, z
    lean = rng.uniform(-0.06, 0.06)
    h_trunk = height * 0.5
    ctrl = [(cx, base_y, cz), (cx + lean * 0.5, base_y + h_trunk * 0.4, cz + rng.uniform(-0.03, 0.03)),
            (cx + lean, base_y + h_trunk, cz)]
    trunk_pts = catmull(ctrl, per_seg=4)
    trunk = MeshBuilder(f"{group.name}_tree_trunk_{seed}", "Trunk", group, smooth=True)
    n = len(trunk_pts)
    trunk.add_tube(trunk_pts, [trunk_radius * (1.25 - 0.6 * i / (n - 1)) for i in range(n)], sides=8)
    trunk.add_tube([(cx, base_y - 0.01, cz), (cx, base_y + 0.1, cz)], [trunk_radius * 1.45, trunk_radius * 1.1], sides=8)
    trunk.build()
    branch_mb = MeshBuilder(f"{group.name}_tree_branch_{seed}", "Trunk", group, smooth=True)
    pads = {c: MeshBuilder(f"{group.name}_tree_pads_{c}_{seed}", c, group, smooth=True) for c in colors}
    leaves = {c: MeshBuilder(f"{group.name}_tree_leaves_{c}_{seed}", c, group, smooth=True, recalc=False) for c in colors}
    top = trunk_pts[-1]
    # crown cluster centres
    if style == "willow":
        specs = [(0, height * 0.86, 0, radius * 0.8, radius * 0.5)]
        specs += [(radius * 0.65 * math.cos(a), height * 0.66 + 0.05 * math.sin(a * 2), radius * 0.65 * math.sin(a), radius * 0.46, radius * 0.62)
                  for a in [0, 1.25, 2.5, 3.8, 5.0]]
    else:
        specs = [(0, height * 0.86, 0, radius * 0.62, radius * 0.52),
                 (radius * 0.55, height * 0.68, radius * 0.15, radius * 0.44, radius * 0.38),
                 (-radius * 0.58, height * 0.7, radius * 0.05, radius * 0.45, radius * 0.38),
                 (radius * 0.08, height * 0.68, radius * 0.56, radius * 0.42, radius * 0.36),
                 (-radius * 0.1, height * 0.7, -radius * 0.55, radius * 0.43, radius * 0.36),
                 (radius * 0.22, height * 0.94, -radius * 0.18, radius * 0.3, radius * 0.3)]
    leaf_t, leaf_f = _leaf_template_2d()
    for idx, (bx, by, bz, rx, ry) in enumerate(specs):
        cc = Vector((cx + bx, base_y + by, cz + bz))
        start = top if idx == 0 else trunk_pts[-1]
        mid = start.lerp(cc, 0.55) + Vector((rng.uniform(-0.03, 0.03), -0.03, rng.uniform(-0.03, 0.03)))
        branch_mb.add_tube(catmull([start, mid, cc], per_seg=3), [trunk_radius * 0.5, trunk_radius * 0.16], sides=6)
        for k in range(3 if style != "willow" else 2):
            off = Vector((rng.uniform(-rx * 0.3, rx * 0.3), rng.uniform(-ry * 0.25, ry * 0.25), rng.uniform(-rx * 0.3, rx * 0.3)))
            scale = (rx * rng.uniform(0.34, 0.48), ry * rng.uniform(0.3, 0.42), rx * rng.uniform(0.34, 0.48))
            pads[colors[(idx + k) % len(colors)]].add_ico(tuple(cc + off), scale, rng=rng, jitter=0.18, subdiv=2)
        n_leaves = int((44 if style != "willow" else 60) * leaf_density)
        for li in range(n_leaves):
            if style == "willow":
                # hanging fronds
                ang = rng.uniform(0, TAU)
                rr = rng.uniform(0.35, 1.0) * radius
                px = cx + math.cos(ang) * rr
                pz = cz + math.sin(ang) * rr
                py = base_y + height * 0.68 - rng.uniform(0.0, 0.38) * radius / 0.45 * 0.4
                pos = Vector((px, py, pz))
                scl = rng.uniform(0.13, 0.21)
                Rm = Matrix.Rotation(ang + rng.uniform(-0.8, 0.8), 3, "Y") @ Matrix.Rotation(rng.uniform(-1.0, -0.4), 3, "X")
            else:
                theta = rng.uniform(0, TAU)
                phi = rng.uniform(-0.8, 0.95)
                dirv = Vector((math.cos(theta) * math.cos(phi), math.sin(phi), math.sin(theta) * math.cos(phi)))
                pos = cc + Vector((dirv.x * rx, dirv.y * ry, dirv.z * rx)) * rng.uniform(0.86, 1.18)
                scl = rng.uniform(0.16, 0.27)
                Rm = Matrix.Rotation(rng.uniform(0, TAU), 3, "Y") @ Matrix.Rotation(rng.uniform(-1.1, 0.5), 3, "X") @ Matrix.Rotation(rng.uniform(-0.8, 0.8), 3, "Z")
            vs = [tuple(pos + Rm @ Vector((u * scl, v * scl, 0))) for (u, v) in leaf_t]
            leaves[colors[rng.randrange(len(colors))]].add(vs, leaf_f)
    branch_mb.build()
    for c in colors:
        if pads[c].verts:
            pads[c].build()
        if leaves[c].verts:
            leaves[c].build()


def add_cypress(group, x, z, height=1.05, radius=0.24, seed=3, base_y=0.28, colors=("LeafPine", "LeafPineLight")):
    rng = random.Random(seed)
    cx, cz = x, z
    trunk = MeshBuilder(f"{group.name}_cypress_trunk_{seed}", "TrunkDark", group, smooth=True)
    trunk.add_tube([(cx, base_y - 0.01, cz), (cx, base_y + height * 0.82, cz), (cx, base_y + height, cz)],
                   [0.04, 0.022, 0.006], sides=7)
    trunk.build()
    mb_by_color = {c: MeshBuilder(f"{group.name}_cypress_{c}_{seed}", c, group, smooth=True) for c in colors}
    tiers = 7
    for k in range(tiers):
        f = k / (tiers - 1)  # 0 bottom .. 1 top
        cy = base_y + height * (0.16 + 0.78 * f)
        rr = radius * (1.0 - 0.8 * f) * rng.uniform(0.92, 1.05)
        drop = rr * 0.75
        seg = 14
        top_y = cy + radius * 0.36 * (1 - 0.5 * f)
        r0 = rr * 0.25
        verts = [(cx + rng.uniform(-.01, .01), top_y, cz + rng.uniform(-.01, .01))]
        # middle ring
        for j in range(seg):
            a = TAU * j / seg
            verts.append((cx + math.cos(a) * rr * 0.62, cy + 0.02, cz + math.sin(a) * rr * 0.62))
        # rim ring with irregular tips
        for j in range(seg):
            a = TAU * j / seg + rng.uniform(-0.08, 0.08)
            rr2 = rr * rng.uniform(0.9, 1.08)
            verts.append((cx + math.cos(a) * rr2, cy - drop * rng.uniform(0.7, 1.05), cz + math.sin(a) * rr2))
        # underside center
        verts.append((cx, cy - drop * 0.35, cz))
        faces = []
        for j in range(seg):
            j2 = (j + 1) % seg
            faces.append((0, 1 + j, 1 + j2))
            faces.append((1 + j, 1 + seg + j, 1 + seg + j2, 1 + j2))
            faces.append((1 + seg + j, 1 + 2 * seg, 1 + seg + j2))
        mb_by_color[colors[k % len(colors)]].add(verts, faces)
    for c in colors:
        if mb_by_color[c].verts:
            mb_by_color[c].build()


def add_shrub(group, x, z, radius=0.16, seed=4, base_y=0.28, colors=("LeafSage", "LeafGreen"), height=0.75, flower=None):
    rng = random.Random(seed)
    for i in range(3):
        ox, oz = rng.uniform(-radius * 0.5, radius * 0.5), rng.uniform(-radius * 0.5, radius * 0.5)
        c = colors[i % len(colors)]
        mb = MeshBuilder(f"{group.name}_shrub_{c}_{seed}_{i}", c, group, smooth=True)
        mb.add_ico((x + ox, base_y + radius * height * rng.uniform(0.6, 0.95), z + oz),
                   (radius * rng.uniform(0.65, 0.95), radius * height * rng.uniform(0.65, 0.95), radius * rng.uniform(0.65, 0.95)),
                   rng=rng, jitter=0.16, subdiv=2)
        mb.build()
    if flower:
        mb = MeshBuilder(f"{group.name}_flowers_{seed}", flower, group, smooth=True)
        for i in range(7):
            a = rng.uniform(0, TAU)
            rr = rng.uniform(0.2, 0.9) * radius
            mb.add_ico((x + math.cos(a) * rr, base_y + radius * height * rng.uniform(0.85, 1.15), z + math.sin(a) * rr),
                       (0.035, 0.028, 0.035), rng=rng, jitter=0.1, subdiv=1)
        mb.build()


def add_rock(group, x, z, size=0.12, seed=5, base_y=0.28, mat="StoneLight", squash=0.6):
    rng = random.Random(seed)
    mb = MeshBuilder(f"{group.name}_rock_{seed}", mat, group, smooth=True)
    mb.add_ico((x, base_y + size * squash * 0.55, z),
               (size * rng.uniform(0.8, 1.25), size * squash * rng.uniform(0.7, 1.0), size * rng.uniform(0.8, 1.2)),
               rng=rng, jitter=0.22, rot=Matrix.Rotation(rng.uniform(0, TAU), 3, "Y"), subdiv=2)
    mb.build()


def add_rocks_ring(group, cx, cz, rx, rz, count=8, size=0.08, seed=6, base_y=0.28, mat="StoneLight", skip_angles=()):
    rng = random.Random(seed)
    for i in range(count):
        a = TAU * i / count + rng.uniform(-0.12, 0.12)
        if any(abs(((a - sk + math.pi) % TAU) - math.pi) < 0.28 for sk in skip_angles):
            continue
        rr = rng.uniform(0.92, 1.08)
        add_rock(group, cx + math.cos(a) * rx * rr, cz + math.sin(a) * rz * rr, size * rng.uniform(0.75, 1.2), seed=seed * 31 + i, base_y=base_y, mat=mat)


def add_reeds(group, x, z, height=0.35, count=7, seed=7, base_y=0.28, spread=0.12):
    rng = random.Random(seed)
    mb = MeshBuilder(f"{group.name}_reeds_{seed}", "LeafGoldA", group, smooth=True)
    mb_head = MeshBuilder(f"{group.name}_reedheads_{seed}", "Gold", group, smooth=True)
    for i in range(count):
        a = rng.uniform(0, TAU)
        rr = spread * rng.uniform(0.3, 1.0)
        px, pz = x + math.cos(a) * rr, z + math.sin(a) * rr
        h = height * rng.uniform(0.75, 1.15)
        sway = rng.uniform(-0.07, 0.07)
        pts = catmull([(px, base_y, pz), (px + sway * 0.4, base_y + h * 0.5, pz + sway * 0.2),
                       (px + sway, base_y + h, pz + sway * 0.6)], per_seg=3)
        mb.add_tube(pts, [0.008, 0.004], sides=4)
        mb_head.add_ico((px + sway, base_y + h + 0.025, pz + sway * 0.6), (0.018, 0.055, 0.018), rng=rng, subdiv=1)
    mb.build()
    mb_head.build()


def add_fallen_leaves(group, cx, cz, spread_x=0.6, spread_z=0.5, count=28, seed=8, base_y=0.285,
                      mat="LeafGoldA", yaw_range=(0, TAU), avoid=()):
    rng = random.Random(seed)
    leaf_t, leaf_f = _leaf_template_2d()
    builders = {m: MeshBuilder(f"{group.name}_fallen_{m}_{seed}", m, group, smooth=True, recalc=False)
                for m in ("LeafGoldA", "LeafGoldB", "LeafGoldDeep")}
    mats = ["LeafGoldA", "LeafGoldB", "LeafGoldDeep"]
    placed = 0
    for i in range(count * 3):
        if placed >= count:
            break
        x = cx + rng.uniform(-spread_x, spread_x)
        z = cz + rng.uniform(-spread_z, spread_z)
        if any(math.hypot(x - ax, z - az) < ar for ax, az, ar in avoid):
            continue
        scl = rng.uniform(0.07, 0.11)
        yaw = rng.uniform(*yaw_range)
        Rm = Matrix.Rotation(yaw, 3, "Y") @ Matrix.Rotation(-math.pi / 2, 3, "X") @ Matrix.Rotation(rng.uniform(-0.5, 0.5), 3, "Z")
        vs = [tuple(Vector((x, base_y + rng.uniform(0.0, 0.004), z)) + Rm @ Vector((u * scl, v * scl, 0))) for (u, v) in leaf_t]
        builders[mats[rng.randrange(3)]].add(vs, leaf_f)
        placed += 1
    for m, b in builders.items():
        if b.verts:
            b.build()


def add_stepping_path(group, points, width=0.1, mat="StoneLight", base_y=0.282, y=0.0):
    """Irregular flat stone slabs following a polyline."""
    for i, (x, z) in enumerate(points):
        add_box(f"{group.name}_step_{i}", (width * 1.2, 0.035, width * 1.7), (x, base_y + 0.012, z), mat, group,
                bevel=0.04, seg=2, yaw=(i * 0.37) % 0.6 - 0.3)
