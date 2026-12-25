"""
Shared kit for the six new "enter the district" Blender interiors.

Coordinate convention matches the city and qinyun interior scripts:
    x = right, y = up, z = toward the viewer; V() converts to Blender's Z-up.
All scripts build on the same 12.5 × 10.6 stage and reuse the same anchors:
    product plinth (1.15, 0.80) · right work bay (3.55, -1.15) · left feature (-2.85, 0.55)
so the web engine can keep one camera choreography for every district.
"""
import bpy
import math
import os
import random
import sys
import time

ROOT = r"C:\\Users\\shee_\\OneDrive\\Desktop\\AdobeAI\\家乡文创和AI"
BL = os.path.join(ROOT, "scripts", "blender")
if BL not in sys.path:
    sys.path.insert(0, BL)

import tx_helpers
from tx_helpers import (
    TAU, MeshBuilder, add_box, add_cyl, add_sphere_obj, add_tube_obj, add_hip_roof,
    add_ginkgo, add_broadleaf, add_cypress, add_shrub, add_rock, add_rocks_ring, add_reeds,
    add_fallen_leaves, clear_scene, make_materials, new_group, set_active,
)
from tx_common import (
    uniq, add_lantern, add_pond, add_flat_path, add_arch_bridge, add_violin, add_violin_lake,
    add_curtain, build_boat,
)

FLOOR = 0.065

# ---------------------------------------------------------------------------
# Extra interior materials (safe: only the interior scripts update this dict)
# ---------------------------------------------------------------------------
EXTRA_PALETTE = {
    "StoneWhite":      dict(color="#EDE7DA", rough=0.66, metal=0.0),
    "ConcreteWhite":   dict(color="#EAE8E0", rough=0.62, metal=0.0),
    "BrickGray":       dict(color="#8B8982", rough=0.9, metal=0.0),
    "BrickDark":       dict(color="#67645F", rough=0.9, metal=0.0),
    "BrickWarm":       dict(color="#A98568", rough=0.9, metal=0.0),
    "RiceWhite":       dict(color="#F2EBD9", rough=0.86, metal=0.0),
    "RiceGold":        dict(color="#DDC38C", rough=0.82, metal=0.0),
    "Sesame":          dict(color="#E8D6A8", rough=0.8, metal=0.0),
    "PastryGold":      dict(color="#D69A3F", rough=0.78, metal=0.0),
    "PastryCrust":     dict(color="#EAC17B", rough=0.8, metal=0.0),
    "TeaGreen":        dict(color="#7F9868", rough=0.78, metal=0.0),
    "TeaAmber":        dict(color="#B67A37", rough=0.28, metal=0.0),
    "TeaLeaf":         dict(color="#A28A45", rough=0.8, metal=0.0, double=True),
    "PorcelainBlue":   dict(color="#4B6D9E", rough=0.32, metal=0.0),
    "PorcelainWhite":  dict(color="#F6F2E8", rough=0.3, metal=0.0),
    "Celadon":         dict(color="#9DBFB2", rough=0.34, metal=0.0),
    "PuppetSkin":      dict(color="#E6C3A0", rough=0.55, metal=0.0),
    "InkDark":         dict(color="#2A2724", rough=0.6, metal=0.0),
    "PuppetRed":       dict(color="#A7342B", rough=0.72, metal=0.0, double=True),
    "PuppetCream":     dict(color="#F1E6D3", rough=0.8, metal=0.0, double=True),
    "PuppetBlue":      dict(color="#4B7B8A", rough=0.72, metal=0.0),
    "PuppetPink":      dict(color="#D69B8F", rough=0.72, metal=0.0),
    "CrabOrange":      dict(color="#D56130", rough=0.38, metal=0.0),
    "CrabDark":        dict(color="#8B3921", rough=0.45, metal=0.0),
    "DoughWhite":      dict(color="#F4EBDA", rough=0.84, metal=0.0),
    "MeatPink":        dict(color="#D6A094", rough=0.76, metal=0.0),
    "BrothGold":       dict(color="#D5B174", rough=0.18, metal=0.1),
    "BambooDark":      dict(color="#9D7B4C", rough=0.82, metal=0.0),
    "SteamWhite":      dict(color="#FBF8F1", rough=0.95, metal=0.0, double=True),
    "Copper":          dict(color="#A76C40", rough=0.33, metal=0.72),
    "BronzeDark":      dict(color="#63502F", rough=0.5, metal=0.55),
    "FlameGlow":       dict(color="#FFE2A6", rough=0.35, metal=0.0, emission="#FF9E2A", emission_strength=2.4),
    "OvenGlow":        dict(color="#FFB15D", rough=0.5, metal=0.0, emission="#FF5D14", emission_strength=2.1),
    "CoalDark":        dict(color="#34302D", rough=0.95, metal=0.0),
    "MossGreen":       dict(color="#7B8C64", rough=0.95, metal=0.0),
    "GlassCool":       dict(color="#A9CBD1", rough=0.2, metal=0.05, emission="#BFDFE3", emission_strength=0.7),
    "NightBlue":       dict(color="#263845", rough=0.42, metal=0.1),
}


