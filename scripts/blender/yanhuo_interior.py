"""
烟火集「进入街区」内景 — 参考 docs/assets/interior/yanhuo-board.png
清晨早餐铺、宣堡小馄饨、蒸笼、案板与早市长街。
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
    make_wall,
)

ROOT_NAME = "YanhuoInterior"
PREFIX = "Yh"
STARTED = time.time()


def steam_puffs(root, x, y, z, count=4, r=0.055, stride=0.11):
    for i in range(count):
        add_sphere_obj(uniq(PREFIX + "Steam"), r + i * 0.014, (x + (i % 2) * 0.035, y + i * stride, z + (i % 3 - 1) * 0.03), "SteamWhite", root, scale=(1.0, 1.15, 1.0), subdiv=1)


def steamer(root, x, y, z, radius=0.32, layers=2, lid=False):
    for i in range(layers):
        add_cyl(uniq(PREFIX + "Steamer"), radius, 0.16, (x, y + 0.08 + i * 0.16, z), "Bamboo" if i % 2 else "BambooDark", root, vertices=28, bevel=0.025)
        add_cyl(uniq(PREFIX + "SteamerRim"), radius + 0.025, 0.035, (x, y + 0.16 + i * 0.16, z), "BambooDark", root, vertices=28, bevel=0.012)
    if lid:
        yl = y + layers * 0.16 + 0.08
        add_cyl(uniq(PREFIX + "SteamerLid"), radius + 0.02, 0.075, (x, yl, z), "Bamboo", root, vertices=28, bevel=0.025)
        add_sphere_obj(uniq(PREFIX + "SteamerKnob"), 0.055, (x, yl + 0.06, z), "BambooDark", root, scale=(1, 0.6, 1), subdiv=2)


def wonton_bowl(root, x, y, z):
    add_cyl(uniq(PREFIX + "WontonBowl"), 0.3, 0.17, (x, y + 0.085, z), "PorcelainBlue", root, r_top=0.38, vertices=36, bevel=0.03)
    add_cyl(uniq(PREFIX + "WontonBowlRim"), 0.385, 0.045, (x, y + 0.15, z), "PorcelainWhite", root, vertices=36, bevel=0.018)
    add_cyl(uniq(PREFIX + "WontonBroth"), 0.35, 0.02, (x, y + 0.167, z), "BrothGold", root, vertices=32, bevel=0.008)
    rng = random.Random(77)
    for i in range(7):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0.02, 0.24)
        wx, wz = x + math.cos(a) * rr, z + math.sin(a) * rr
        add_sphere_obj(uniq(PREFIX + "Wonton"), 0.09 + rng.uniform(-0.01, 0.01), (wx, y + 0.19, wz), "DoughWhite", root, scale=(1.0, 0.38, 0.72), subdiv=2, yaw=rng.uniform(0, 3))
        add_sphere_obj(uniq(PREFIX + "WontonFilling"), 0.042, (wx, y + 0.205, wz), "MeatPink", root, scale=(1, 0.5, 1), subdiv=1)
    for i in range(10):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0.02, 0.26)
        add_sphere_obj(uniq(PREFIX + "Scallion"), 0.02, (x + math.cos(a) * rr, y + 0.19, z + math.sin(a) * rr), "TeaGreen", root, scale=(1, 0.35, 1), subdiv=1)
    for i in range(3):
        add_cyl(uniq(PREFIX + "Shrimp"), 0.02, 0.09, (x - 0.12 + i * 0.12, y + 0.185, z + 0.08 + (i % 2) * 0.07), "PastryCrust", root, vertices=8, bevel=0.01, rot_blender=(0, math.pi / 2, 0.3 * i))
    steam_puffs(root, x, y + 0.22, z, count=5, r=0.045, stride=0.09)


def build_product_table(root, top):
    px, pz = 1.15, 0.8
    ty = top + 0.56
    add_box(uniq(PREFIX + "TableTop"), (1.55, 0.09, 0.92), (px, ty, pz), "WoodDark", root, bevel=0.035, seg=2)
    add_box(uniq(PREFIX + "TableTopLight"), (1.48, 0.035, 0.84), (px, ty + 0.06, pz), "WoodLight", root, bevel=0.02, seg=2)
    for lx in (px - 0.65, px + 0.65):
        for lz in (pz - 0.35, pz + 0.35):
            add_box(uniq(PREFIX + "TableLeg"), (0.09, ty - top, 0.09), (lx, top + (ty - top) / 2, lz), "WoodDark", root, bevel=0.018, seg=2)
    # steaming bowl of Xuabao wontons
    wonton_bowl(root, px - 0.22, ty + 0.08, pz + 0.03)
    # a stack of bamboo steamers and a plate of sesame cakes
    steamer(root, px + 0.52, ty + 0.13, pz - 0.1, radius=0.26, layers=2, lid=True)
    add_cyl(uniq(PREFIX + "CakePlate"), 0.28, 0.045, (px + 0.48, ty + 0.13, pz + 0.35), "PorcelainWhite", root, vertices=28, bevel=0.02)
    for i, (dx, dz) in enumerate(((0.38, 0.28), (0.55, 0.4), (0.47, 0.5))):
        add_cyl(uniq(PREFIX + "SesameCake"), 0.13, 0.06, (px + dx, ty + 0.19, pz + dz), "PastryGold" if i % 2 else "PastryCrust", root, vertices=22, bevel=0.03)
        add_sphere_obj(uniq(PREFIX + "CakeSesameTop"), 0.115, (px + dx, ty + 0.225, pz + dz), "PastryGold", root, scale=(1, 0.3, 1), subdiv=2)
        for k in range(5):
            a = k * 1.3 + i
            add_sphere_obj(uniq(PREFIX + "SesameSeed"), 0.016, (px + dx + math.cos(a) * 0.06, ty + 0.245, pz + dz + math.sin(a) * 0.06), "Sesame", root, subdiv=1)
    # small dishes of vinegar, chilli oil and ginger
    for i, (dx, dz, cm) in enumerate(((-0.72, -0.32, "TeaAmber"), (0.07, -0.38, "RedLacquer"), (-0.72, 0.33, "RiceGold"))):
        add_cyl(uniq(PREFIX + "CondimentDish"), 0.1, 0.045, (px + dx, ty + 0.15, pz + dz), "PorcelainWhite", root, vertices=20, bevel=0.018)
        add_cyl(uniq(PREFIX + "Condiment"), 0.08, 0.008, (px + dx, ty + 0.177, pz + dz), cm, root, vertices=20, bevel=0.0)
    # chopsticks in a holder
    for i in range(3):
        add_cyl(uniq(PREFIX + "Chopstick"), 0.011, 0.34, (px + 0.05 + i * 0.035, ty + 0.24, pz + 0.08), "WoodDark", root, vertices=6, bevel=0.002, rot_blender=(0.25, 0, 0.16))


def build_wrapper_canopy(root):
    bay = build_canopy(root, PREFIX, cx=3.55, cz=-1.15, w=2.3, d=1.85, roof_h=0.62)
    fy, cx, bench_z = bay["fy"], bay["cx"], bay["bench_z"]
    # long wooden board with rolled wrappers, dough, flour, filling and trays of wontons
    add_box(uniq(PREFIX + "Board"), (1.55, 0.06, 0.74), (cx - 0.05, fy + 0.94, bench_z + 0.02), "WoodLight", root, bevel=0.03, seg=2)
    for i in range(3):
        add_cyl(uniq(PREFIX + "DoughBall"), 0.16 - i * 0.02, 0.12, (cx - 0.64 + i * 0.25, fy + 1.02, bench_z + 0.12), "DoughWhite", root, vertices=24, bevel=0.04)
    for i in range(4):
        add_cyl(uniq(PREFIX + "Wrapper"), 0.22, 0.018, (cx - 0.15 + i * 0.23, fy + 0.995 + i * 0.012, bench_z - 0.16 + i * 0.04), "DoughWhite", root, vertices=24, bevel=0.01)
    add_cyl(uniq(PREFIX + "FlourBowl"), 0.17, 0.12, (cx + 0.63, fy + 1.0, bench_z + 0.15), "PorcelainWhite", root, vertices=24, bevel=0.03)
    add_sphere_obj(uniq(PREFIX + "FlourHill"), 0.13, (cx + 0.63, fy + 1.07, bench_z + 0.15), "DoughWhite", root, scale=(1, 0.45, 1), subdiv=2)
    add_cyl(uniq(PREFIX + "FillingBowl"), 0.2, 0.15, (cx + 0.35, fy + 1.01, bench_z - 0.22), "Celadon", root, vertices=24, bevel=0.03)
    add_sphere_obj(uniq(PREFIX + "Filling"), 0.15, (cx + 0.35, fy + 1.09, bench_z - 0.22), "MeatPink", root, scale=(1, 0.45, 1), subdiv=2)
    add_cyl(uniq(PREFIX + "RollingPin"), 0.04, 0.75, (cx - 0.25, fy + 1.03, bench_z + 0.3), "WoodWarm", root, vertices=14, bevel=0.015, rot_blender=(0, math.pi / 2, 0.2))
    # tray of folded wontons
    add_cyl(uniq(PREFIX + "WontonTray"), 0.34, 0.045, (cx - 0.75, fy + 0.95, bench_z - 0.38), "Bamboo", root, vertices=26, bevel=0.02)
    for i in range(5):
        a = TAU * i / 5
        add_sphere_obj(uniq(PREFIX + "FoldedWonton"), 0.09, (cx - 0.75 + math.cos(a) * 0.16, fy + 1.0, bench_z - 0.38 + math.sin(a) * 0.16), "DoughWhite", root, scale=(1.0, 0.35, 0.72), subdiv=1, yaw=a)
    steam_puffs(root, cx - 0.25, fy + 1.04, bench_z, count=2, r=0.04, stride=0.08)
    return bay


def build_breakfast_hall(root, hall):
    by, x0, z0, glow_z = hall["by"], hall["x0"], hall["z0"], hall["glow_z"]
    # big stove with wok and stacked steamers inside the open shop
    add_box(uniq(PREFIX + "ShopStove"), (2.7, 0.76, 0.7), (x0, by + 0.38, z0 - 0.78), "WoodDark", root, bevel=0.045, seg=2)
    add_box(uniq(PREFIX + "ShopStoveTop"), (2.85, 0.095, 0.8), (x0, by + 0.81, z0 - 0.78), "StoneDark", root, bevel=0.03, seg=2)
    for i, px in enumerate((x0 - 0.9, x0 - 0.28, x0 + 0.35)):
        add_cyl(uniq(PREFIX + "ShopWok"), 0.29, 0.16, (px, by + 0.88, z0 - 0.78), "CoalDark", root, r_top=0.37, vertices=28, bevel=0.03)
        add_cyl(uniq(PREFIX + "ShopWokSoup"), 0.3, 0.02, (px, by + 0.955, z0 - 0.78), "BrothGold", root, vertices=24, bevel=0.01)
        add_sphere_obj(uniq(PREFIX + "ShopStoveGlow"), 0.18, (px, by + 0.74, z0 - 0.41), "OvenGlow", root, scale=(1.0, 0.45, 0.25), subdiv=2)
        steam_puffs(root, px, by + 1.06, z0 - 0.78, count=3, r=0.045, stride=0.1)
    # towering bamboo steamers on the right of the shop
    steamer(root, x0 + 1.55, by + 0.85, z0 - 0.7, radius=0.3, layers=4, lid=True)
    steamer(root, x0 + 1.0, by + 0.85, z0 - 0.95, radius=0.26, layers=3, lid=False)
    for i in range(4):
        add_cyl(uniq(PREFIX + "ShopBowls"), 0.15, 0.09, (x0 - 1.72, by + 0.93 + i * 0.085, z0 - 0.72), "PorcelainBlue" if i % 2 else "PorcelainWhite", root, vertices=22, bevel=0.02)
    # ceiling lanterns & red cloth banner
    for lx in (x0 - 0.8, x0 + 0.7, x0 + 1.5):
        add_lantern(root, lx, by + hall["gh"] - 0.22, hall["front_z"] + 0.35, size=0.15, cord=0.2)
    add_curtain(root, PREFIX + "ShopBanner", x0 - 1.62, by + 0.76, hall["front_z"] + 0.24, 0.55, 0.92, folds=2, amp=0.035, mat="RedFabric")
    # small hanging light bulbs on a wire outside
    add_tube_obj(uniq(PREFIX + "StringWire"), [(x0 - 2.1, by + 1.75, hall["front_z"] + 0.5), (x0, by + 1.95, hall["front_z"] + 0.6), (x0 + 2.1, by + 1.8, hall["front_z"] + 0.5)], 0.014, "SteelGray" if False else "MetalGray", root, sides=6)
    for i in range(5):
        bx = x0 - 1.75 + i * 0.88
        add_sphere_obj(uniq(PREFIX + "Bulb"), 0.075, (bx, by + 1.86 - abs(i - 2) * 0.04, hall["front_z"] + 0.57), "LampGlow", root, subdiv=2)


def build_stall(root, cx, cz, w=2.15, d=1.85, yaw=0.0, label="A"):
    fy = FLOOR + 0.09
    # bamboo/wood posts and pale cloth awning
    add_box(uniq(PREFIX + "StallBase"), (w + 0.1, 0.07, d + 0.1), (cx, FLOOR + 0.035, cz), "StoneGray", root, bevel=0.04, seg=2)
    for px in (cx - w / 2 + 0.08, cx + w / 2 - 0.08):
        for pz in (cz - d / 2 + 0.08, cz + d / 2 - 0.08):
            add_cyl(uniq(PREFIX + "StallPost"), 0.045, 1.85, (px, fy + 0.92, pz), "Bamboo" if label == "A" else "WoodWarm", root, vertices=12, bevel=0.01)
    add_box(uniq(PREFIX + "StallAwning"), (w + 0.45, 0.07, d + 0.4), (cx, fy + 1.82, cz), "CreamFabric", root, bevel=0.03, seg=2, yaw=yaw)
    for i in range(5):
        add_box(uniq(PREFIX + "StallValance"), (w + 0.45, 0.2, 0.04), (cx, fy + 1.67, cz + d / 2 + 0.2), "CreamFabric" if i % 2 else "CreamFabric", root, bevel=0.015, seg=2, yaw=0)
    # counter and big soup pot / steamers / bowls
    add_box(uniq(PREFIX + "StallCounter"), (w - 0.1, 0.72, 0.62), (cx, fy + 0.36, cz - 0.25), "WoodDark", root, bevel=0.04, seg=2)
    add_box(uniq(PREFIX + "StallCounterTop"), (w + 0.05, 0.08, 0.72), (cx, fy + 0.76, cz - 0.25), "WoodLight", root, bevel=0.025, seg=2)
    add_cyl(uniq(PREFIX + "StallPot"), 0.38, 0.32, (cx - 0.48, fy + 0.93, cz - 0.12), "CoalDark", root, r_top=0.43, vertices=28, bevel=0.03)
    add_cyl(uniq(PREFIX + "StallBroth"), 0.37, 0.025, (cx - 0.48, fy + 1.075, cz - 0.12), "BrothGold", root, vertices=26, bevel=0.01)
    steamer(root, cx + 0.4, fy + 0.82, cz - 0.22, radius=0.27, layers=3, lid=True)
    for i in range(3):
        add_cyl(uniq(PREFIX + "StallBowl"), 0.12, 0.08, (cx + 0.35 + i * 0.22, fy + 0.88, cz + 0.35), "PorcelainWhite" if i % 2 else "PorcelainBlue", root, vertices=20, bevel=0.02)
    steam_puffs(root, cx - 0.48, fy + 1.12, cz - 0.12, count=3, r=0.05, stride=0.1)
    steam_puffs(root, cx + 0.4, fy + 1.37, cz - 0.22, count=2, r=0.04, stride=0.08)
    # lanterns under the awning
    for i, lx in enumerate((cx - 0.62, cx + 0.62)):
        add_lantern(root, lx, fy + 1.52, cz + d / 2 - 0.06, size=0.14, cord=0.2)
    # crates & a bench in front
    add_box(uniq(PREFIX + "StallCrate"), (0.6, 0.4, 0.45), (cx + 0.75, fy + 0.24, cz + 0.6), "WoodWarm", root, bevel=0.03, seg=2, yaw=0.1)
    add_box(uniq(PREFIX + "StallBench"), (1.15, 0.09, 0.3), (cx - 0.35, FLOOR + 0.37, cz + 1.0), "WoodWarm", root, bevel=0.025, seg=2)
    for lx in (cx - 0.8, cx + 0.1):
        add_box(uniq(PREFIX + "StallBenchLeg"), (0.09, 0.36, 0.26), (lx, FLOOR + 0.18, cz + 1.0), "WoodDark", root, bevel=0.015, seg=2)


def main():
    start_scene()
    log("root created", STARTED)
    root = new_group(ROOT_NAME)
    build_ground(root, PREFIX, light="StoneLight", warm="Sandstone", base="CeramicBase", deck="StoneGray", disc="StoneGray", disc_top="CeramicTrim", with_inlay=False)
    log("ground", STARTED)
    hall = build_hall(root, PREFIX, x0=0.25, z0=-2.25, w=4.45, d=2.25, floors=1, gh=1.52, roof_h=1.0,
                      wall="PlasterWarm", roof="SlateRoof", post="WoodDark", beam="WoodDark",
                      glow="WindowWarm", balcony=False, front_bay=(-1.35, 1.45), steps=True)
    build_breakfast_hall(root, hall)
    log("breakfast shop", STARTED)
    top = round_plinth(root, PREFIX, base="StoneLight", top="CeramicWhite")
    build_product_table(root, top)
    log("wonton table", STARTED)
    build_wrapper_canopy(root)
    log("wrapper canopy", STARTED)
    # early-market stalls on the left
    build_stall(root, -3.0, -0.85, label="A")
    build_stall(root, -2.55, 1.35, label="B", yaw=0.08)
    log("morning stalls", STARTED)
    # extra steamers & baskets on the ground near the shop
    steamer(root, -0.25, FLOOR + 0.03, 1.95, radius=0.36, layers=2, lid=True)
    steamer(root, 0.25, FLOOR + 0.03, 2.2, radius=0.29, layers=2, lid=True)
    steam_puffs(root, 0.0, FLOOR + 0.5, 2.05, count=4, r=0.055, stride=0.1)
    add_cyl(uniq(PREFIX + "GroundBasket"), 0.25, 0.2, (5.05, FLOOR + 0.15, 2.4), "Bamboo", root, vertices=24, bevel=0.025)
    for i in range(5):
        add_sphere_obj(uniq(PREFIX + "GroundBread"), 0.12, (5.05 + math.cos(i * 1.4) * 0.1, FLOOR + 0.29, 2.4 + math.sin(i * 1.4) * 0.1), "PastryGold", root, scale=(1.0, 0.55, 1.0), subdiv=1)
    scaled_tree(root, PREFIX + "BackTree", 5.0, -3.55, "broadleaf", 1.1, 201, height=1.85, radius=0.9, density=0.68)
    for i, (px, pz, sz) in enumerate(((2.6, 2.55, 0.2), (-0.75, 2.75, 0.18), (5.15, 0.5, 0.2), (-4.95, -2.8, 0.2))):
        potted_plant(root, PREFIX + "Pot", px, pz, size=sz, seed=210 + i, colors=("LeafGreen", "LeafSage"), flower=None)
    for i, (sx, sz, r) in enumerate(((4.9, 3.8, 0.25), (1.2, -3.85, 0.15), (-4.95, 2.9, 0.22))):
        add_shrub(root, sx, sz, radius=r, seed=220 + i, base_y=FLOOR + 0.02, colors=("LeafSage", "LeafGreen"), height=0.85)
    perimeter_walls(root, PREFIX, mat="PlasterWarm", back_z=-4.55, side_x=6.0, height=2.55, width=12.0, depth=9.2, side_height=1.0)
    # warm lanterns along the back wall and shop side
    for i, (lx, lz) in enumerate(((-4.2, -3.0), (4.1, -2.95), (-4.55, 2.2), (-2.0, -1.95))):
        add_lantern(root, lx, 2.15, lz, size=0.14, cord=0.16)
    # long cloth banner hanging across the back
    add_curtain(root, PREFIX + "ShopLongBanner", 0.25, 1.95, -1.0, 2.3, 0.45, folds=5, amp=0.04, mat="CreamFabric")
    finish(root, PREFIX, ROOT_NAME, "YanhuoInteriorSet", "yanhuo-interior.glb", "yanhuo-interior.blend", STARTED)


main()
