"""Shared builders for the Blender city: base, tiles, houses, windows, bridges, boats, etc."""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix
from tx_helpers import (
    M, V, add_box, add_cyl, add_sphere_obj, add_tube_obj, add_hip_roof, add_pagoda_roof,
    MeshBuilder, catmull, new_group, link_obj, add_ginkgo, add_broadleaf, add_cypress,
    add_rocks_ring, add_fallen_leaves, add_shrub, add_rock, add_reeds, TAU, _roof_surface,
)

S = 2.36
TILE = 2.16
FLOOR = 0.279
_N = [0]


def uniq(prefix):
    _N[0] += 1
    return f"{prefix}_{_N[0]}"


# ---------------------------------------------------------------------------
# Base + tile shells
# ---------------------------------------------------------------------------
def build_base(root):
    base = new_group("Base", root)
    # three-layer ceramic plinth with a slim champagne inlay
    add_box("BaseBody", (8.15, 0.43, 8.45), (0, -0.255, 0.0), "CeramicBase", base, bevel=0.36, seg=5)
    add_box("BaseDeck", (8.08, 0.075, 8.38), (0, -0.04, 0.0), "RoadStone", base, bevel=0.33, seg=4)
    add_box("BaseUnder", (8.22, 0.055, 8.52), (0, -0.498, 0.0), "BrassLine", base, bevel=0.3, seg=3)
    # recessed river extension
    add_box("RiverBody", (8.15, 0.36, 1.53), (0, -0.245, 4.885), "CeramicBase", base, bevel=0.32, seg=4)
    add_box("RiverUnder", (8.22, 0.055, 1.59), (0, -0.452, 4.885), "BrassLine", base, bevel=0.28, seg=3)
    # stone embankments
    add_box("BankNorth", (8.14, 0.15, 0.13), (0, 0.005, 4.19), "StoneLight", base, bevel=0.045, seg=2)
    add_box("BankSouth", (8.14, 0.15, 0.13), (0, 0.005, 5.575), "StoneLight", base, bevel=0.045, seg=2)
    add_box("BankWest", (0.135, 0.15, 1.27), (-4.005, 0.005, 4.885), "StoneLight", base, bevel=0.045, seg=2)
    add_box("BankEast", (0.135, 0.15, 1.27), (4.005, 0.005, 4.885), "StoneLight", base, bevel=0.045, seg=2)
    # thin brass reveal around deck perimeter (visual jewelry)
    for (w, d, x, z) in [(7.98, 0.022, 0, 4.085), (7.98, 0.022, 0, -4.085),
                          (0.022, 8.16, 3.99, 0), (0.022, 8.16, -3.99, 0)]:
        add_box(uniq("DeckInlay"), (w, 0.012, d), (x, 0.0005, z), "BrassLine", base, bevel=0.005, seg=1, smooth=False)

    # road lane markings in the 0.2 m gaps between tiles
    mark = "RoadMarking"
    gap = S / 2  # 1.18
    for sign in (-1, 1):
        zc = sign * gap
        for axis in ("x", "z"):
            pos = -3.42
            k = 0
            while pos <= 3.42:
                if abs(pos) > 0.42:
                    y = 0.001
                    if axis == "x":
                        add_box(uniq("LaneDash"), (0.3, 0.012, 0.032), (pos, y, zc), mark, base, bevel=0.012, seg=1, smooth=False, weighted=False)
                    else:
                        add_box(uniq("LaneDash"), (0.032, 0.012, 0.3), (zc, y, pos), mark, base, bevel=0.012, seg=1, smooth=False, weighted=False)
                pos += 0.62
                k += 1
    # crosswalks around the four central junctions
    for sx in (-1, 1):
        for sz in (-1, 1):
            for i in (-1, 0, 1):
                add_box(uniq("Crosswalk"), (0.2, 0.013, 0.032), (sx * (gap - 0.26), 0.002, sz * (gap + i * 0.085)), mark, base, bevel=0.01, seg=1, smooth=False, weighted=False)
                add_box(uniq("Crosswalk"), (0.032, 0.013, 0.2), (sx * (gap + i * 0.085), 0.002, sz * (gap - 0.26)), mark, base, bevel=0.01, seg=1, smooth=False, weighted=False)
    # tiny brass corner studs on the outer base deck
    for sx in (-1, 1):
        for sz in (-1, 1):
            if sz > 0:
                add_sphere_obj(uniq("BaseStud"), 0.028, (sx * 3.95, 0.0, sz * 3.95), "Brass", base, scale=(1, 0.4, 1), subdiv=2)
    return base


def build_tile_base(group, top_mat="CeramicTile", slab_mat="CeramicTileWarm"):
    add_box(group.name + "_tray", (2.265, 0.036, 2.265), (0, 0.004, 0), "CeramicBase", group, bevel=0.095, seg=3)
    add_box(group.name + "_slab", (2.16, 0.24, 2.16), (0, 0.13, 0), slab_mat, group, bevel=0.105, seg=4)
    add_box(group.name + "_top", (2.0, 0.032, 2.0), (0, 0.262, 0), top_mat, group, bevel=0.085, seg=3)
    # slim brass line around the tile side (top edge)
    # four thin strips at the tile's shoulder
    for (w, d, x, z) in [(2.02, 0.012, 0, 1.018), (2.02, 0.012, 0, -1.018),
                          (0.012, 2.02, 1.018, 0), (0.012, 2.02, -1.018, 0)]:
        add_box(uniq("TileLine"), (w, 0.012, d), (x, 0.247, z), "BrassLine", group, bevel=0.005, seg=1, smooth=False, weighted=False)


