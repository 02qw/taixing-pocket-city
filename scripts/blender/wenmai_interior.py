"""
文脉巷「进入街区」内景 — 参考 docs/assets/interior/wenmai-board.png
白墙黛瓦书院、红柱小戏台、朱红幕布、杖头木偶与木偶工坊。
"""
import math
import os
import random
import sys
import time

ROOT = r"C:\\Users\\shee_\\OneDrive\\Desktop\\AdobeAI\\家乡文创和AI"
BL = os.path.join(ROOT, "scripts", "blender")
if BL not in sys.path:
    sys.path.insert(0, BL)

from interior_kit import (
    start_scene, log, new_group, build_ground, build_hall, build_canopy, round_plinth,
    scaled_tree, potted_plant, perimeter_walls, add_lantern, add_shrub, add_sphere_obj,
    add_cyl, add_box, add_tube_obj, add_hip_roof, add_curtain, uniq, FLOOR, TAU, finish,
    window_front, make_wall,
)

ROOT_NAME = "WenmaiInterior"
PREFIX = "Wm"
STARTED = time.time()


def puppet(root, x, y, z, scale=1.0, yaw=0.0):
    """A stylised rod puppet standing on a small round stage."""
    g = new_group(uniq(PREFIX + "Puppet"), root, loc=(x, y, z))
    g.rotation_euler = (0, 0, yaw)
    # robe: red outer skirt + cream inner panel
    add_cyl(uniq(PREFIX + "PuppetRobe"), 0.24 * scale, 0.64 * scale, (0, 0.32 * scale, 0), "PuppetRed", g, r_top=0.16 * scale, vertices=28, bevel=0.025)
    add_box(uniq(PREFIX + "PuppetPanel"), (0.17 * scale, 0.56 * scale, 0.035 * scale), (0, 0.34 * scale, 0.2 * scale), "PuppetCream", g, bevel=0.02, seg=2)
    add_box(uniq(PREFIX + "PuppetSash"), (0.34 * scale, 0.055 * scale, 0.32 * scale), (0, 0.51 * scale, 0.02 * scale), "PuppetBlue", g, bevel=0.02, seg=2)
    # shoulders & wide sleeves
    add_box(uniq(PREFIX + "PuppetShoulders"), (0.42 * scale, 0.12 * scale, 0.22 * scale), (0, 0.68 * scale, 0), "PuppetRed", g, bevel=0.05, seg=2)
    for side in (-1, 1):
        add_tube_obj(uniq(PREFIX + "PuppetSleeve"), [(side * 0.18 * scale, 0.66 * scale, 0), (side * 0.38 * scale, 0.53 * scale, 0.03 * scale), (side * 0.47 * scale, 0.32 * scale, 0.1 * scale)], 0.09 * scale, "PuppetCream", g, sides=10)
        add_sphere_obj(uniq(PREFIX + "PuppetHand"), 0.065 * scale, (side * 0.48 * scale, 0.29 * scale, 0.11 * scale), "PuppetSkin", g, subdiv=2)
        # sleeve cuff
        add_cyl(uniq(PREFIX + "PuppetCuff"), 0.085 * scale, 0.045 * scale, (side * 0.45 * scale, 0.34 * scale, 0.095 * scale), "PuppetRed", g, vertices=18, bevel=0.012)
    # neck, head, hair & bun
    add_cyl(uniq(PREFIX + "PuppetNeck"), 0.065 * scale, 0.11 * scale, (0, 0.78 * scale, 0), "PuppetSkin", g, vertices=18, bevel=0.015)
    add_sphere_obj(uniq(PREFIX + "PuppetHead"), 0.215 * scale, (0, 0.94 * scale, 0.01 * scale), "PuppetSkin", g, scale=(0.92, 1.0, 0.9), subdiv=3)
    # black hair cap, side locks and a high bun with gold pin
    add_sphere_obj(uniq(PREFIX + "PuppetHair"), 0.225 * scale, (0, 1.02 * scale, -0.02 * scale), "InkDark", g, scale=(0.96, 0.72, 0.92), subdiv=3)
    for side in (-1, 1):
        add_sphere_obj(uniq(PREFIX + "PuppetHairLock"), 0.075 * scale, (side * 0.18 * scale, 0.9 * scale, -0.02 * scale), "InkDark", g, scale=(0.55, 1.35, 0.6), subdiv=2)
    add_sphere_obj(uniq(PREFIX + "PuppetBun"), 0.085 * scale, (0, 1.2 * scale, -0.06 * scale), "InkDark", g, subdiv=2)
    add_tube_obj(uniq(PREFIX + "PuppetHairPin"), [(-0.14 * scale, 1.23 * scale, -0.06 * scale), (0.14 * scale, 1.23 * scale, -0.06 * scale)], 0.016 * scale, "Gold", g, sides=6)
    # simple painted face
    for side in (-1, 1):
        add_sphere_obj(uniq(PREFIX + "PuppetEye"), 0.022 * scale, (side * 0.075 * scale, 0.98 * scale, 0.19 * scale), "InkDark", g, subdiv=1)
        add_sphere_obj(uniq(PREFIX + "PuppetBrow"), 0.03 * scale, (side * 0.078 * scale, 1.035 * scale, 0.18 * scale), "InkDark", g, scale=(1.0, 0.22, 0.5), subdiv=1)
    add_sphere_obj(uniq(PREFIX + "PuppetMouth"), 0.025 * scale, (0, 0.875 * scale, 0.195 * scale), "RedLacquer", g, scale=(1.5, 0.45, 0.5), subdiv=1)
    # headdress ornaments
    for side in (-1, 1):
        add_sphere_obj(uniq(PREFIX + "PuppetOrnament"), 0.042 * scale, (side * 0.12 * scale, 1.18 * scale, 0.06 * scale), "Gold", g, subdiv=1)
    # control rods: central rod + two hand rods running down to the stage
    add_cyl(uniq(PREFIX + "PuppetRodCenter"), 0.018 * scale, 0.84 * scale, (0, 0.05 * scale, -0.04), "InkDark", g, vertices=8, bevel=0.003)
    for side in (-1, 1):
        add_cyl(uniq(PREFIX + "PuppetRodHand"), 0.014 * scale, 0.6 * scale, (side * 0.45 * scale, 0.14 * scale, 0.08), "InkDark", g, vertices=8, bevel=0.003)
    return g