def start_scene():
    tx_helpers.PALETTE.update(EXTRA_PALETTE)
    clear_scene()
    make_materials()


def log(msg, started=None):
    if started is None:
        print(f"[interior] {msg}")
    else:
        print(f"[interior {time.time() - started:6.1f}s] {msg}")


# ---------------------------------------------------------------------------
# Small builders (shared with the qinyun vocabulary)
# ---------------------------------------------------------------------------
def window_front(g, name, x, y, z, w, h, cols=2, rows=2, glass="WindowWarm", frame="WoodDark", sill=True, bars=True):
    add_box(uniq(name + "_glass"), (w, h, 0.06), (x, y, z + 0.03), glass, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_top"), (w + 0.2, 0.12, 0.16), (x, y + h / 2 + 0.06, z + 0.065), frame, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_bot"), (w + 0.2, 0.12, 0.16), (x, y - h / 2 - 0.06, z + 0.065), frame, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_l"), (0.12, h + 0.24, 0.16), (x - w / 2 - 0.06, y, z + 0.065), frame, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_r"), (0.12, h + 0.24, 0.16), (x + w / 2 + 0.06, y, z + 0.065), frame, g, bevel=0.025, seg=2)
    if bars:
        for i in range(1, cols + 1):
            add_box(uniq(name + "_mv"), (0.045, h, 0.1), (x - w / 2 + w * i / (cols + 1), y, z + 0.09), frame, g, bevel=0.012, seg=1, smooth=False, weighted=False)
        for j in range(1, rows + 1):
            add_box(uniq(name + "_mh"), (w, 0.045, 0.1), (x, y - h / 2 + h * j / (rows + 1), z + 0.09), frame, g, bevel=0.012, seg=1, smooth=False, weighted=False)
    if sill:
        add_box(uniq(name + "_sill"), (w + 0.3, 0.1, 0.2), (x, y - h / 2 - 0.16, z + 0.11), "StoneLight", g, bevel=0.025, seg=2)


def window_side(g, name, x, y, z, w, h, cols=2, rows=2, glass="WindowWarm", frame="WoodDark", sill=True):
    add_box(uniq(name + "_glass"), (0.06, h, w), (x + 0.03, y, z), glass, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_top"), (0.16, 0.12, w + 0.2), (x + 0.065, y + h / 2 + 0.06, z), frame, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_bot"), (0.16, 0.12, w + 0.2), (x + 0.065, y - h / 2 - 0.06, z), frame, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_l"), (0.16, h + 0.24, 0.12), (x + 0.065, y, z - w / 2 - 0.06), frame, g, bevel=0.025, seg=2)
    add_box(uniq(name + "_r"), (0.16, h + 0.24, 0.12), (x + 0.065, y, z + w / 2 + 0.06), frame, g, bevel=0.025, seg=2)
    for i in range(1, cols + 1):
        add_box(uniq(name + "_mv"), (0.1, h, 0.045), (x + 0.09, y, z - w / 2 + w * i / (cols + 1)), frame, g, bevel=0.012, seg=1, smooth=False, weighted=False)
    for j in range(1, rows + 1):
        add_box(uniq(name + "_mh"), (0.1, 0.045, w), (x + 0.09, y - h / 2 + h * j / (rows + 1), z), frame, g, bevel=0.012, seg=1, smooth=False, weighted=False)
    if sill:
        add_box(uniq(name + "_sill"), (0.2, 0.1, w + 0.3), (x + 0.11, y - h / 2 - 0.16, z), "StoneLight", g, bevel=0.025, seg=2)


