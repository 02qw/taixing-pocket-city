"""
黄桥镇「进入街区」内景 — 参考 docs/assets/interior/huangqiao-board.png
青砖黛瓦老铺、芝麻烧饼、砖炉与案板、青石小河道与单孔石拱桥。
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
    scaled_tree, potted_plant, perimeter_walls, add_pond, add_arch_bridge, add_lantern,
    add_shrub, add_rock, add_rock, add_sphere_obj, add_cyl, add_box, add_tube_obj,
    add_curtain, uniq, FLOOR, TAU, finish,
)

ROOT_NAME = "HuangqiaoInterior"
PREFIX = "Hq"
STARTED = time.time()


def steam_puffs(root, x, y, z, count=4):
    for i in range(count):
        add_sphere_obj(uniq(PREFIX + "Steam"), 0.05 + i * 0.014, (x + (i % 2) * 0.04, y + i * 0.11, z + (i % 3 - 1) * 0.03), "SteamWhite", root, scale=(1.0, 1.15, 1.0), subdiv=1)


def sesame_cake(root, x, y, z, radius=0.15, broken=False, yaw=0.0):
    add_cyl(uniq(PREFIX + "CakeBase"), radius, 0.07, (x, y, z), "PastryCrust", root, vertices=20, bevel=0.03, yaw=yaw)
    add_sphere_obj(uniq(PREFIX + "CakeTop"), radius * 0.98, (x, y + 0.04, z), "PastryGold", root, scale=(1.0, 0.35, 1.0), subdiv=2)
    rng = random.Random(int((x + z) * 93) & 0xFFFF)
    for i in range(9):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0.01, radius * 0.72)
        add_sphere_obj(uniq(PREFIX + "Sesame"), 0.016, (x + math.cos(a) * rr, y + 0.085, z + math.sin(a) * rr), "Sesame", root, scale=(1.2, 0.55, 0.85), subdiv=1)
    if broken:
        # a second half leaning open, exposing three flaky layers
        add_cyl(uniq(PREFIX + "CakeHalf"), radius * 0.92, 0.045, (x + radius * 0.72, y + 0.055, z + 0.02), "PastryCrust", root, vertices=20, bevel=0.025, yaw=yaw + 0.25)
        for k in range(3):
            add_cyl(uniq(PREFIX + "CakeLayer"), radius * (0.9 - k * 0.08), 0.012, (x - radius * 0.46, y - 0.07 - k * 0.022, z + 0.03 + k * 0.016), "PastryCrust" if k != 1 else "PastryGold", root, vertices=20, bevel=0.008, yaw=yaw)


def build_product_table(root, top):
    px, pz = 1.15, 0.80
    ty = top + 0.58
    add_cyl(uniq(PREFIX + "TableTop"), 0.68, 0.085, (px, ty, pz), "WoodDark", root, vertices=40, bevel=0.03)
    add_cyl(uniq(PREFIX + "TableEdge"), 0.71, 0.035, (px, ty - 0.035, pz), "WoodDark", root, vertices=40, bevel=0.015)
    for i in range(4):
        a = TAU * i / 4 + 0.35
        lx, lz = px + math.cos(a) * 0.49, pz + math.sin(a) * 0.49
        add_box(uniq(PREFIX + "TableLeg"), (0.08, ty - top, 0.08), (lx, top + (ty - top) / 2, lz), "WoodDark", root, bevel=0.016, seg=2)
    # big old plate of sesame cakes
    add_cyl(uniq(PREFIX + "CakePlate"), 0.47, 0.055, (px, ty + 0.07, pz), "PorcelainWhite", root, vertices=40, bevel=0.025)
    add_cyl(uniq(PREFIX + "CakePlateRim"), 0.5, 0.02, (px, ty + 0.045, pz), "BlueCeramic", root, vertices=40, bevel=0.02)
    for i, (dx, dz, br, yaw) in enumerate(((-0.21, 0.1, False, 0.2), (0.18, 0.06, False, -0.2), (0.02, -0.16, True, 0.1), (0.27, -0.2, False, 0.6))):
        sesame_cake(root, px + dx, ty + 0.11, pz + dz, radius=0.155, broken=br, yaw=yaw)
    # sesame winnowing basket and a dish of brown sugar
    bx, bz = px - 0.72, pz + 0.46
    add_cyl(uniq(PREFIX + "SesameBasket"), 0.25, 0.13, (bx, ty + 0.08, bz), "Bamboo", root, vertices=26, bevel=0.025)
    add_cyl(uniq(PREFIX + "SesameBasketRim"), 0.285, 0.04, (bx, ty + 0.16, bz), "BambooDark", root, vertices=26, bevel=0.012)
    add_sphere_obj(uniq(PREFIX + "SesameHeap"), 0.22, (bx, ty + 0.18, bz), "Sesame", root, scale=(1.0, 0.35, 1.0), subdiv=2)
    add_cyl(uniq(PREFIX + "SugarDish"), 0.13, 0.055, (px + 0.2, ty + 0.08, pz + 0.38), "PorcelainWhite", root, vertices=22, bevel=0.02)
    add_sphere_obj(uniq(PREFIX + "Sugar"), 0.11, (px + 0.2, ty + 0.125, pz + 0.38), "RiceGold", root, scale=(1, 0.3, 1), subdiv=2)
    steam_puffs(root, px + 0.03, ty + 0.2, pz + 0.02)
    # two bowls and cups for the table
    for i, (cx, cz) in enumerate(((px - 0.35, pz - 0.42), (px + 0.46, pz + 0.05))):
        add_cyl(uniq(PREFIX + "TeaCup"), 0.07, 0.1, (cx, ty + 0.1, cz), "PorcelainWhite", root, vertices=20, bevel=0.018)


def build_oven_canopy(root):
    bay = build_canopy(root, PREFIX, cx=3.55, cz=-1.15, w=2.5, d=1.95, roof_h=0.66)
    fy, cx, bench_z = bay["fy"], bay["cx"], bay["bench_z"]
    # brick oven at the back right of the bay
    ox, oz = cx + 0.55, bay["pz_b"] + 0.46
    add_box(uniq(PREFIX + "OvenBase"), (0.84, 0.52, 0.75), (ox, fy + 0.26, oz), "BrickGray", root, bevel=0.05, seg=2)
    add_sphere_obj(uniq(PREFIX + "OvenDome"), 0.45, (ox, fy + 0.6, oz), "BrickGray", root, scale=(0.94, 0.88, 0.8), subdiv=3)
    add_cyl(uniq(PREFIX + "OvenMouth"), 0.2, 0.05, (ox, fy + 0.52, oz + 0.37), "CoalDark", root, vertices=24, bevel=0.02, rot_blender=(math.pi / 2, 0, 0))
    add_sphere_obj(uniq(PREFIX + "OvenFire"), 0.16, (ox, fy + 0.48, oz + 0.4), "OvenGlow", root, scale=(1.2, 0.8, 0.35), subdiv=2)
    add_cyl(uniq(PREFIX + "OvenChimney"), 0.11, 0.72, (ox + 0.22, fy + 1.28, oz - 0.18), "BrickDark", root, vertices=18, bevel=0.025)
    add_box(uniq(PREFIX + "OvenChimneyCap"), (0.3, 0.07, 0.3), (ox + 0.22, fy + 1.66, oz - 0.18), "BrickGray", root, bevel=0.02, seg=2)
    # baker's bench with dough, rolling pin, oil jar and sesame tray
    bz = bench_z + 0.04
    for i, (dx, dz, r) in enumerate(((-0.72, 0.02, 0.2), (-0.36, -0.02, 0.17), (0.06, 0.04, 0.16))):
        add_cyl(uniq(PREFIX + "Dough"), r, 0.14 + i * 0.02, (cx + dx, fy + 0.92, bz + dz), "DoughWhite", root, vertices=22, bevel=0.05)
    add_cyl(uniq(PREFIX + "RollingPin"), 0.04, 0.72, (cx + 0.18, fy + 0.98, bz - 0.05), "WoodLight", root, vertices=14, bevel=0.015, rot_blender=(0, math.pi / 2, 0.14))
    add_box(uniq(PREFIX + "DoughBoard"), (1.02, 0.045, 0.55), (cx - 0.22, fy + 0.93, bz), "WoodLight", root, bevel=0.025, seg=2)
    add_cyl(uniq(PREFIX + "OilJar"), 0.11, 0.26, (cx - 0.9, fy + 0.99, bz + 0.2), "Terracotta", root, vertices=20, bevel=0.025)
    add_cyl(uniq(PREFIX + "OilJarLid"), 0.095, 0.03, (cx - 0.9, fy + 1.135, bz + 0.2), "WoodDark", root, vertices=20, bevel=0.012)
    add_cyl(uniq(PREFIX + "BakingTray"), 0.35, 0.045, (cx + 0.18, fy + 0.92, bz + 0.34), "MetalGray", root, vertices=24, bevel=0.02)
    for i, (dx, dz) in enumerate(((cx - 0.02, bz + 0.24), (cx + 0.37, bz + 0.34), (cx + 0.16, bz + 0.49))):
        sesame_cake(root, dx, fy + 0.98, dz, radius=0.13, yaw=0.2 * i)
    # hanging sesame sacks & firewood
    for i in range(3):
        add_cyl(uniq(PREFIX + "Firewood"), 0.055, 0.8, (bay["px_l"] + 0.22, fy + 0.26 + i * 0.1, bay["cz"] + 0.62), "Trunk", root, vertices=10, bevel=0.01, rot_blender=(0, 0, math.pi / 2))
    steam_puffs(root, ox - 0.02, fy + 0.78, oz + 0.38, count=3)
    return bay


def build_shop_interior(root, hall):
    by, x0, z0, glow_z = hall["by"], hall["x0"], hall["z0"], hall["glow_z"]
    # large warm brick hearth inside the shop
    add_box(uniq(PREFIX + "ShopHearth"), (1.6, 0.55, 0.5), (x0 - 0.3, by + 0.3, z0 - 0.6), "BrickDark", root, bevel=0.04, seg=2)
    add_sphere_obj(uniq(PREFIX + "ShopHearthGlow"), 0.3, (x0 - 0.3, by + 0.55, z0 - 0.35), "OvenGlow", root, scale=(1.4, 0.35, 0.5), subdiv=2)
    # stacks of bamboo trays & jars in the back
    for i in range(3):
        add_cyl(uniq(PREFIX + "BackSteamer"), 0.26, 0.14, (x0 + 0.9, by + 0.3 + i * 0.14, z0 - 0.7), "Bamboo", root, vertices=24, bevel=0.02)
    for i, jm in enumerate(("BlueCeramic", "Terracotta", "CeramicWhite")):
        jx = x0 + 1.45 - i * 0.35
        add_cyl(uniq(PREFIX + "ShopJar"), 0.11, 0.24, (jx, by + 0.63, z0 - 0.7), jm, root, vertices=18, bevel=0.02)
    # ceiling lanterns
    for lx in (x0 - 0.6, x0 + 0.85):
        add_lantern(root, lx, hall["top"] - 0.02, hall["front_z"] + 0.34, size=0.16, cord=0.22)


def build_canal_and_bridge(root):
    add_pond(root, "Water_HuangqiaoInterior", -2.9, 0.3, rx=1.58, rz=2.62, y=0.074, depth=0.04, rim_mat="StoneGray")
    add_arch_bridge(root, "HqStoneBridge", center=(-2.9, 0.06, 0.22), length=2.1, width=0.86, rise=0.36, arch_r=0.34, y_base=FLOOR, mat="StoneLight", yaw=math.pi / 2, railings=True)
    # stone edging / reeds / a few fallen leaves
    for i, (rx, rz, rs, rm) in enumerate(((-4.55, 1.35, 0.2, "StoneGray"), (-4.45, -0.3, 0.17, "StoneLight"), (-1.25, 1.25, 0.18, "StoneGray"), (-1.38, 0.25, 0.16, "StoneLight"), (-4.55, 2.35, 0.16, "StoneLight"))):
        add_rock(root, rx, rz, size=rs, seed=610 + i, base_y=FLOOR + 0.02, mat=rm, squash=0.6)
    for i, (px, pz) in enumerate(((-4.25, 1.9), (-1.5, 1.75), (-4.3, 0.8))):
        add_cyl(uniq(PREFIX + "LilyPad"), 0.13, 0.015, (px, 0.11, pz), "LeafGreen" if i % 2 else "LeafSage", root, vertices=16, bevel=0.03)
    # a willow-like tree on the left bank
    scaled_tree(root, PREFIX + "Willow", -4.65, -1.35, "broadleaf", 1.35, 131, height=1.95, radius=1.0, density=0.72)
    # drooping willow leaf strands
    for i in range(5):
        a = 0.3 + i * 0.5
        x0 = -4.65 + math.cos(a) * 0.8
        z0 = -1.35 + math.sin(a) * 0.8
        pts = [(x0, 2.55, z0), (x0 + 0.06, 2.12, z0 + 0.05), (x0 + 0.02, 1.65, z0 + 0.02)]
        add_tube_obj(uniq(PREFIX + "WillowStrand"), pts, 0.013, "LeafDeep", root, sides=5)
        for k in range(6):
            add_sphere_obj(uniq(PREFIX + "WillowLeaf"), 0.075, (pts[2][0] + (k % 2) * 0.05 - 0.02, 1.72 - k * 0.11, pts[2][2] + (k % 3 - 1) * 0.05), "LeafSage", root, scale=(0.7, 1.5, 0.35), subdiv=1)
    # low waterside stone block / steps
    add_box(uniq(PREFIX + "QuayStep"), (1.5, 0.08, 0.5), (-0.85, FLOOR + 0.06, 1.9), "StoneLight", root, bevel=0.07, seg=2)


def main():
    start_scene()
    log("root created", STARTED)
    root = new_group(ROOT_NAME)
    build_ground(root, PREFIX, light="StoneGray", warm="StoneLight", base="CeramicBase", deck="StoneGray", disc="StoneGray", disc_top="StoneLight", with_inlay=False)
    log("ground", STARTED)
    hall = build_hall(root, PREFIX, x0=0.25, z0=-2.25, w=4.45, d=2.3, floors=2, gh=1.3, uh=1.05, roof_h=1.15,
                      wall="BrickGray", upper_wall="BrickGray", roof="SlateRoof", post="WoodDark", beam="WoodDark",
                      glow="WindowWarm", balcony=False, front_bay=(-0.75, 1.32))
    log("old shop", STARTED)
    build_shop_interior(root, hall)
    # brick corner bands and lanterns on the facade
    for px in (-1.8, 2.25):
        add_box(uniq(PREFIX + "FacadeLantern"), (0.18, 0.18, 0.18), (px, hall["upper_base"] + 0.05, hall["front_z"] + 0.56), "WoodDark", root, bevel=0.02, seg=2)
        add_sphere_obj(uniq(PREFIX + "FacadeLanternGlow"), 0.14, (px, hall["upper_base"] - 0.18, hall["front_z"] + 0.56), "LanternWarm", root, scale=(1, 1.2, 1), subdiv=2)
        add_lantern(root, px, hall["top"] - 0.03, hall["front_z"] + 0.42, size=0.14, cord=0.18)
    top = round_plinth(root, PREFIX, base="StoneGray", top="StoneLight")
    build_product_table(root, top)
    log("sesame cake table", STARTED)
    build_oven_canopy(root)
    log("oven canopy", STARTED)
    build_canal_and_bridge(root)
    log("canal & bridge", STARTED)
    # back trees & garden details
    scaled_tree(root, PREFIX + "BackTreeR", 4.75, -3.6, "broadleaf", 1.1, 134, height=1.8, radius=0.95, density=0.7)
    scaled_tree(root, PREFIX + "BackTreeL", -4.55, -3.65, "broadleaf", 1.0, 135, height=1.85, radius=0.9, density=0.66)
    for i, (px, pz, sz) in enumerate(((2.2, 2.55, 0.2), (-1.0, 2.75, 0.18), (5.1, 1.3, 0.2), (-4.9, 2.6, 0.22))):
        potted_plant(root, PREFIX + "Pot", px, pz, size=sz, seed=140 + i, colors=("LeafGreen", "LeafSage"), flower="FlowerGold" if i % 2 else None)
    for i, (sx, sz, r) in enumerate(((5.15, 4.05, 0.27), (-0.35, -3.8, 0.17), (4.9, 0.2, 0.18))):
        add_shrub(root, sx, sz, radius=r, seed=150 + i, base_y=FLOOR + 0.02, colors=("LeafSage", "LeafGreen"), height=0.9)
    perimeter_walls(root, PREFIX, mat="BrickGray", back_z=-4.55, side_x=6.0, height=2.65, width=12.0, depth=9.2, side_height=1.1)
    # low tiled cap along the canal edge and a couple of market crates
    for i, (cx, cz) in enumerate(((1.85, 2.4), (2.35, 2.25))):
        add_box(uniq(PREFIX + "Crate"), (0.55, 0.36, 0.42), (cx, FLOOR + 0.2, cz), "WoodWarm", root, bevel=0.025, seg=2, yaw=0.15 * (i - 0.5))
    add_curtain(root, PREFIX + "ShopFlag", 2.15, 1.68, -0.35, 0.7, 0.78, folds=3, amp=0.05, mat="RedFabric", yaw=0.0)
    finish(root, PREFIX, ROOT_NAME, "HuangqiaoInteriorSet", "huangqiao-interior.glb", "huangqiao-interior.blend", STARTED)


main()