def build_puppet_stage(root, top):
    px, pz = 1.15, 0.80
    stage_y = top + 0.065
    add_cyl(uniq(PREFIX + "PuppetStage"), 0.63, 0.13, (px, stage_y, pz), "RedLacquer", root, vertices=40, bevel=0.035)
    add_cyl(uniq(PREFIX + "PuppetStageTop"), 0.59, 0.045, (px, stage_y + 0.085, pz), "WoodDark", root, vertices=40, bevel=0.02)
    ring = [(px + math.cos(TAU * i / 48) * 0.61, stage_y + 0.06, pz + math.sin(TAU * i / 48) * 0.61) for i in range(48)]
    add_tube_obj(uniq(PREFIX + "PuppetStageRing"), ring, 0.03, "Gold", root, sides=8, closed=True)
    puppet(root, px, stage_y + 0.105, pz, scale=1.0, yaw=0.18)
    # wooden puppet crate and coloured thread reels beside the stage
    add_box(uniq(PREFIX + "PuppetCrate"), (0.36, 0.22, 0.28), (px + 0.86, FLOOR + 0.39, pz + 0.35), "WoodWarm", root, bevel=0.025, seg=2, yaw=0.22)
    for i, (dx, dz, cm) in enumerate(((-0.36, -0.32, "PuppetRed"), (0.28, 0.18, "PuppetBlue"), (-0.08, 0.36, "PuppetCream"))):
        add_cyl(uniq(PREFIX + "ThreadReel"), 0.075, 0.14, (px + dx + 0.28, FLOOR + 0.36, pz + dz), cm, root, vertices=18, bevel=0.02)