def _beam(name, dims, center, g, mat="WoodDark", bevel=0.025):
    return add_box(uniq(name), dims, center, mat, g, bevel=bevel, seg=2)


def make_wall(g, name, cx, cz, width, depth, height, base_y=FLOOR, mat="Plaster", cap=True, thick=0.24, along="x"):
    y = base_y + height / 2
    add_box(uniq(name), (width, height, depth), (cx, y, cz), mat, g, bevel=0.035, seg=2)
    add_box(uniq(name + "_foot"), (width + 0.06, 0.16, depth + 0.08), (cx, base_y + 0.08, cz), "StoneLight", g, bevel=0.03, seg=2)
    if cap:
        add_box(uniq(name + "_cap"), (width + 0.5, 0.13, depth + 0.36), (cx, base_y + height + 0.05, cz), "SlateDark", g, bevel=0.035, seg=2)
        add_box(uniq(name + "_ridge"), (width + 0.55, 0.07, depth + 0.14), (cx, base_y + height + 0.145, cz), "SlateLight", g, bevel=0.025, seg=2)


def scaled_tree(root, name, x, z, kind, scale, seed, height=2.0, radius=0.9, density=0.72, base_y=FLOOR):
    g = new_group(name, root, loc=(x, base_y, z))
    g.scale = (scale, scale, scale)
    if kind == "ginkgo":
        add_ginkgo(g, 0, 0, height=height, radius=radius, seed=seed, base_y=0.0, leaf_density=density)
    elif kind == "broadleaf":
        add_broadleaf(g, 0, 0, height=height, radius=radius, seed=seed, base_y=0.0, leaf_density=density)
    else:
        add_cypress(g, 0, 0, height=height, radius=radius * 0.4, seed=seed, base_y=0.0)
    return g


def potted_plant(root, name, x, z, size=0.24, seed=1, colors=("LeafGreen", "LeafSage"), flower=None, pot_mat="CeramicWhite"):
    add_cyl(uniq(name + "_pot"), size * 1.05, size * 1.55, (x, FLOOR + size * 0.775, z), pot_mat, root, r_top=size * 1.2, vertices=24, bevel=0.025)
    add_cyl(uniq(name + "_potrim"), size * 1.22, 0.07, (x, FLOOR + size * 1.55, z), pot_mat, root, vertices=24, bevel=0.02)
    add_cyl(uniq(name + "_soil"), size * 1.05, 0.05, (x, FLOOR + size * 1.56, z), "TrunkDark", root, vertices=20, bevel=0.012)
    add_shrub(root, x, z, radius=size * 1.45, seed=seed, base_y=FLOOR + size * 1.52, colors=colors, height=1.2, flower=flower)


