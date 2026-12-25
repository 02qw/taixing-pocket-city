"""
银杏里「进入街区」内景 — 参考 docs/assets/interior/yinxing-board.png
白墙灰瓦茶院、巨型古银杏、石砌浅池、银杏茶席与茶焙檐廊。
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
    scaled_tree, potted_plant, perimeter_walls, add_pond, add_flat_path, add_rock, add_rocks_ring,
    add_reeds, add_fallen_leaves, add_lantern, add_shrub, add_rock, add_sphere_obj, add_cyl,
    add_box, add_tube_obj, add_hip_roof, add_curtain, uniq, FLOOR, TAU, finish,
)

ROOT_NAME = "YinxingInterior"
PREFIX = "Yx"
STARTED = time.time()


def steam_discs(root, cx, y, cz):
    # tiny stylised steam puffs above the kettle; the engine adds living particles later
    for i, (dx, dy, dz, r) in enumerate(((0.0, 0.22, 0.0, 0.05), (0.04, 0.34, 0.01, 0.07), (-0.02, 0.47, 0.02, 0.085))):
        add_sphere_obj(uniq(PREFIX + "Steam"), r, (cx + dx, y + dy, cz + dz), "SteamWhite", root, scale=(1.0, 1.14, 1.0), subdiv=1)


def build_tea_table(root, top):
    px, pz = 1.15, 0.80
    # low round timber table on the stone plinth
    ty = top + 0.34
    add_cyl(uniq(PREFIX + "TeaTop"), 0.66, 0.075, (px, ty, pz), "WoodWarm", root, vertices=40, bevel=0.03)
    add_cyl(uniq(PREFIX + "TeaTopEdge"), 0.69, 0.035, (px, ty - 0.035, pz), "WoodDark", root, vertices=40, bevel=0.015)
    for i in range(4):
        a = TAU * i / 4 + 0.35
        lx, lz = px + math.cos(a) * 0.48, pz + math.sin(a) * 0.48
        add_box(uniq(PREFIX + "TeaLeg"), (0.075, ty - top, 0.075), (lx, top + (ty - top) / 2, lz), "WoodDark", root, bevel=0.014, seg=2)
    # brass kettle
    kx, kz = px + 0.12, pz - 0.08
    ky = ty + 0.21
    add_sphere_obj(uniq(PREFIX + "Kettle"), 0.18, (kx, ky, kz), "Brass", root, scale=(1.0, 0.88, 1.0), subdiv=3)
    add_cyl(uniq(PREFIX + "KettleLid"), 0.11, 0.035, (kx, ky + 0.155, kz), "Copper", root, vertices=22, bevel=0.012)
    add_sphere_obj(uniq(PREFIX + "KettleKnob"), 0.034, (kx, ky + 0.2, kz), "Brass", root, subdiv=2)
    add_tube_obj(uniq(PREFIX + "KettleSpout"), [(kx + 0.13, ky - 0.02, kz), (kx + 0.25, ky + 0.04, kz + 0.02), (kx + 0.34, ky + 0.12, kz + 0.05)], 0.028, "Brass", root, sides=8)
    handle = [(kx - 0.14, ky + 0.09, kz), (kx - 0.17, ky + 0.25, kz), (kx, ky + 0.32, kz), (kx + 0.17, ky + 0.25, kz), (kx + 0.14, ky + 0.09, kz)]
    add_tube_obj(uniq(PREFIX + "KettleHandle"), handle, 0.022, "Brass", root, sides=8)
    # two celadon cups and a tea caddy
    for i, (cx, cz) in enumerate(((px - 0.28, pz + 0.18), (px - 0.05, pz + 0.31))):
        add_cyl(uniq(PREFIX + "TeaCup"), 0.072, 0.10, (cx, ty + 0.09, cz), "Celadon" if i == 0 else "PorcelainWhite", root, r_top=0.086, vertices=24, bevel=0.02)
        add_cyl(uniq(PREFIX + "TeaCupTea"), 0.067, 0.008, (cx, ty + 0.142, cz), "TeaGreen", root, vertices=24, bevel=0.0)
    add_cyl(uniq(PREFIX + "TeaCaddy"), 0.115, 0.24, (px + 0.38, ty + 0.15, pz + 0.27), "Terracotta", root, vertices=22, bevel=0.025)
    add_cyl(uniq(PREFIX + "TeaCaddyLid"), 0.105, 0.035, (px + 0.38, ty + 0.29, pz + 0.27), "WoodWarm", root, vertices=22, bevel=0.012)
    # bamboo basket of white ginkgo nuts
    bx, bz = px - 0.52, pz + 0.38
    add_cyl(uniq(PREFIX + "NutBasket"), 0.21, 0.12, (bx, ty + 0.075, bz), "Bamboo", root, r_top=0.25, vertices=24, bevel=0.025)
    add_cyl(uniq(PREFIX + "NutBasketRim"), 0.255, 0.035, (bx, ty + 0.15, bz), "BambooDark", root, vertices=24, bevel=0.012)
    rng = random.Random(81)
    for i in range(16):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0.02, 0.19)
        add_sphere_obj(uniq(PREFIX + "GinkgoNut"), 0.035 + rng.uniform(-0.005, 0.006), (bx + math.cos(a) * rr, ty + 0.165 + rng.uniform(0, 0.035), bz + math.sin(a) * rr), "PorcelainWhite" if i % 3 else "RiceWhite", root, scale=(1, 0.88, 1), subdiv=1)
    steam_discs(root, kx, ky + 0.28, kz)


def build_tea_canopy(root):
    bay = build_canopy(root, PREFIX, cx=3.55, cz=-1.15)
    fy, cx, bench_z = bay["fy"], bay["cx"], bay["bench_z"]
    # brick stove + iron wok on the left of the workbench
    add_box(uniq(PREFIX + "StoveBase"), (0.65, 0.58, 0.52), (cx - 0.68, fy + 0.29, bench_z + 0.25), "BrickWarm", root, bevel=0.035, seg=2)
    add_cyl(uniq(PREFIX + "StoveMouth"), 0.13, 0.06, (cx - 0.68, fy + 0.27, bench_z + 0.52), "OvenGlow", root, vertices=20, bevel=0.02, rot_blender=(math.pi / 2, 0, 0))
    add_cyl(uniq(PREFIX + "Wok"), 0.31, 0.12, (cx - 0.68, fy + 0.63, bench_z + 0.25), "CoalDark", root, r_top=0.4, vertices=28, bevel=0.02)
    for i in range(5):
        add_sphere_obj(uniq(PREFIX + "TeaLeafPile"), 0.11, (cx - 0.85 + i * 0.85 / 4, fy + 0.69, bench_z + 0.25 + (i % 2) * 0.05), "TeaLeaf" if i % 2 else "TeaGreen", root, scale=(1.2, 0.35, 0.8), subdiv=1)
    # bamboo trays of leaves and paper-wrapped tea on the bench
    for i, (tx, tz, r) in enumerate(((cx + 0.25, bench_z, 0.26), (cx + 0.65, bench_z + 0.13, 0.22))):
        add_cyl(uniq(PREFIX + "LeafTray"), r, 0.045, (tx, fy + 0.94, tz), "Bamboo", root, vertices=24, bevel=0.02)
        add_cyl(uniq(PREFIX + "LeafTrayEdge"), r + 0.045, 0.045, (tx, fy + 0.955, tz), "BambooDark", root, vertices=24, bevel=0.012)
        for k in range(9):
            a = k * 2.1 + i
            add_sphere_obj(uniq(PREFIX + "LeafHeap"), 0.06, (tx + math.cos(a) * r * 0.42, fy + 0.985, tz + math.sin(a) * r * 0.35), "TeaLeaf" if k % 2 else "TeaGreen", root, scale=(1.1, 0.25, 0.75), subdiv=1)
    # paper-wrapped tea bricks & tea jars
    for i in range(3):
        add_box(uniq(PREFIX + "TeaPaper"), (0.27, 0.12, 0.18), (cx + 0.72, fy + 0.96 + i * 0.125, bench_z - 0.18), "CreamFabric" if i % 2 else "Sandstone", root, bevel=0.02, seg=2, yaw=0.12 * i)
    for i, jm in enumerate(("BlueCeramic", "Terracotta", "CeramicWhite")):
        jx = cx - 0.86 + i * 0.14
        add_cyl(uniq(PREFIX + "TeaJar"), 0.085, 0.24, (jx, fy + 0.98, bench_z - 0.22), jm, root, vertices=18, bevel=0.02)
        add_cyl(uniq(PREFIX + "TeaJarLid"), 0.075, 0.03, (jx, fy + 1.11, bench_z - 0.22), "WoodWarm", root, vertices=18, bevel=0.012)
    # bamboo basket and drying leaves hanging under the roof
    add_tube_obj(uniq(PREFIX + "DryingLine"), [(bay["px_l"] + 0.25, fy + 1.58, bay["cz"] - 0.38), (bay["px_r"] - 0.25, fy + 1.58, bay["cz"] - 0.38)], 0.015, "BambooDark", root, sides=6)
    for i in range(4):
        add_sphere_obj(uniq(PREFIX + "HangingLeaf"), 0.075, (bay["px_l"] + 0.44 + i * 0.37, fy + 1.49, bay["cz"] - 0.38), "TeaLeaf" if i % 2 else "TeaGreen", root, scale=(0.8, 1.4, 0.45), subdiv=1)
    # firewood and baskets
    for i in range(4):
        add_cyl(uniq(PREFIX + "Firewood"), 0.055, 0.75, (cx - 0.2, fy + 0.22 + (i % 2) * 0.1, bay["cz"] + 0.63), "Trunk", root, vertices=10, bevel=0.01, rot_blender=(0, 0, math.pi / 2))
    add_sphere_obj(uniq(PREFIX + "TeaGlow"), 0.1, (cx - 0.68, fy + 0.64, bench_z + 0.3), "FlameGlow", root, scale=(1.3, 0.7, 1.3), subdiv=1)
    return bay


def build_hall_interior(root, hall):
    by, x0, z0, w = hall["by"], hall["x0"], hall["z0"], hall["w"]
    glow_z = hall["glow_z"]
    # tea jars / caddies on the shelves of the glow wall
    for i in range(7):
        jx = x0 - 1.32 + i * 0.44
        add_cyl(uniq(PREFIX + "ShelfJar"), 0.085 + (i % 2) * 0.015, 0.23 + (i % 3) * 0.035, (jx, by + 1.08, glow_z + 0.3), ("BlueCeramic", "Terracotta", "CeramicWhite", "WoodWarm")[i % 4], root, vertices=18, bevel=0.02)
        add_cyl(uniq(PREFIX + "ShelfJarLid"), 0.07, 0.03, (jx, by + 1.21 + (i % 3) * 0.035, glow_z + 0.3), "WoodWarm", root, vertices=18, bevel=0.01)
    # paper-wrapped tea and small basket on the back bench
    for i in range(3):
        add_box(uniq(PREFIX + "HallTeaPackage"), (0.32, 0.12, 0.2), (x0 + 0.45, by + 0.66 + i * 0.12, z0 - 0.85), "CreamFabric" if i % 2 else "Sandstone", root, bevel=0.025, seg=2, yaw=0.1 * i)
    add_cyl(uniq(PREFIX + "HallNutBasket"), 0.19, 0.12, (x0 - 0.45, by + 0.68, z0 - 0.85), "Bamboo", root, vertices=22, bevel=0.02)
    for i in range(10):
        add_sphere_obj(uniq(PREFIX + "HallNut"), 0.034, (x0 - 0.57 + (i % 5) * 0.055, by + 0.75 + (i // 5) * 0.025, z0 - 0.9 + (i % 2) * 0.06), "PorcelainWhite", root, subdiv=1)
    # two glowing hanging lanterns at the open bay
    for lx in (x0 - 0.65, x0 + 0.8):
        add_lantern(root, lx, hall["top"] - 0.06, hall["front_z"] + 0.36, size=0.16, cord=0.22)


def build_pond_and_garden(root):
    add_pond(root, "Water_YinxingInterior", -2.85, 0.55, rx=1.95, rz=1.55, y=0.074, depth=0.04, rim_mat="StoneLight")
    # flat stones / rocks around the pond
    for i, (rx, rz, rs, rm) in enumerate(((-4.55, 1.3, 0.22, "StoneGray"), (-4.45, 0.2, 0.16, "StoneLight"), (-3.5, 2.05, 0.18, "StoneGray"), (-1.8, 1.95, 0.16, "StoneLight"), (-1.2, 1.1, 0.2, "StoneGray"), (-1.5, 0.2, 0.15, "StoneLight"))):
        add_rock(root, rx, rz, size=rs, seed=510 + i, base_y=FLOOR + 0.02, mat=rm, squash=0.6)
    # lily pads & floating ginkgo leaves
    for i, (px, pz, pr) in enumerate(((-3.2, 1.2, 0.17), (-2.45, 1.45, 0.13), (-2.1, 0.62, 0.15), (-3.35, 0.2, 0.14), (-2.7, 1.95, 0.1))):
        add_cyl(uniq(PREFIX + "LilyPad"), pr, 0.018, (px, 0.118, pz), "LeafSage" if i % 2 == 0 else "LeafGreen", root, vertices=20, bevel=0.04)
        if i in (1, 3):
            add_sphere_obj(uniq(PREFIX + "LilyFlower"), 0.06, (px + 0.03, 0.15, pz), "FlowerWhite", root, scale=(1, 0.7, 1), subdiv=2)
    for i in range(6):
        add_sphere_obj(uniq(PREFIX + "FloatLeaf"), 0.06, (-3.1 + i * 0.26, 0.105, 0.7 + ((i * 0.37) % 0.7)), "LeafGoldA" if i % 2 else "LeafGoldB", root, scale=(1.1, 0.1, 0.8), subdiv=1)
    add_reeds(root, -4.3, 1.8, height=0.5, count=6, seed=550, base_y=FLOOR + 0.02, spread=0.16)
    add_reeds(root, -1.55, 1.6, height=0.42, count=5, seed=551, base_y=FLOOR + 0.02, spread=0.14)
    # stepping stones from the pond toward the tea table
    for i in range(4):
        add_cyl(uniq(PREFIX + "StepStone"), 0.26 - i * 0.015, 0.045, (-0.55 - i * 0.42, FLOOR + 0.085, 1.22 - i * 0.15), "StoneLight", root, vertices=20, bevel=0.07)
    # small stone lantern at the pond edge
    add_cyl(uniq(PREFIX + "GardenLampBase"), 0.16, 0.3, (-4.45, FLOOR + 0.25, -0.55), "StoneGray", root, vertices=8, bevel=0.03)
    add_box(uniq(PREFIX + "GardenLampPost"), (0.1, 0.75, 0.1), (-4.45, FLOOR + 0.78, -0.55), "StoneGray", root, bevel=0.02, seg=2)
    add_box(uniq(PREFIX + "GardenLampHead"), (0.38, 0.38, 0.38), (-4.45, FLOOR + 1.35, -0.55), "StoneLight", root, bevel=0.06, seg=2)
    add_box(uniq(PREFIX + "GardenLampWindow"), (0.24, 0.24, 0.4), (-4.45, FLOOR + 1.35, -0.55), "LampGlow", root, bevel=0.02, seg=2)
    add_hip_roof(uniq(PREFIX + "GardenLampRoof"), 0.52, 0.52, 0.22, (-4.45, FLOOR + 1.57, -0.55), root, mat="SlateRoof", ridge_ratio=0.2, p=1.6, uplift=0.12, overhang=0.14, thickness=0.035, ribs=False, hip_ridges=False, ridge=False, nx=4, nz=4)


def main():
    start_scene()
    log("root created", STARTED)
    root = new_group(ROOT_NAME)
    build_ground(root, PREFIX, light="StoneLight", warm="Sandstone", disc="StoneGray", disc_top="CeramicTrim")
    log("ground", STARTED)
    hall = build_hall(root, PREFIX, x0=0.2, z0=-2.2, w=4.35, d=2.25, floors=1, gh=1.58, roof_h=1.28,
                      wall="Plaster", roof="SlateRoof", post="WoodDark", glow="WindowWarm",
                      balcony=False, front_bay=(-0.8, 1.32))
    log("tea hall", STARTED)
    build_hall_interior(root, hall)
    top = round_plinth(root, PREFIX, base="StoneLight", top="CeramicWhite")
    build_tea_table(root, top)
    log("tea table", STARTED)
    build_tea_canopy(root)
    log("tea canopy", STARTED)
    build_pond_and_garden(root)
    log("pond & garden", STARTED)
    # giant ginkgo left / smaller ones at the back corners
    scaled_tree(root, PREFIX + "OldGinkgo", -3.35, -1.22, "ginkgo", 1.58, 71, height=2.1, radius=1.05, density=0.7)
    scaled_tree(root, PREFIX + "GinkgoBackR", 4.75, -3.55, "ginkgo", 1.05, 72, height=1.85, radius=0.95, density=0.62)
    scaled_tree(root, PREFIX + "GinkgoBackL", -4.7, -3.45, "ginkgo", 0.9, 73, height=1.8, radius=0.9, density=0.58)
    for i, (px, pz, sz) in enumerate(((2.3, 2.6, 0.23), (3.1, 2.2, 0.19), (-0.95, 2.6, 0.2), (-4.6, 2.35, 0.24), (5.0, 1.4, 0.21))):
        potted_plant(root, PREFIX + "Pot", px, pz, size=sz, seed=80 + i, colors=("LeafGoldA", "LeafGoldB") if i % 2 else ("LeafGreen", "LeafSage"), flower="FlowerGold" if i % 2 else None)
    for i, (sx, sz, r) in enumerate(((4.7, 4.2, 0.28), (-4.8, 4.0, 0.25), (-0.35, -3.7, 0.18), (5.2, -0.2, 0.2))):
        add_shrub(root, sx, sz, radius=r, seed=90 + i, base_y=FLOOR + 0.02, colors=("LeafSage", "LeafGreen"), height=0.9)
    add_fallen_leaves(root, -1.4, 0.1, spread_x=3.4, spread_z=2.6, count=34, seed=120, base_y=FLOOR + 0.02)
    perimeter_walls(root, PREFIX, mat="Plaster", back_z=-4.55, side_x=6.0, height=2.7, width=12.0, depth=9.2, side_height=1.15)
    # moon gate motif on the back wall (framed round window, no boolean needed)
    add_cyl(uniq(PREFIX + "MoonGlass"), 0.9, 0.08, (-3.75, FLOOR + 1.45, -4.36), "GlassCool", root, vertices=48, bevel=0.02, rot_blender=(math.pi / 2, 0, 0))
    ring = [(-3.75 + math.cos(TAU * i / 48) * 0.95, FLOOR + 1.45 + math.sin(TAU * i / 48) * 0.95, -4.3) for i in range(48)]
    add_tube_obj(uniq(PREFIX + "MoonRing"), ring, 0.075, "Plaster", root, sides=10, closed=True)
    ring2 = [(-3.75 + math.cos(TAU * i / 48) * 1.05, FLOOR + 1.45 + math.sin(TAU * i / 48) * 1.05, -4.31) for i in range(48)]
    add_tube_obj(uniq(PREFIX + "MoonRingOuter"), ring2, 0.045, "SlateLight", root, sides=8, closed=True)
    add_box(uniq(PREFIX + "MoonCap"), (2.35, 0.16, 0.5), (-3.75, FLOOR + 2.5, -4.4), "SlateRoof", root, bevel=0.03, seg=2)
    # a warm garden lantern near the left path
    add_lantern(root, -4.15, 2.15, -2.4, size=0.14, cord=0.14)
    finish(root, PREFIX, ROOT_NAME, "YinxingInteriorSet", "yinxing-interior.glb", "yinxing-interior.blend", STARTED)


main()