def build_workshop(root):
    bay = build_canopy(root, PREFIX, cx=3.55, cz=-1.15, w=2.25, d=1.8, roof_h=0.62)
    fy, cx, bench_z = bay["fy"], bay["cx"], bay["bench_z"]
    # three carved puppet heads waiting on the bench
    for i, (dx, dz, yaw) in enumerate(((-0.75, 0.1, 0.2), (-0.38, -0.08, -0.3), (0.02, 0.13, 0.45))):
        hx, hz = cx + dx, bench_z + dz
        add_sphere_obj(uniq(PREFIX + "WorkHead"), 0.145, (hx, fy + 0.99, hz), "PuppetSkin", root, scale=(0.9, 1.0, 0.92), subdiv=2)
        add_sphere_obj(uniq(PREFIX + "WorkHair"), 0.155, (hx, fy + 1.055, hz - 0.01), "InkDark", root, scale=(0.95, 0.65, 0.92), subdiv=2)
        add_cyl(uniq(PREFIX + "WorkNeckBase"), 0.045, 0.1, (hx, fy + 0.9, hz), "PuppetSkin", root, vertices=14, bevel=0.012)
    # paint dishes, carving tools, fabric bolts
    for i, cm in enumerate(("PuppetRed", "PuppetBlue", "PuppetPink", "FlowerGold")):
        add_cyl(uniq(PREFIX + "PaintDish"), 0.1, 0.035, (cx + 0.28 + i * 0.16, fy + 0.94, bench_z + 0.24 + (i % 2) * 0.06), "PorcelainWhite", root, vertices=20, bevel=0.012)
        add_sphere_obj(uniq(PREFIX + "Paint"), 0.075, (cx + 0.28 + i * 0.16, fy + 0.96, bench_z + 0.24 + (i % 2) * 0.06), cm, root, scale=(1, 0.2, 1), subdiv=1)
    for i in range(4):
        add_cyl(uniq(PREFIX + "CarvingTool"), 0.018, 0.34, (cx - 0.8 + i * 0.09, fy + 0.99, bench_z + 0.32), "WoodDark", root, vertices=8, bevel=0.004, rot_blender=(0.4, 0, 0.2 + i * 0.08))
    for i, cm in enumerate(("PuppetRed", "PuppetCream", "PuppetBlue")):
        add_cyl(uniq(PREFIX + "FabricRoll"), 0.12, 0.62, (cx + 0.72, fy + 1.0, bench_z - 0.16 + i * 0.14), cm, root, vertices=22, bevel=0.025, rot_blender=(0, math.pi / 2, 0))
    # hanging puppet bodies and arms under the eave
    add_tube_obj(uniq(PREFIX + "PuppetHangingLine"), [(bay["px_l"] + 0.22, fy + 1.6, bay["cz"] - 0.32), (bay["px_r"] - 0.2, fy + 1.6, bay["cz"] - 0.32)], 0.015, "WoodDark", root, sides=6)
    for i in range(3):
        hx = bay["px_l"] + 0.45 + i * 0.5
        add_sphere_obj(uniq(PREFIX + "HangingPuppetHead"), 0.11, (hx, fy + 1.43, bay["cz"] - 0.3), "PuppetSkin", root, subdiv=2)
        add_cyl(uniq(PREFIX + "HangingPuppetBody"), 0.085, 0.28, (hx, fy + 1.23, bay["cz"] - 0.3), ("PuppetRed", "PuppetBlue", "PuppetCream")[i], root, vertices=16, bevel=0.02)
    # wood blocks and string spools
    for i in range(3):
        add_cyl(uniq(PREFIX + "Spool"), 0.075, 0.14, (cx - 0.12 + i * 0.18, fy + 0.22, bay["cz"] + 0.62), "WoodLight", root, vertices=16, bevel=0.02, rot_blender=(math.pi / 2, 0, 0))
    return bay


def build_hall_interior(root, hall):
    by, x0, z0, glow_z = hall["by"], hall["x0"], hall["z0"], hall["glow_z"]
    # scroll racks and books on the glowing wall
    for i in range(5):
        sx = x0 - 1.2 + i * 0.55
        add_cyl(uniq(PREFIX + "Scroll"), 0.05, 0.72, (sx, by + 1.2, glow_z + 0.28), "CreamFabric" if i % 2 else "RiceGold", root, vertices=14, bevel=0.02)
        add_cyl(uniq(PREFIX + "ScrollEnd"), 0.06, 0.06, (sx, by + 1.57, glow_z + 0.28), "WoodDark", root, vertices=14, bevel=0.012)
    for i in range(3):
        add_box(uniq(PREFIX + "BookStack"), (0.34, 0.055, 0.24), (x0 - 0.45 + i * 0.42, by + 0.66 + i * 0.025, z0 - 0.82), "CreamFabric" if i % 2 else "BlueCeramic", root, bevel=0.015, seg=2, yaw=0.1 * i)
    for lx in (x0 - 0.65, x0 + 0.82):
        add_lantern(root, lx, hall["top"] - 0.05, hall["front_z"] + 0.36, size=0.16, cord=0.22)
    # red doors panels inside the open bay piers
    for px in (hall["left"] + 0.55, hall["right"] - 0.55):
        add_box(uniq(PREFIX + "RedDoorPanel"), (0.55, 1.25, 0.06), (px, by + 0.75, hall["front_z"] - 0.15), "RedLacquer", root, bevel=0.025, seg=2)