def build_ground(root, prefix, light="StoneLight", warm="Sandstone", base="CeramicBase",
                 deck="StoneGray", disc="StoneGray", disc_top="CeramicTrim", accent="BrassLine",
                 disc_radius=1.55, disc_top_radius=1.37, with_inlay=True):
    add_box(uniq(prefix + "GroundBase"), (12.95, 0.36, 11.0), (0, -0.18, 0), base, root, bevel=0.32, seg=4)
    add_box(uniq(prefix + "GroundDeck"), (12.55, 0.04, 10.65), (0, -0.005, 0), deck, root, bevel=0.18, seg=3)
    if with_inlay:
        for (w, d, x, z) in [(12.3, 0.018, 0, 5.22), (12.3, 0.018, 0, -5.22),
                              (0.018, 10.45, 6.17, 0), (0.018, 10.45, -6.17, 0)]:
            add_box(uniq(prefix + "GroundInlay"), (w, 0.014, d), (x, 0.016, z), accent, root, bevel=0.006, seg=1, smooth=False, weighted=False)
    rng = random.Random(515)
    mb_light = MeshBuilder(uniq(prefix + "PavingLight"), light, root, smooth=False)
    mb_warm = MeshBuilder(uniq(prefix + "PavingWarm"), warm, root, smooth=False)
    cols, rows = 11, 10
    for i in range(cols):
        x = -5.6 + i * 1.12
        for j in range(rows):
            z = -4.8 + j * 1.0667
            mb = mb_warm if ((i * 3 + j * 5 + (1 if i == 0 else 0)) % 7 == 0) else mb_light
            mb.add_box_solid((x, 0.0335, z), (1.045, 0.063, 0.985), yaw=rng.uniform(-0.012, 0.012), bevel=0.022)
    mb_light.build()
    mb_warm.build()
    # round inlay beneath the featured product (same anchor as qinyun's violin plinth)
    add_cyl(uniq(prefix + "PlazaDisc"), disc_radius, 0.05, (1.15, FLOOR + 0.018, 0.8), disc, root, vertices=56, bevel=0.02)
    add_cyl(uniq(prefix + "PlazaDiscTop"), disc_top_radius, 0.032, (1.15, FLOOR + 0.05, 0.8), disc_top, root, vertices=56, bevel=0.02)
    ring = [(1.15 + math.cos(TAU * i / 64) * (disc_radius - 0.09), FLOOR + 0.068, 0.8 + math.sin(TAU * i / 64) * (disc_radius - 0.09)) for i in range(64)]
    add_tube_obj(uniq(prefix + "PlazaRing"), ring, 0.032, accent, root, sides=7, closed=True)


def round_plinth(root, prefix, x=1.15, z=0.8, radius=1.17, base="StoneLight", top="CeramicWhite",
                 ring="BrassLine", ring_radius=None, studs=True):
    add_cyl(uniq(prefix + "Plinth0"), radius, 0.13, (x, FLOOR + 0.065, z), base, root, vertices=52, bevel=0.04)
    add_cyl(uniq(prefix + "Plinth1"), radius * 0.82, 0.09, (x, FLOOR + 0.175, z), top, root, vertices=52, bevel=0.035)
    rr = ring_radius if ring_radius is not None else radius * 0.85
    ringpts = [(x + math.cos(TAU * i / 64) * rr, FLOOR + 0.176, z + math.sin(TAU * i / 64) * rr) for i in range(64)]
    add_tube_obj(uniq(prefix + "PlinthRing"), ringpts, 0.035, ring, root, sides=7, closed=True)
    if studs:
        for i in range(14):
            a = TAU * i / 14
            add_sphere_obj(uniq(prefix + "PlinthStud"), 0.026, (x + math.cos(a) * (radius + 0.18), FLOOR + 0.075, z + math.sin(a) * (radius + 0.18)), "Brass", root, subdiv=1)
    return FLOOR + 0.22