# ---------------------------------------------------------------------------
# Facade details
# ---------------------------------------------------------------------------
def add_window_front(group, x, y, z, w=0.22, h=0.24, glass="WindowWarm", frame="WoodDark", bars=True, sill=True):
    add_box(uniq("WinGlass"), (w, h, 0.022), (x, y, z + 0.008), glass, group, bevel=0.004, seg=1, smooth=False, weighted=False)
    bz = z + 0.03
    add_box(uniq("WinFrame"), (w + 0.06, 0.032, 0.04), (x, y + h / 2 + 0.014, bz), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    add_box(uniq("WinFrame"), (w + 0.06, 0.032, 0.04), (x, y - h / 2 - 0.014, bz), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    add_box(uniq("WinFrame"), (0.032, h + 0.06, 0.04), (x - w / 2 - 0.014, y, bz), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    add_box(uniq("WinFrame"), (0.032, h + 0.06, 0.04), (x + w / 2 + 0.014, y, bz), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    if bars:
        add_box(uniq("WinBar"), (0.018, h, 0.03), (x, y, z + 0.036), frame, group, bevel=0.005, seg=1, smooth=False, weighted=False)
        add_box(uniq("WinBar"), (w, 0.018, 0.03), (x, y, z + 0.036), frame, group, bevel=0.005, seg=1, smooth=False, weighted=False)
    if sill:
        add_box(uniq("WinSill"), (w + 0.1, 0.028, 0.075), (x, y - h / 2 - 0.054, z + 0.02), "StoneLight", group, bevel=0.012, seg=1, smooth=False, weighted=False)


def add_window_side(group, x, y, z, w=0.22, h=0.22, glass="WindowWarm", frame="WoodDark", bars=True):
    add_box(uniq("WinGlass"), (0.022, h, w), (x + 0.008, y, z), glass, group, bevel=0.004, seg=1, smooth=False, weighted=False)
    bx = x + 0.03
    add_box(uniq("WinFrame"), (0.04, 0.032, w + 0.06), (bx, y + h / 2 + 0.014, z), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    add_box(uniq("WinFrame"), (0.04, 0.032, w + 0.06), (bx, y - h / 2 - 0.014, z), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    add_box(uniq("WinFrame"), (0.04, h + 0.06, 0.032), (bx, y, z - w / 2 - 0.014), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    add_box(uniq("WinFrame"), (0.04, h + 0.06, 0.032), (bx, y, z + w / 2 + 0.014), frame, group, bevel=0.009, seg=1, smooth=False, weighted=False)
    if bars:
        add_box(uniq("WinBar"), (0.03, h, 0.018), (x + 0.036, y, z), frame, group, bevel=0.005, seg=1, smooth=False, weighted=False)
        add_box(uniq("WinBar"), (0.03, 0.018, w), (x + 0.036, y, z), frame, group, bevel=0.005, seg=1, smooth=False, weighted=False)
    add_box(uniq("WinSill"), (0.075, 0.028, w + 0.1), (x + 0.02, y - h / 2 - 0.054, z), "StoneLight", group, bevel=0.012, seg=1, smooth=False, weighted=False)


def add_door_front(group, x, y_bottom, z, w=0.22, h=0.36, panel="WoodDark", frame="WoodDark", steps=1, step_mat="StoneLight"):
    add_box(uniq("DoorPanel"), (w, h, 0.026), (x, y_bottom + h / 2, z + 0.018), panel, group, bevel=0.012, seg=2)
    bz = z + 0.032
    add_box(uniq("DoorFrame"), (0.035, h + 0.05, 0.05), (x - w / 2 - 0.016, y_bottom + (h + 0.04) / 2, bz), frame, group, bevel=0.01, seg=1, smooth=False, weighted=False)
    add_box(uniq("DoorFrame"), (0.035, h + 0.05, 0.05), (x + w / 2 + 0.016, y_bottom + (h + 0.04) / 2, bz), frame, group, bevel=0.01, seg=1, smooth=False, weighted=False)
    add_box(uniq("DoorFrame"), (w + 0.09, 0.04, 0.055), (x, y_bottom + h + 0.022, bz), frame, group, bevel=0.01, seg=1, smooth=False, weighted=False)
    add_box(uniq("DoorInset"), (w * 0.34, h * 0.34, 0.012), (x - w * 0.19, y_bottom + h * 0.62, z + 0.038), "WoodWarm", group, bevel=0.006, seg=1, smooth=False, weighted=False)
    add_box(uniq("DoorInset"), (w * 0.34, h * 0.34, 0.012), (x + w * 0.19, y_bottom + h * 0.62, z + 0.038), "WoodWarm", group, bevel=0.006, seg=1, smooth=False, weighted=False)
    add_sphere_obj(uniq("DoorKnob"), 0.018, (x + w * 0.28, y_bottom + h * 0.48, z + 0.045), "Brass", group, scale=(1, 1, 0.6), subdiv=1)
    for i in range(steps):
        add_box(uniq("DoorStep"), (w + 0.22 + i * 0.08, 0.055, 0.11), (x, y_bottom - 0.027 - i * 0.055, z + 0.075 + i * 0.09), step_mat, group, bevel=0.025, seg=2)


def add_lantern(group, x, y, z, size=0.065, cord=0.06, mat="LanternWarm"):
    add_cyl(uniq("LanternCord"), 0.006, cord, (x, y + size * 0.95 + cord / 2, z), "WoodDark", group, vertices=6, bevel=0.0, smooth=False)
    add_sphere_obj(uniq("Lantern"), size, (x, y, z), mat, group, scale=(0.9, 1.12, 0.9), subdiv=2, yaw=0)
    add_cyl(uniq("LanternCap"), size * 0.4, 0.024, (x, y + size * 1.02, z), "Gold", group, vertices=10, bevel=0.006)
    add_cyl(uniq("LanternCap"), size * 0.34, 0.022, (x, y - size * 1.0, z), "Gold", group, vertices=10, bevel=0.006)
    add_cyl(uniq("LanternTassel"), 0.006, 0.09, (x, y - size * 1.18, z), "RedFabric", group, vertices=5, bevel=0.0, smooth=False)


def add_courtyard_wall(group, x1, z1, x2, z2, height=0.3, thickness=0.075, y_base=FLOOR,
                       wall="Plaster", cap="SlateDark"):
    dx, dz = x2 - x1, z2 - z1
    length = math.hypot(dx, dz)
    yaw = math.atan2(-dz, dx)
    cx, cz = (x1 + x2) / 2, (z1 + z2) / 2
    add_box(uniq("Wall"), (length, height, thickness), (cx, y_base + height / 2, cz), wall, group, bevel=0.028, seg=2, yaw=yaw)
    add_box(uniq("WallCap"), (length + 0.04, 0.045, thickness + 0.085), (cx, y_base + height + 0.022, cz), cap, group, bevel=0.022, seg=2, yaw=yaw)
    add_box(uniq("WallCapRidge"), (length + 0.03, 0.024, 0.048), (cx, y_base + height + 0.058, cz), "SlateLight", group, bevel=0.016, seg=2, yaw=yaw)
    # footing course
    add_box(uniq("WallFoot"), (length + 0.02, 0.05, thickness + 0.04), (cx, y_base + 0.025, cz), "StoneLight", group, bevel=0.014, seg=1, smooth=False, weighted=False, yaw=yaw)


def add_pond(group, name, cx, cz, rx, rz, y=0.29, depth=0.022, rim_tube=0.026, rim_mat="StoneLight", water_mat="WaterPlaceholder"):
    """Elliptical pond with a ceramic rim; the water surface is a separate object named `name`."""
    n = 40
    top = []
    for i in range(n):
        a = TAU * i / n
        top.append((cx + math.cos(a) * rx, y, cz + math.sin(a) * rz))
    mb = MeshBuilder(name, water_mat, group, smooth=False, recalc=True)
    vs = top + [(p[0], p[1] - depth, p[2]) for p in top]
    fs = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        fs.append((i, j, j + n, i + n))
    mb.add(vs, fs)
    obj = mb.build()
    # rim
    mb_rim = MeshBuilder(uniq(name + "_rim"), rim_mat, group, smooth=True, recalc=True)
    ring = [(cx + math.cos(TAU * i / 40) * rx * 1.035, y + 0.001, cz + math.sin(TAU * i / 40) * rz * 1.035) for i in range(40)]
    mb_rim.add_tube(ring, rim_tube, sides=8, closed=True)
    # a few rim stones
    rng = random.Random(hash(name) & 0xFFFF)
    for k in range(8):
        a = rng.uniform(0, TAU)
        mb_rim.add_ico((cx + math.cos(a) * rx * 1.12, y + 0.01, cz + math.sin(a) * rz * 1.12),
                       (0.055 * rng.uniform(.8, 1.2), 0.035, 0.05 * rng.uniform(.8, 1.2)), rng=rng, jitter=0.2, subdiv=1)
    mb_rim.build()
    return obj


def add_flat_path(group, name, points, width=0.11, y=FLOOR + 0.002, mat="StoneLight", thickness=0.018, taper=None):
    mb = MeshBuilder(uniq(name), mat, group, smooth=True, recalc=True)
    pts = [(p[0], y, p[1]) if len(p) == 2 else p for p in points]
    mb.add_ribbon(pts, width, thickness=thickness, width_dir=None, taper=taper)
    mb.build()


def add_stone_edge(group, name, cx, cz, rx, rz, y=FLOOR + 0.02, n=10, size=0.065, seed=11, mat="StoneLight", yaw=0.0):
    rng = random.Random(seed)
    for i in range(n):
        a = TAU * i / n + rng.uniform(-0.1, 0.1)
        add_sphere_obj(uniq(name), size * rng.uniform(0.7, 1.25), (cx + math.cos(a) * rx, y, cz + math.sin(a) * rz),
                       mat, group, scale=(rng.uniform(.8, 1.3), rng.uniform(.45, .7), rng.uniform(.8, 1.3)), subdiv=1, yaw=rng.uniform(0, TAU))


def add_house(group, name, x, z, w, d, wall_h, roof_h, y_base=FLOOR, base_h=0.07,
              wall="Plaster", roof="SlateRoof", door_x=None, windows_front=(), windows_side=(),
              front_steps=1, ridge_ratio=0.58, roof_overhang=0.12, roof_ribs=True, uplift=0.14,
              beams=True, corner_posts=True, finial=None, door_panel="WoodDark", yaw=0.0,
              windows_front_y=None, windows_side_y=None, roof_ridge_mat="SlateDark"):
    """Traditional house with plaster walls, timber accents, lattice windows and curved roof.
    positions (door_x, windows_front, windows_side) are offsets relative to the house centre."""
    gy = y_base
    # stone plinth & walls
    add_box(uniq(name + "_plinth"), (w + 0.12, base_h, d + 0.12), (x, gy + base_h / 2, z), "StoneLight", group, bevel=0.032, seg=2, yaw=yaw)
    wall_top = gy + base_h + wall_h
    add_box(uniq(name + "_wall"), (w, wall_h, d), (x, gy + base_h + wall_h / 2, z), wall, group, bevel=0.022, seg=2, yaw=yaw)
    front_z = z + d / 2
    right_x = x + w / 2
    # timber beams & corner posts
    if beams:
        for by, bh in ((gy + base_h + 0.055, 0.045), (wall_top - 0.045, 0.05)):
            add_box(uniq("BeamFront"), (w + 0.03, bh, 0.035), (x, by, front_z + 0.012), "WoodDark", group, bevel=0.01, seg=1, smooth=False, weighted=False)
            add_box(uniq("BeamSide"), (0.035, bh, d + 0.03), (right_x + 0.012, by, z), "WoodDark", group, bevel=0.01, seg=1, smooth=False, weighted=False)
    if corner_posts:
        for sxn in (-1, 1):
            if yaw == 0.0:
                add_box(uniq("PostFront"), (0.046, wall_h, 0.05), (x + sxn * (w / 2 - 0.012), gy + base_h + wall_h / 2, front_z + 0.015), "WoodDark", group, bevel=0.012, seg=1, smooth=False, weighted=False)
            # simplified for unrotated only; rotated roofs are handled by yaw on roof only
        add_box(uniq("PostSide"), (0.05, wall_h, 0.046), (right_x + 0.015, gy + base_h + wall_h / 2, z - d / 2 + 0.012), "WoodDark", group, bevel=0.012, seg=1, smooth=False, weighted=False)
        add_box(uniq("PostSide"), (0.05, wall_h, 0.046), (right_x + 0.015, gy + base_h + wall_h / 2, z + d / 2 - 0.012), "WoodDark", group, bevel=0.012, seg=1, smooth=False, weighted=False)
    # openings
    win_y = windows_front_y if windows_front_y is not None else (gy + base_h + wall_h * 0.56)
    if door_x is not None:
        add_door_front(group, x + door_x, gy + base_h, front_z, w=0.2, h=min(0.34, wall_h * 0.72), panel=door_panel, steps=front_steps)
    for wx in windows_front:
        add_window_front(group, x + wx, win_y, front_z, w=min(0.2, w * 0.22), h=min(0.22, wall_h * 0.42))
    sy = windows_side_y if windows_side_y is not None else (gy + base_h + wall_h * 0.56)
    for wz in windows_side:
        add_window_side(group, right_x, sy, z + wz, w=min(0.18, d * 0.3), h=min(0.2, wall_h * 0.4))
    # roof
    roof_info = add_hip_roof(uniq(name + "_roof"), w, d, roof_h, (x, wall_top, z), group, mat=roof,
                             ridge_ratio=ridge_ratio, overhang=roof_overhang, uplift=uplift, yaw=yaw,
                             ribs=roof_ribs, finial=finial, ridge_mat=roof_ridge_mat)
    return {"wall_top": wall_top, "roof": roof_info, "front_z": front_z, "right_x": right_x}


# ---------------------------------------------------------------------------
# Pavilion (hex)
# ---------------------------------------------------------------------------
def add_pavilion_hex(group, name, x, z, radius=0.42, column_h=0.58, roof_h=0.4, y_base=FLOOR,
                     roof_yaw=math.pi / 6, step=True, roof_mat="SlateRoof", floor_mat="CeramicWhite",
                     columns=6, railing=True, table=True, lantern=True):
    # two-step stone base
    add_cyl(uniq(name + "_base0"), radius + 0.2, 0.045, (x, y_base + 0.0225, z), "StoneLight", group, vertices=6, bevel=0.02, yaw=roof_yaw)
    add_cyl(uniq(name + "_base1"), radius + 0.11, 0.065, (x, y_base + 0.062, z), floor_mat, group, vertices=6, bevel=0.022, yaw=roof_yaw)
    add_cyl(uniq(name + "_floor"), radius + 0.06, 0.025, (x, y_base + 0.102, z), "CeramicInset", group, vertices=6, bevel=0.01, yaw=roof_yaw)
    fy = y_base + 0.115
    # columns & ring beam
    col_angles = [roof_yaw + k * TAU / columns for k in range(columns)]
    cr = radius * 0.9
    for a in col_angles:
        cx, cz = x + math.cos(a) * cr, z + math.sin(a) * cr
        add_cyl(uniq(name + "_col"), 0.032, column_h, (cx, fy + column_h / 2, cz), "WoodWarm", group, vertices=14, bevel=0.008)
        add_cyl(uniq(name + "_colbase"), 0.05, 0.03, (cx, fy + 0.015, cz), "StoneLight", group, vertices=14, bevel=0.008)
        add_cyl(uniq(name + "_colcap"), 0.045, 0.035, (cx, fy + column_h - 0.015, cz), "WoodDark", group, vertices=14, bevel=0.008)
        # bracket blocks
        add_box(uniq(name + "_bracket"), (0.1, 0.05, 0.1), (cx, fy + column_h - 0.04, cz), "WoodWarm", group, bevel=0.02, seg=1)
    beam_ring = [(x + math.cos(a) * cr, fy + column_h - 0.02, z + math.sin(a) * cr) for a in col_angles]
    add_tube_obj(uniq(name + "_beam"), beam_ring, 0.026, "WoodWarm", group, sides=8, closed=True)
    # low railing between columns, leaving the front two bays open
    if railing:
        solid_sides = []
        for k in range(columns):
            a0, a1 = col_angles[k], col_angles[(k + 1) % columns]
            mid = (a0 + a1) / 2 if abs(a1 - a0) < math.pi else (a0 + (a1 + TAU - a0) / 2)
            # skip the side closest to the camera/front (+z)
            if math.sin(mid) > 0.55:
                continue
            p0 = (x + math.cos(a0) * cr, fy + 0.28, z + math.sin(a0) * cr)
            p1 = (x + math.cos(a1) * cr, fy + 0.28, z + math.sin(a1) * cr)
            add_tube_obj(uniq(name + "_rail"), [p0, p1], 0.016, "WoodDark", group, sides=6)
            midp = ((p0[0] + p1[0]) / 2, fy + 0.16, (p0[2] + p1[2]) / 2)
            add_cyl(uniq(name + "_baluster"), 0.012, 0.24, midp, "WoodDark", group, vertices=6, bevel=0.0, smooth=False)
    if table:
        add_cyl(uniq(name + "_table"), 0.15, 0.045, (x, fy + 0.26, z), "StoneLight", group, vertices=20, bevel=0.014)
        add_cyl(uniq(name + "_tableLeg"), 0.055, 0.24, (x, fy + 0.13, z), "CeramicWhite", group, vertices=14, bevel=0.012)
    roof = add_pagoda_roof(uniq(name + "_roof"), radius + 0.22, roof_h, (x, fy + column_h, z), group, mat=roof_mat,
                           sides=6, uplift=0.2, yaw=roof_yaw, finial_mat="Gold")
    if lantern:
        add_lantern(group, x, fy + column_h - 0.13, z, size=0.055, cord=0.03)
    if step:
        add_box(uniq(name + "_step0"), (0.34, 0.055, 0.13), (x, y_base + 0.027, z + radius + 0.31), "StoneLight", group, bevel=0.025, seg=2)
        add_box(uniq(name + "_step1"), (0.38, 0.045, 0.11), (x, y_base + 0.022, z + radius + 0.42), "StoneLight", group, bevel=0.02, seg=2)
    return roof


# ---------------------------------------------------------------------------
# Bridge (stone arch) - local path along z (can rotate with yaw)
# ---------------------------------------------------------------------------
def add_arch_bridge(group, name, center, length=0.92, width=0.34, rise=0.22, arch_r=0.22,
                    y_base=FLOOR, mat="StoneLight", yaw=0.0, railings=True):
    cx, cy, cz = center
    cosy, siny = math.cos(yaw), math.sin(yaw)

    def T(x, h, z):
        return (cx + x * cosy + z * siny, cy + h, cz - x * siny + z * cosy)

    L = length
    half = L / 2

    def deck_h(s):  # s in [-half, half]
        return rise * max(0.0, math.cos(math.pi * s / (2 * half))) ** 1.2 + 0.055

    # deck: curved ribbon along z
    pts = [T(0, deck_h(s), s) for s in [(-half + 2 * half * i / 18) for i in range(19)]]
    mb_deck = MeshBuilder(uniq(name + "_deck"), mat, group, smooth=True)
    mb_deck.add_ribbon(pts, width, thickness=0.085, width_dir=(cosy, 0, -siny))
    mb_deck.build()
    # side fascia (stepped stone look) - vertical band along both edges
    mb_side = MeshBuilder(uniq(name + "_fascia"), "StoneGray", group, smooth=True)
    for side in (-1, 1):
        xoff = side * (width / 2 - 0.025)
        pts_side = [T(xoff, deck_h(s) - 0.01, s) for s in [(-half + 2 * half * i / 18) for i in range(19)]]
        mb_side.add_ribbon(pts_side, 0.09, thickness=0.07, width_dir="vertical")
    mb_side.build()

    # arch opening (half-annulus extruded across width)
    mb_arch = MeshBuilder(uniq(name + "_arch"), "StoneGray", group, smooth=True)
    rings = 18
    arc_c_y = arch_r * 0.95
    r_in = arch_r - 0.07
    r_out = arch_r + 0.02
    vs = []
    for j in range(rings + 1):
        th = math.pi * j / rings
        for rr in (r_in, r_out):
            for sx in (-width / 2 - 0.03, width / 2 + 0.03):
                z = math.cos(th) * rr
                h = arc_c_y + math.sin(th) * rr - 0.04
                vs.append(T(sx, h, z))
    # indices: per j: [in-left, in-right, out-left, out-right]? build explicit
    vs = []
    for j in range(rings + 1):
        th = math.pi * j / rings
        zin, zout = math.cos(th) * r_in, math.cos(th) * r_out
        yin, yout = arc_c_y + math.sin(th) * r_in - 0.04, arc_c_y + math.sin(th) * r_out - 0.04
        vs.append([T(-width / 2 - 0.03, yin, zin), T(width / 2 + 0.03, yin, zin), T(width / 2 + 0.03, yout, zout), T(-width / 2 - 0.03, yout, zout)])
    # convert to flat vertices
    flat = [p for ring in vs for p in ring]
    fa = []
    for j in range(rings):
        a = j * 4
        b = (j + 1) * 4
        # inner curved face, outer curved face, front face, back face
        fa += [(a, a + 1, b + 1, b), (a + 2, a + 3, b + 3, b + 2), (a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1)]
    # end caps
    fa += [(0, 2, 3, 1), (rings * 4, rings * 4 + 1, rings * 4 + 3, rings * 4 + 2)]
    mb_arch.add(flat, fa)
    mb_arch.build()
    # abutments
    for sz in (-1, 1):
        add_box(uniq(name + "_abutment"), (width + 0.09, 0.14, 0.18), T(0, 0.04, sz * (half - 0.04)), "StoneGray", group, bevel=0.035, seg=2, yaw=yaw)
    # steps at both ends
    for sz in (-1, 1):
        add_box(uniq(name + "_endstep"), (width * 0.96, 0.05, 0.14), T(0, 0.015, sz * (half + 0.07)), "StoneLight", group, bevel=0.02, seg=2, yaw=yaw)
    # balustrades
    if railings:
        for side in (-1, 1):
            xoff = side * (width / 2 - 0.02)
            pts_r = [T(xoff, deck_h(s) + 0.13, s) for s in [(-half + 0.06 + (L - 0.12) * i / 10) for i in range(11)]]
            add_tube_obj(uniq(name + "_rail"), pts_r, 0.022, "CeramicWhite", group, sides=7)
            for i, s in enumerate([(-half + 0.08 + (L - 0.16) * j / 6) for j in range(7)]):
                p = T(xoff, deck_h(s) + 0.07, s)
                add_box(uniq(name + "_baluster"), (0.04, 0.15, 0.04), p, "CeramicWhite", group, bevel=0.014, seg=1, yaw=yaw)
                add_sphere_obj(uniq(name + "_balusterCap"), 0.032, (p[0], p[1] + 0.085, p[2]), "CeramicWhite", group, scale=(1, 0.9, 1), subdiv=1)
    return deck_h


# ---------------------------------------------------------------------------
# Boats
# ---------------------------------------------------------------------------
def build_boat(root, name, pos, heading=0.0, scale=1.0, cabin=True):
    g = new_group(name, root, loc=pos)
    g.rotation_euler = (0, 0, heading)

    def loc(x, y, z):
        return (x, y, z)

    # hull top-view outline, extruded vertically (flat)
    hull_pts = [(0, -0.32), (0.1, -0.29), (0.14, -0.16), (0.14, 0.05), (0.1, 0.22), (0.04, 0.34), (0, 0.37),
                (-0.04, 0.34), (-0.1, 0.22), (-0.14, 0.05), (-0.14, -0.16), (-0.1, -0.29)]
    hull = MeshBuilder(uniq(name + "_hull"), "CeramicWhite", g, smooth=False)
    hull.add_extruded_polygon(hull_pts, 0.14, center=(0, 0.08, 0), plane="xz")
    hull.build()
    add_box(uniq(name + "_deck"), (0.2, 0.028, 0.5), (0, 0.16, -0.03), "WoodLight", g, bevel=0.025, seg=2)
    add_box(uniq(name + "_trim"), (0.27, 0.022, 0.02), (0, 0.12, 0.13), "WoodWarm", g, bevel=0.01, seg=1, smooth=False, weighted=False)
    if cabin:
        add_box(uniq(name + "_cabin"), (0.18, 0.14, 0.2), (0, 0.25, -0.05), "CeramicWhite", g, bevel=0.03, seg=2)
        add_box(uniq(name + "_cabtop"), (0.21, 0.03, 0.23), (0, 0.335, -0.05), "CeramicWhite", g, bevel=0.03, seg=2)
        for sx in (-1, 1):
            add_box(uniq(name + "_win"), (0.012, 0.05, 0.13), (sx * 0.094, 0.26, -0.05), "WindowWarm", g, bevel=0.005, seg=1, smooth=False, weighted=False)
            add_box(uniq(name + "_rail"), (0.014, 0.1, 0.3), (sx * 0.125, 0.21, 0.06), "CableWhite", g, bevel=0.005, seg=1, smooth=False, weighted=False)
        add_cyl(uniq(name + "_funnel"), 0.018, 0.12, (0, 0.38, -0.12), "WoodWarm", g, vertices=10, bevel=0.006)
        add_cyl(uniq(name + "_mast"), 0.009, 0.3, (0, 0.33, 0.13), "WoodDark", g, vertices=8, bevel=0.003)
        add_box(uniq(name + "_flag"), (0.005, 0.09, 0.13), (0, 0.45, 0.2), "RedFabric", g, bevel=0.002, seg=1, smooth=False, weighted=False)
    # bow post
    add_sphere_obj(uniq(name + "_bow"), 0.03, (0, 0.17, 0.33), "Brass", g, scale=(1, 0.8, 1), subdiv=2)
    return g


# ---------------------------------------------------------------------------
# Violin / lakes
# ---------------------------------------------------------------------------
VIOLIN_RIGHT = [(0.0, -0.44), (0.1, -0.435), (0.19, -0.39), (0.245, -0.3), (0.25, -0.21), (0.22, -0.13),
                (0.18, -0.065), (0.16, -0.015), (0.165, 0.04), (0.195, 0.1), (0.22, 0.18), (0.225, 0.26),
                (0.2, 0.33), (0.15, 0.38), (0.08, 0.405), (0.0, 0.41)]

LAKE_RIGHT = [(0.0, -0.48), (0.10, -0.475), (0.20, -0.43), (0.27, -0.34), (0.285, -0.24),
              (0.255, -0.15), (0.21, -0.075), (0.185, -0.02), (0.19, 0.035), (0.225, 0.10),
              (0.26, 0.185), (0.265, 0.27), (0.235, 0.345), (0.18, 0.40), (0.11, 0.435),
              (0.085, 0.46), (0.07, 0.62), (0.065, 0.78), (0.10, 0.82), (0.135, 0.875),
              (0.105, 0.93), (0.05, 0.955), (0.0, 0.96)]


def violin_outline():
    right = VIOLIN_RIGHT
    left = [(-x, y) for (x, y) in reversed(right[1:-1])]
    return right + left


def violin_lake_outline():
    left = [(-x, y) for (x, y) in reversed(LAKE_RIGHT[1:-1])]
    return LAKE_RIGHT + left


def add_violin(group, name, center, scale=1.0, yaw=0.0, lean=0.0, body_mat="WoodWarm", dark_mat="WoodDark", strings=True, rim=True):
    cx, cy, cz = center
    cosy, siny = math.cos(yaw), math.sin(yaw)
    cosl, sinl = math.cos(lean), math.sin(lean)

    def xf(lx, ly, lz):
        # lean around Z (in XY plane), then yaw around Y, then translate
        lx2 = lx * cosl - ly * sinl
        ly2 = lx * sinl + ly * cosl
        x = (lx2 * cosy + lz * siny) * scale
        z = (-lx2 * siny + lz * cosy) * scale
        y = ly2 * scale
        return (cx + x, cy + y, cz + z)

    def add_local_box(mb, lc, dims):
        lx, ly, lz = lc
        w, h, d = dims
        xs = [lx - w / 2, lx + w / 2]
        ys = [ly - h / 2, ly + h / 2]
        zs = [lz - d / 2, lz + d / 2]
        vs = [xf(x, y, z) for x in xs for y in ys for z in zs]
        fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        mb.add(vs, fs)

    mb_body = MeshBuilder(uniq(name + "_body"), body_mat, group, smooth=False, recalc=True)
    pts = violin_outline()
    # front/back caps via tessellation in local 2D plane
    from mathutils.geometry import tessellate_polygon
    poly = [Vector((p[0], p[1], 0)) for p in pts]
    tris = tessellate_polygon([poly])
    d = 0.035
    vs = [xf(p[0], p[1], d) for p in pts] + [xf(p[0], p[1], -d) for p in pts]
    n = len(pts)
    fs = [(t[0], t[1], t[2]) for t in tris] + [(t[0] + n, t[2] + n, t[1] + n) for t in tris]
    for i in range(n):
        j = (i + 1) % n
        fs.append((i, i + n, j + n, j))
    mb_body.add(vs, fs)
    mb_body.build()
    # rim / purfling tube along the front outline
    if rim:
        mb_rim = MeshBuilder(uniq(name + "_purfling"), "Gold", group, smooth=True)
        rim_pts = [xf(p[0] * 0.985, p[1] * 0.985, d + 0.004) for p in pts]
        mb_rim.add_tube(rim_pts, 0.0065, sides=5, closed=True)
        mb_rim.build()
    mb_dark = MeshBuilder(uniq(name + "_dark"), dark_mat, group, smooth=False, recalc=True)
    # neck & fingerboard
    add_local_box(mb_dark, (0, 0.56, 0.03), (0.06, 0.34, 0.04))
    add_local_box(mb_dark, (0, 0.68, 0.07), (0.045, 0.32, 0.018))
    # scroll
    add_local_box(mb_dark, (0, 0.85, 0.035), (0.095, 0.08, 0.075))
    add_local_box(mb_dark, (0, 0.9, 0.035), (0.055, 0.055, 0.06))
    # pegs
    for sy, sx in ((0.79, 1), (0.75, -1), (0.71, 1), (0.67, -1)):
        add_local_box(mb_dark, (sx * 0.075, sy, 0.035), (0.07, 0.018, 0.018))
        mb_dark.add_ico(xf(sx * 0.105, sy, 0.035), (0.02 * scale,) * 3, subdiv=1)
    # tailpiece and bridge
    mb_dark.add_ico(xf(0, -0.11, 0.07), (0.045 * scale, 0.13 * scale, 0.018 * scale), subdiv=2)
    add_local_box(mb_dark, (0, 0.16, 0.075), (0.115, 0.018, 0.022))
    # f-holes (two small dark ellipses)
    for sx in (-1, 1):
        mb_dark.add_ico(xf(sx * 0.09, 0.03, d + 0.004), (0.017 * scale, 0.075 * scale, 0.006 * scale), subdiv=1)
    mb_dark.build()
    if strings:
        mb_s = MeshBuilder(uniq(name + "_strings"), "CeramicWhite", group, smooth=True)
        for i, sx in enumerate((-0.032, -0.011, 0.011, 0.032)):
            p0 = Vector(xf(sx, -0.08, 0.085))
            p1 = Vector(xf(sx, 0.17, 0.085))
            p2 = Vector(xf(sx * 0.65, 0.88, 0.09))
            mb_s.add_tube([tuple(p0), tuple(p1), tuple(p2)], 0.0045, sides=4)
        mb_s.build()


def add_violin_lake(group, name, center, scale=1.0, yaw=0.0, water_name="Water_Lake", y_base=FLOOR + 0.005,
                    outline="body", scale_x=1.0, scale_z=1.0, with_line=True):
    cx, cy, cz = center
    pts = violin_lake_outline() if outline == "full" else violin_outline()

    def rot(p):
        x, z = p[0], p[1]
        return (x * math.cos(yaw) + z * math.sin(yaw), -x * math.sin(yaw) + z * math.cos(yaw))

    # border stone ring: outer rim then inner water; outer rim is an extruded polygon outline
    rim_pts = [rot((x * 1.065 * scale_x, -z * 1.065 * scale_z)) for (x, z) in pts]  # flip z so neck points to back (-z)
    mb_rim = MeshBuilder(uniq(name + "_rim"), "CeramicWhite", group, smooth=False, recalc=True)
    # place flat, top at y_base + .04
    mb_rim.add_extruded_polygon(rim_pts, 0.07, center=(cx, y_base - 0.005, cz), plane="xz", scale=scale)
    mb_rim.build()
    inner_pts = [rot((x * 0.975 * scale_x, -z * 0.975 * scale_z)) for (x, z) in pts]
    mb_water = MeshBuilder(water_name, "WaterPlaceholder", group, smooth=False, recalc=True)
    mb_water.add_extruded_polygon(inner_pts, 0.022, center=(cx, y_base + 0.036, cz), plane="xz", scale=scale)
    mb_water.build()

    # thin inner brass/stone line on the rim (decorative)
    if with_line:
        mb_line = MeshBuilder(uniq(name + "_line"), "BrassLine", group, smooth=True)
        line_pts = []
        for (x, z) in pts:
            rx, rz = rot((x * 1.02 * scale_x, -z * 1.02 * scale_z))
            line_pts.append((cx + rx * scale, y_base + 0.058, cz + rz * scale))
        mb_line.add_tube(line_pts, 0.009, sides=5, closed=True)
        mb_line.build()


def add_curtain(group, name, cx, y_bottom, cz, width, height, folds=6, amp=0.028, yaw=0.0,
                mat="RedCurtain", rows=5, cols=44, scallop=0.0, phase=0.0):
    """Wavy fabric panel (double-sided) in the XY plane at z=cz, facing +z."""
    cosy, siny = math.cos(yaw), math.sin(yaw)

    def T(x, h, z):
        return (cx + x * cosy + z * siny, y_bottom + h, cz - x * siny + z * cosy)

    mb = MeshBuilder(uniq(name), mat, group, smooth=True, recalc=False)
    verts, faces = [], []
    for j in range(rows + 1):
        v = j / rows
        h = height * v
        if scallop and j == rows:
            pass
        for i in range(cols + 1):
            u = i / cols
            x = (u - 0.5) * width
            zz = math.sin(u * folds * TAU + phase) * amp * (0.55 + 0.45 * (1 - v))
            if scallop and j == 0:
                h2 = h - scallop * abs(math.sin(u * folds * math.pi))
            else:
                h2 = h
            verts.append(T(x, h2, zz))
    row = cols + 1
    for j in range(rows):
        for i in range(cols):
            a = j * row + i
            faces.append((a, a + 1, a + 1 + row, a + row))
    mb.add(verts, faces)
    mb.build()


def add_star(group, name, x, y, z, size=0.07, mat="Gold", yaw=0.0):
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = size if i % 2 == 0 else size * 0.42
        pts.append((math.cos(a) * r, math.sin(a) * r))
    mb = MeshBuilder(uniq(name), mat, group, smooth=False, recalc=True)
    mb.add_extruded_polygon(pts, 0.016, center=(x, y, z), plane="xy", yaw=yaw)
    mb.build()