def build_stage(root):
    cx, cz = -2.95, -0.8
    w, d = 2.25, 2.0
    base_y = FLOOR + 0.15
    add_box(uniq(PREFIX + "StageBase"), (w + 0.2, 0.34, d + 0.2), (cx, base_y + 0.17, cz), "StoneLight", root, bevel=0.04, seg=2)
    add_box(uniq(PREFIX + "StageFloor"), (w, 0.095, d), (cx, base_y + 0.38, cz), "WoodWarm", root, bevel=0.025, seg=2)
    add_box(uniq(PREFIX + "StageFrontTrim"), (w + 0.02, 0.1, 0.09), (cx, base_y + 0.36, cz + d / 2), "RedLacquer", root, bevel=0.02, seg=2)
    fy = base_y + 0.43
    # red columns
    for px in (cx - w / 2 + 0.12, cx + w / 2 - 0.12):
        for pz in (cz - d / 2 + 0.12, cz + d / 2 - 0.12):
            add_cyl(uniq(PREFIX + "StageColumn"), 0.1, 2.18, (px, fy + 1.09, pz), "RedLacquer", root, vertices=20, bevel=0.025)
            add_box(uniq(PREFIX + "StageColumnBase"), (0.28, 0.09, 0.28), (px, fy + 0.03, pz), "StoneLight", root, bevel=0.025, seg=2)
            add_box(uniq(PREFIX + "StageColumnCap"), (0.28, 0.09, 0.28), (px, fy + 2.15, pz), "Gold", root, bevel=0.025, seg=2)
    # beams
    for pz in (cz - d / 2 + 0.12, cz + d / 2 - 0.12):
        add_box(uniq(PREFIX + "StageBeam"), (w + 0.06, 0.15, 0.16), (cx, fy + 2.12, pz), "WoodDark", root, bevel=0.025, seg=2)
    add_box(uniq(PREFIX + "StageRoof"), (w + 0.32, 0.075, d + 0.32), (cx, fy + 2.24, cz), "SlateRoof", root, bevel=0.035, seg=2)
    add_hip_roof(uniq(PREFIX + "StageHipRoof"), w, d, 0.62, (cx, fy + 2.2, cz), root, mat="SlateRoof", ridge_ratio=0.46, p=1.65, uplift=0.28, overhang=0.25, thickness=0.06, ribs=True, rib_density=0.25, hip_ridges=True, ridge=True, ridge_mat="SlateDark", finial="Gold", nx=22, nz=16)
    # back curtain + two side curtains
    add_curtain(root, PREFIX + "StageBackCurtain", cx, fy + 0.06, cz - d / 2 + 0.26, w - 0.35, 2.02, folds=5, amp=0.06, mat="RedCurtain")
    for side in (-1, 1):
        add_curtain(root, PREFIX + "StageSideCurtain", cx + side * (w / 2 - 0.26), fy + 0.15, cz, d - 0.55, 1.78, folds=3, amp=0.05, mat="RedCurtain", yaw=side * math.pi / 2)
    # warm lanterns at the front corners of the stage
    for px in (cx - w / 2 + 0.15, cx + w / 2 - 0.15):
        add_lantern(root, px, fy + 1.85, cz + d / 2 - 0.06, size=0.14, cord=0.22)
    # flower drum and lotus stick on the stage
    add_cyl(uniq(PREFIX + "FlowerDrum"), 0.23, 0.24, (cx - 0.42, fy + 0.44, cz + 0.2), "RedLacquer", root, vertices=28, bevel=0.03, rot_blender=(math.pi / 2, 0, 0))
    add_cyl(uniq(PREFIX + "DrumHead"), 0.21, 0.025, (cx - 0.42, fy + 0.44, cz + 0.34), "CreamFabric", root, vertices=28, bevel=0.01, rot_blender=(math.pi / 2, 0, 0))
    add_cyl(uniq(PREFIX + "LotusStick"), 0.025, 0.82, (cx + 0.4, fy + 0.48, cz + 0.24), "WoodWarm", root, vertices=10, bevel=0.008, rot_blender=(0, math.pi / 2, 0.2))
    for i in range(2):
        add_sphere_obj(uniq(PREFIX + "StickLantern"), 0.075, (cx + 0.2 + i * 0.25, fy + 0.47, cz + 0.32), "LanternWarm", root, subdiv=2)
    # two benches in front
    for i, bz in enumerate((cz + d / 2 + 0.52, cz + d / 2 + 0.92)):
        add_box(uniq(PREFIX + "StageBench"), (1.25, 0.1, 0.28), (cx + 0.1, FLOOR + 0.34, bz), "WoodWarm", root, bevel=0.025, seg=2)
        for lx in (cx - 0.4, cx + 0.6):
            add_box(uniq(PREFIX + "StageBenchLeg"), (0.09, 0.34, 0.24), (lx, FLOOR + 0.17, bz), "WoodDark", root, bevel=0.018, seg=2)