def build_canopy(root, prefix, cx=3.55, cz=-1.15, w=2.25, d=1.8, roof_h=0.62,
                 base="StoneLight", post="WoodDark", back="PlasterWarm", slat="WoodWarm",
                 roof="SlateRoof", ridge="SlateDark", lantern=True, bench=True, bench_mat="WoodWarm"):
    """A timber work bay with a small curved roof, tiled roof and a back bench."""
    fy = FLOOR + 0.08
    add_box(uniq(prefix + "ShedBase"), (w + 0.25, 0.08, d + 0.25), (cx, FLOOR + 0.04, cz), base, root, bevel=0.045, seg=2)
    px_l, px_r = cx - w / 2 + 0.08, cx + w / 2 - 0.08
    pz_b, pz_f = cz - d / 2 + 0.08, cz + d / 2 - 0.08
    for px in (px_l, px_r):
        for pz in (pz_b, pz_f):
            add_box(uniq(prefix + "ShedPost"), (0.13, 1.95, 0.13), (px, fy + 0.975, pz), post, root, bevel=0.022, seg=2)
            add_box(uniq(prefix + "ShedPostBase"), (0.22, 0.10, 0.22), (px, fy + 0.05, pz), "StoneLight", root, bevel=0.03, seg=2)
    add_box(uniq(prefix + "ShedBack"), (w - 0.16, 0.85, 0.1), (cx, fy + 0.425, pz_b), back, root, bevel=0.025, seg=2)
    for k in range(4):
        add_box(uniq(prefix + "ShedBackSlat"), (w - 0.28, 0.14, 0.055), (cx, fy + 0.96 + k * 0.21, pz_b + 0.06), slat, root, bevel=0.018, seg=2)
    for px in (px_l, px_r):
        add_box(uniq(prefix + "ShedSideRail"), (0.08, 0.12, d - 0.2), (px, fy + 1.86, cz), post, root, bevel=0.018, seg=2)
    add_hip_roof(uniq(prefix + "ShedRoof"), w, d, roof_h, (cx, fy + 1.95, cz), root, mat=roof,
                 ridge_ratio=0.46, p=1.6, uplift=0.27, overhang=0.22, thickness=0.06,
                 yaw=0.0, ribs=True, rib_density=0.25, hip_ridges=True, ridge=True,
                 ridge_mat=ridge, nx=22, nz=16)
    bench_z = cz - 0.42
    if bench:
        add_box(uniq(prefix + "ShedBenchTop"), (w - 0.35, 0.12, 0.72), (cx, fy + 0.86, bench_z), bench_mat, root, bevel=0.035, seg=2)
        for lx in (cx - w / 2 + 0.36, cx + w / 2 - 0.36):
            for lz in (bench_z - 0.25, bench_z + 0.25):
                add_box(uniq(prefix + "ShedBenchLeg"), (0.12, 0.8, 0.12), (lx, fy + 0.42, lz), post, root, bevel=0.02, seg=2)
        add_box(uniq(prefix + "ShedBenchLower"), (w - 0.55, 0.06, 0.52), (cx, fy + 0.25, bench_z), bench_mat, root, bevel=0.02, seg=2)
    if lantern:
        add_lantern(root, px_l + 0.32, fy + 1.6, pz_f + 0.06, size=0.13, cord=0.08)
    return {"fy": fy, "cx": cx, "cz": cz, "px_l": px_l, "px_r": px_r, "pz_b": pz_b, "pz_f": pz_f,
            "bench_z": bench_z, "w": w, "d": d}


def build_hall(root, prefix, x0=0.2, z0=-2.2, w=4.35, d=2.25, floors=2, gh=1.35, uh=1.15,
               wall="Plaster", upper_wall=None, roof="SlateRoof", ridge_mat="SlateDark",
               post="WoodDark", beam="WoodDark", glow="WindowWarm", roof_h=1.28,
               balcony=True, front_bay=(-0.8, 1.3), upper_windows=True, side_windows=True,
               eave_brackets=True, finial="Gold", window_frame="WoodDark", steps=True):
    """Open-front shop/hall used as the back centrepiece.

    floors=1 gives a single tall hall; floors=2 adds the white upper storey and
    (optionally) a timber balcony. Materials can be swapped for brick, academy red
    or tea-house white. The interior glow wall is generic; each district script
    decorates it with its own local objects.
    """
    upper_wall = upper_wall or wall
    front_z, back_z = z0 + d / 2, z0 - d / 2
    left, right = x0 - w / 2, x0 + w / 2
    bx = (front_bay[0] + front_bay[1]) / 2
    by = FLOOR + 0.22
    upper_base = by + gh
    top = upper_base + (uh if floors >= 2 else 0.0)

    add_box(uniq(prefix + "HallPlinth"), (w + 0.64, 0.22, d + 0.64), (x0, FLOOR + 0.11, z0), "StoneLight", root, bevel=0.055, seg=3)
    if steps:
        for i, (step_h, zoff, ww) in enumerate([(0.115, 0.25, 2.25), (0.08, 0.44, 2.42), (0.045, 0.62, 2.6)]):
            add_box(uniq(prefix + "HallStep"), (ww, step_h, 0.25), (bx, FLOOR + step_h / 2, front_z + zoff), "StoneLight", root, bevel=0.03, seg=2)
    add_box(uniq(prefix + "HallThreshold"), (2.2, 0.06, 0.32), (bx, by + 0.02, front_z + 0.12), "CeramicWhite", root, bevel=0.025, seg=2)

    add_box(uniq(prefix + "HallBack"), (w, gh, 0.16), (x0, by + gh / 2, back_z + 0.08), wall, root, bevel=0.03, seg=2)
    add_box(uniq(prefix + "HallSideL"), (0.16, gh, d), (left + 0.08, by + gh / 2, z0), wall, root, bevel=0.03, seg=2)
    add_box(uniq(prefix + "HallSideR"), (0.16, gh, d), (right - 0.08, by + gh / 2, z0), wall, root, bevel=0.03, seg=2)
    bay_l, bay_r = front_bay
    lp_w, rp_w = bay_l - left, right - bay_r
    add_box(uniq(prefix + "HallPierL"), (lp_w, gh, 0.18), (left + lp_w / 2, by + gh / 2, front_z - 0.09), wall, root, bevel=0.03, seg=2)
    add_box(uniq(prefix + "HallPierR"), (rp_w, gh, 0.18), (right - rp_w / 2, by + gh / 2, front_z - 0.09), wall, root, bevel=0.03, seg=2)
    if lp_w > 0.55:
        window_front(root, prefix + "PierWinL", left + lp_w / 2, by + gh * 0.61, front_z, min(0.54, lp_w - 0.25), 0.7, cols=2, rows=2, frame=window_frame)
    if rp_w > 0.55:
        window_front(root, prefix + "PierWinR", right - rp_w / 2, by + gh * 0.61, front_z, min(0.5, rp_w - 0.25), 0.7, cols=2, rows=2, frame=window_frame)

    _beam(prefix + "GFBaseBeam", (w + 0.08, 0.16, 0.2), (x0, by + 0.11, front_z + 0.01), root, beam)
    for px in (bay_l, bx, bay_r):
        add_box(uniq(prefix + "ShopPost"), (0.14, gh + 0.06, 0.15), (px, by + (gh + 0.06) / 2, front_z - 0.01), post, root, bevel=0.022, seg=2)
    add_box(uniq(prefix + "BayLintel"), (bay_r - bay_l + 0.42, 0.17, 0.22), (bx, by + gh - 0.06, front_z - 0.01), beam, root, bevel=0.025, seg=2)
    add_box(uniq(prefix + "BayInnerBeam"), (bay_r - bay_l, 0.12, 0.12), (bx, by + 0.1, front_z - 0.05), beam, root, bevel=0.018, seg=2)
    if eave_brackets:
        for px in (bay_l, bay_r):
            for s in (-1, 1):
                add_box(uniq(prefix + "Corbel"), (0.1, 0.14, 0.32), (px + s * 0.16, by + gh - 0.18, front_z + 0.02), post, root, bevel=0.018, seg=2)

    add_box(uniq(prefix + "HallFloor"), (w - 0.34, 0.05, d - 0.2), (x0, by + 0.035, z0 - 0.02), "WoodWarm", root, bevel=0.02, seg=2)
    glow_z = back_z + 0.23
    add_box(uniq(prefix + "GlowWall"), (w - 0.9, 1.0, 0.06), (x0, by + 0.63, glow_z), glow, root, bevel=0.025, seg=2)
    for px in (x0 - 1.62, x0 - 0.55, x0 + 0.55, x0 + 1.62):
        if abs(px - x0) < w / 2 - 0.2:
            add_box(uniq(prefix + "GlowFrame"), (0.1, 1.03, 0.1), (px, by + 0.63, glow_z + 0.02), beam, root, bevel=0.016, seg=2)
    add_box(uniq(prefix + "GlowTop"), (min(3.35, w - 0.8), 0.1, 0.12), (x0, by + 1.15, glow_z + 0.02), beam, root, bevel=0.02, seg=2)
    for sy in (by + 0.36, by + 0.94):
        add_box(uniq(prefix + "HallShelf"), (min(2.8, w - 1.3), 0.07, 0.34), (x0, sy, glow_z + 0.28), "WoodWarm", root, bevel=0.02, seg=2)
    add_box(uniq(prefix + "HallBenchTop"), (min(2.7, w - 1.4), 0.11, 0.62), (x0, by + 0.56, back_z + 0.68), "WoodWarm", root, bevel=0.03, seg=2)
    for (lx, lz) in ((x0 - 1.15, back_z + 0.42), (x0 + 1.15, back_z + 0.42), (x0 - 1.15, back_z + 0.93), (x0 + 1.15, back_z + 0.93)):
        if abs(lx - x0) < w / 2 - 0.2:
            add_box(uniq(prefix + "HallBenchLeg"), (0.12, 0.52, 0.12), (lx, by + 0.26, lz), beam, root, bevel=0.018, seg=2)
    # two ceiling lamps inside the glow
    for lx in (x0 - w * 0.23, x0 + w * 0.23):
        add_cyl(uniq(prefix + "HallLampCord"), 0.012, 0.24, (lx, by + gh - 0.16, z0 + 0.05), beam, root, vertices=6, bevel=0.0, smooth=False)
        add_sphere_obj(uniq(prefix + "HallLamp"), 0.085, (lx, by + gh - 0.34, z0 + 0.05), "LampGlow", root, scale=(1, 1.12, 1), subdiv=2)
        add_cyl(uniq(prefix + "HallLampCap"), 0.06, 0.04, (lx, by + gh - 0.23, z0 + 0.05), "Brass", root, vertices=12, bevel=0.01)

    if floors >= 2:
        add_box(uniq(prefix + "HallUpper"), (w, uh, d), (x0, upper_base + uh / 2, z0), upper_wall, root, bevel=0.035, seg=2)
        _beam(prefix + "UpperBase", (w + 0.1, 0.14, 0.18), (x0, upper_base + 0.07, front_z + 0.02), root, beam)
        _beam(prefix + "UpperTop", (w + 0.14, 0.13, 0.20), (x0, top - 0.08, front_z + 0.02), root, beam)
        _beam(prefix + "UpperSideBeam", (0.18, 0.13, d + 0.08), (right + 0.02, upper_base + 0.07, z0), root, beam)
        _beam(prefix + "UpperSideTop", (0.18, 0.13, d + 0.08), (right + 0.02, top - 0.08, z0), root, beam)
        if upper_windows:
            window_front(root, prefix + "UpperWinL", x0 - 0.75, upper_base + uh * 0.56, front_z, 0.82, 0.6, cols=3, rows=2, frame=window_frame)
            window_front(root, prefix + "UpperWinR", x0 + 0.96, upper_base + uh * 0.56, front_z, 0.82, 0.6, cols=3, rows=2, frame=window_frame)
        if side_windows:
            window_side(root, prefix + "SideWinA", right, upper_base + uh * 0.56, z0 - 0.35, 0.5, 0.55, cols=2, rows=2, frame=window_frame)
            window_side(root, prefix + "SideWinB", right, upper_base + uh * 0.56, z0 + 0.58, 0.48, 0.55, cols=2, rows=2, frame=window_frame)
        if balcony:
            add_box(uniq(prefix + "BalconyDeck"), (w + 0.26, 0.09, 0.58), (x0, upper_base + 0.045, front_z + 0.29), "WoodWarm", root, bevel=0.03, seg=2)
            add_box(uniq(prefix + "BalconyEdge"), (w + 0.3, 0.12, 0.1), (x0, upper_base + 0.045, front_z + 0.59), beam, root, bevel=0.02, seg=2)
            for px in (left - 0.06, bx, right + 0.06):
                add_box(uniq(prefix + "BalconyPost"), (0.12, 0.62, 0.12), (px, upper_base + 0.38, front_z + 0.57), beam, root, bevel=0.02, seg=2)
            add_box(uniq(prefix + "BalconyRailTop"), (w + 0.35, 0.095, 0.11), (x0, upper_base + 0.69, front_z + 0.57), beam, root, bevel=0.022, seg=2)
            add_box(uniq(prefix + "BalconyRailBottom"), (w + 0.1, 0.07, 0.08), (x0, upper_base + 0.11, front_z + 0.57), beam, root, bevel=0.018, seg=2)
            n_bal = 17
            for i in range(n_bal):
                px = left + 0.12 + (w - 0.24) * i / (n_bal - 1)
                add_box(uniq(prefix + "BalconyBaluster"), (0.038, 0.53, 0.038), (px, upper_base + 0.4, front_z + 0.57), "WoodWarm", root, bevel=0.012, seg=1, smooth=False, weighted=False)
            for px in (left + 0.35, bx, right - 0.35):
                add_box(uniq(prefix + "BalconyBracket"), (0.13, 0.26, 0.34), (px, upper_base - 0.14, front_z + 0.16), beam, root, bevel=0.02, seg=2)
    else:
        _beam(prefix + "HallTopBeam", (w + 0.14, 0.16, 0.2), (x0, upper_base - 0.04, front_z + 0.02), root, beam)

    add_hip_roof(uniq(prefix + "HallRoof"), w, d, roof_h, (x0, top, z0), root, mat=roof,
                 ridge_ratio=0.56, p=1.65, uplift=0.43, overhang=0.36, thickness=0.075,
                 yaw=0.0, ribs=True, rib_density=0.23, hip_ridges=True, ridge=True,
                 ridge_mat=ridge_mat, finial=finial, nx=30, nz=22)
    if eave_brackets:
        for i in range(9):
            px = left + 0.2 + (w - 0.4) * i / 8
            add_box(uniq(prefix + "EaveBracket"), (0.16, 0.12, 0.36), (px, top + 0.1, front_z + 0.3), post, root, bevel=0.02, seg=2)
    return {"x0": x0, "z0": z0, "w": w, "d": d, "front_z": front_z, "back_z": back_z, "by": by,
            "gh": gh, "top": top, "upper_base": upper_base, "glow_z": glow_z, "bx": bx, "left": left, "right": right}