def bamboo_cluster(root, x, z, scale=1.0, seed=1):
    rng = random.Random(seed)
    for i in range(4):
        px = x + rng.uniform(-0.22, 0.22)
        pz = z + rng.uniform(-0.2, 0.2)
        h = 2.4 * scale * rng.uniform(0.8, 1.1)
        add_cyl(uniq(PREFIX + "BambooStalk"), 0.035, h, (px, FLOOR + h / 2, pz), "Bamboo" if i % 2 else "TeaGreen", root, vertices=10, bevel=0.008)
        for k in range(2):
            a = rng.uniform(0, TAU)
            add_sphere_obj(uniq(PREFIX + "BambooLeaves"), 0.26, (px + math.cos(a) * 0.26, FLOOR + h * 0.7 + k * 0.3, pz + math.sin(a) * 0.26), "LeafSage", root, scale=(1.2, 0.3, 0.65), subdiv=1)


def main():
    start_scene()
    log("root created", STARTED)
    root = new_group(ROOT_NAME)
    build_ground(root, PREFIX, light="StoneLight", warm="Sandstone", base="CeramicBase", deck="StoneGray", disc="StoneGray", disc_top="CeramicTrim")
    log("ground", STARTED)
    hall = build_hall(root, PREFIX, x0=0.2, z0=-2.2, w=4.45, d=2.25, floors=1, gh=1.65, roof_h=1.28,
                      wall="Plaster", roof="SlateRoof", post="RedLacquer", beam="WoodDark",
                      glow="WindowWarm", balcony=False, front_bay=(-0.95, 1.35))
    build_hall_interior(root, hall)
    log("academy hall", STARTED)
    top = round_plinth(root, PREFIX, base="StoneLight", top="CeramicWhite")
    build_puppet_stage(root, top)
    log("puppet stage", STARTED)
    build_workshop(root)
    log("puppet workshop", STARTED)
    build_stage(root)
    log("flower-drum stage", STARTED)
    # bamboo and academy garden details
    bamboo_cluster(root, -4.75, -3.55, scale=1.0, seed=31)
    bamboo_cluster(root, 4.85, -3.45, scale=0.95, seed=32)
    bamboo_cluster(root, 4.75, 3.6, scale=0.82, seed=33)
    scaled_tree(root, PREFIX + "AcademyTree", -4.65, 3.65, "broadleaf", 1.0, 151, height=1.85, radius=0.9, density=0.64)
    for i, (px, pz, sz) in enumerate(((2.3, 2.55, 0.22), (3.1, 2.15, 0.18), (-0.7, 2.75, 0.19), (5.1, 1.35, 0.2))):
        potted_plant(root, PREFIX + "BonsaiPot", px, pz, size=sz, seed=160 + i, colors=("LeafGreen", "LeafSage"), flower=None)
    for i, (sx, sz, r) in enumerate(((4.85, 0.6, 0.2), (-4.9, 2.9, 0.22), (-0.45, -3.75, 0.16))):
        add_shrub(root, sx, sz, radius=r, seed=170 + i, base_y=FLOOR + 0.02, colors=("LeafSage", "LeafGreen"), height=0.85)
    # a few scrolls lying in the courtyard
    for i, (sx, sz, yaw) in enumerate(((2.55, 1.55, 0.4), (2.85, 1.75, -0.25), (-0.25, 2.05, 0.9))):
        add_cyl(uniq(PREFIX + "FloorScroll"), 0.07, 0.7, (sx, FLOOR + 0.09, sz), "CreamFabric" if i % 2 else "RiceGold", root, vertices=16, bevel=0.015, rot_blender=(math.pi / 2, 0, yaw))
        add_sphere_obj(uniq(PREFIX + "FloorScrollEnd"), 0.075, (sx + 0.05, FLOOR + 0.09, sz + 0.38), "WoodDark", root, subdiv=1)
    perimeter_walls(root, PREFIX, mat="Plaster", back_z=-4.55, side_x=6.0, height=2.65, width=12.0, depth=9.2, side_height=1.1)
    # lattice window motifs on the perimeter walls
    for i, wx in enumerate((-4.55, 4.55, 5.85)):
        if i == 2:
            continue
        window_front(root, PREFIX + "WallLattice", wx, FLOOR + 1.65, -4.4, 0.85, 0.85, cols=3, rows=3, glass="GlassCool", frame="WoodDark")
    add_lantern(root, -4.05, 2.15, -2.3, size=0.14, cord=0.14)
    finish(root, PREFIX, ROOT_NAME, "WenmaiInteriorSet", "wenmai-interior.glb", "wenmai-interior.blend", STARTED)


main()