def perimeter_walls(root, prefix, mat="Plaster", back_z=-4.55, side_x=6.0, height=2.65,
                    width=12.0, depth=9.2, back=True, sides=True, cap=True, side_height=None):
    if side_height is None:
        side_height = height
    if back:
        make_wall(root, prefix + "BackWall", 0, back_z, width, 0.26, height, mat=mat, cap=cap)
    if sides:
        make_wall(root, prefix + "SideWallL", -side_x, 0.2, 0.26, depth, side_height, mat=mat, cap=cap)
        make_wall(root, prefix + "SideWallR", side_x, 0.2, 0.26, depth, side_height, mat=mat, cap=cap)


def cast_shadow_floor(root, prefix, radius=1.4, color="BrassLine"):
    ring = [(1.15 + math.cos(TAU * i / 64) * radius, FLOOR + 0.07, 0.8 + math.sin(TAU * i / 64) * radius) for i in range(64)]
    add_tube_obj(uniq(prefix + "FloorRing"), ring, 0.025, color, root, sides=6, closed=True)


# ---------------------------------------------------------------------------
# Joining / export
# ---------------------------------------------------------------------------
def collect_meshes(o, out):
    for c in o.children:
        if c.type == "MESH":
            out.append(c)
        collect_meshes(c, out)


def remove_empty_children(o, keep=()):
    for c in list(o.children):
        if c.type == "EMPTY" and c.name not in keep:
            remove_empty_children(c)
            if not c.children:
                bpy.data.objects.remove(c, do_unlink=True)


def join_static(root, set_name, base_name=None):
    meshes = []
    collect_meshes(root, meshes)
    static = [o for o in meshes if not o.name.startswith("Water_")]
    total = len(meshes)
    log(f"static meshes before join: {len(static)}; total meshes {total}")
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in static:
        o.select_set(True)
    active = bpy.data.objects.get(base_name) if base_name else None
    if active is None or active not in static:
        active = static[0]
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    active.name = set_name
    active.data.name = set_name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    remove_empty_children(root)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    active.select_set(True)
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
    os.makedirs(os.path.dirname(path), exist_ok=True)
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


def finish(root, prefix, root_name, set_name, glb_name, blend_name, started=None):
    join_static(root, set_name, base_name=prefix + "GroundBase")
    log("joined static", started)
    glb = os.path.join(ROOT, "src", "assets", glb_name)
    export_glb(root, glb)
    size = os.path.getsize(glb)
    log(f"exported {glb} ({size / 1024:.0f} KB)", started)
    blend = os.path.join(BL, blend_name)
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    log(f"saved {blend}", started)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    log(f"objects={len(bpy.data.objects)} meshes={len(meshes)} tris≈{tris}", started)
    log("DONE", started)
