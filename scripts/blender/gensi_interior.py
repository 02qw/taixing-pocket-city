"""
根思里「进入街区」内景 — 参考 docs/assets/interior/gensi-board.png
白色纪念庭院、松柏、朱砂红飘带、长明灯与一桌根思新米。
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
    start_scene, log, new_group, build_ground, round_plinth, scaled_tree, potted_plant,
    perimeter_walls, add_lantern, add_shrub, add_rock, add_sphere_obj, add_cyl, add_box,
    add_tube_obj, add_hip_roof, add_curtain, add_flat_path, uniq, FLOOR, TAU, finish,
)

ROOT_NAME = "GensiInterior"
PREFIX = "Gs"
STARTED = time.time()


def pine(root, name, x, z, scale=1.0, seed=1, height=2.0, radius=0.9):
    return scaled_tree(root, name, x, z, "cypress", scale, seed, height=height, radius=radius, density=0.8)


def morel(root, x, y, z, size=0.07):
    add_cyl(uniq(PREFIX + "MorelStem"), size * 0.7, size * 1.4, (x, y + size * 0.7, z), "DoughWhite", root, vertices=10, bevel=0.012)
    add_sphere_obj(uniq(PREFIX + "MorelCap"), size * 1.25, (x, y + size * 1.55, z), "BrickWarm", root, scale=(0.85, 1.25, 0.85), subdiv=1)
    for k in range(3):
        add_sphere_obj(uniq(PREFIX + "MorelPit"), size * 0.26, (x + math.cos(k * 2.1) * size * 0.55, y + size * 1.6 + k * size * 0.2, z + math.sin(k * 2.1) * size * 0.5), "BrickDark", root, subdiv=1)


def build_rice_table(root, top):
    px, pz = 1.15, 0.8
    ty = top + 0.58
    add_box(uniq(PREFIX + "RiceTableTop"), (1.45, 0.085, 0.9), (px, ty, pz), "WoodDark", root, bevel=0.035, seg=2)
    add_box(uniq(PREFIX + "RiceTableLight"), (1.38, 0.035, 0.82), (px, ty + 0.06, pz), "WoodLight", root, bevel=0.02, seg=2)
    for lx in (px - 0.59, px + 0.59):
        for lz in (pz - 0.34, pz + 0.34):
            add_box(uniq(PREFIX + "RiceTableLeg"), (0.09, ty - top, 0.09), (lx, top + (ty - top) / 2, lz), "WoodDark", root, bevel=0.018, seg=2)
    # large bamboo tray of new rice
    add_cyl(uniq(PREFIX + "RiceTray"), 0.43, 0.085, (px - 0.25, ty + 0.1, pz), "Bamboo", root, vertices=36, bevel=0.025)
    add_cyl(uniq(PREFIX + "RiceTrayRim"), 0.47, 0.035, (px - 0.25, ty + 0.15, pz), "BambooDark", root, vertices=36, bevel=0.012)
    add_sphere_obj(uniq(PREFIX + "RiceHeap"), 0.39, (px - 0.25, ty + 0.2, pz), "RiceWhite", root, scale=(1.0, 0.32, 1.0), subdiv=3)
    rng = random.Random(71)
    for i in range(28):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0.02, 0.33)
        add_sphere_obj(uniq(PREFIX + "RiceGrain"), 0.022, (px - 0.25 + math.cos(a) * rr, ty + 0.31 + rng.uniform(0, 0.03), pz + math.sin(a) * rr), "RiceGold" if i % 4 == 0 else "RiceWhite", root, scale=(1.5, 0.7, 0.6), subdiv=1, yaw=a)
    # wooden measure / scoop
    add_box(uniq(PREFIX + "RiceMeasure"), (0.25, 0.26, 0.25), (px + 0.52, ty + 0.2, pz + 0.25), "WoodWarm", root, bevel=0.025, seg=2, yaw=0.15)
    add_sphere_obj(uniq(PREFIX + "MeasureRice"), 0.14, (px + 0.52, ty + 0.33, pz + 0.25), "RiceWhite", root, scale=(1, 0.35, 1), subdiv=2)
    # baskets of morels, black beans and taro
    bx, bz = px - 0.85, pz + 0.45
    add_cyl(uniq(PREFIX + "MorelBasket"), 0.23, 0.14, (bx, ty + 0.08, bz), "Bamboo", root, vertices=26, bevel=0.025)
    add_cyl(uniq(PREFIX + "MorelBasketRim"), 0.265, 0.04, (bx, ty + 0.16, bz), "BambooDark", root, vertices=26, bevel=0.012)
    for i in range(7):
        a = i * 1.17
        morel(root, bx + math.cos(a) * 0.12, ty + 0.16, bz + math.sin(a) * 0.12, size=0.062)
    add_cyl(uniq(PREFIX + "BeanBowl"), 0.19, 0.12, (px + 0.16, ty + 0.11, pz - 0.36), "StoneGray", root, vertices=26, bevel=0.025)
    for i in range(16):
        a = i * 1.7
        rr = 0.04 + (i % 4) * 0.035
        add_sphere_obj(uniq(PREFIX + "BlackBean"), 0.035, (px + 0.16 + math.cos(a) * rr, ty + 0.2 + (i // 5) * 0.025, pz - 0.36 + math.sin(a) * rr), "InkDark", root, scale=(1, 0.7, 1), subdiv=1)
    add_cyl(uniq(PREFIX + "TaroBasket"), 0.21, 0.12, (px - 0.3, ty + 0.08, pz - 0.42), "Bamboo", root, vertices=24, bevel=0.025)
    for i in range(4):
        a = i * 1.57 + 0.3
        add_sphere_obj(uniq(PREFIX + "Taro"), 0.1, (px - 0.3 + math.cos(a) * 0.1, ty + 0.2, pz - 0.42 + math.sin(a) * 0.1), "BrickWarm", root, scale=(1.0, 0.85, 1.0), subdiv=2)
    # linen cloth folded at the front
    add_box(uniq(PREFIX + "RiceCloth"), (0.6, 0.035, 0.33), (px + 0.35, ty + 0.15, pz - 0.32), "CreamFabric", root, bevel=0.02, seg=2)
    # tiny warm candle
    add_cyl(uniq(PREFIX + "RiceLampBase"), 0.09, 0.07, (px + 0.65, ty + 0.12, pz - 0.18), "Copper", root, vertices=18, bevel=0.02)
    add_sphere_obj(uniq(PREFIX + "RiceLampFlame"), 0.06, (px + 0.65, ty + 0.2, pz - 0.18), "FlameGlow", root, scale=(1, 1.3, 1), subdiv=2)


def build_long_lamp(root):
    cx, cz = 3.55, -1.25
    add_cyl(uniq(PREFIX + "LampBase"), 0.62, 0.24, (cx, FLOOR + 0.12, cz), "StoneLight", root, vertices=36, bevel=0.045)
    add_cyl(uniq(PREFIX + "LampBaseStep"), 0.5, 0.1, (cx, FLOOR + 0.29, cz), "StoneWhite", root, vertices=32, bevel=0.03)
    add_cyl(uniq(PREFIX + "LampStem"), 0.12, 1.15, (cx, FLOOR + 0.9, cz), "BronzeDark", root, vertices=20, bevel=0.025)
    add_cyl(uniq(PREFIX + "LampStemRing"), 0.18, 0.1, (cx, FLOOR + 0.62, cz), "Copper", root, vertices=20, bevel=0.025)
    # bronze lantern cage
    ly = FLOOR + 1.66
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        add_cyl(uniq(PREFIX + "LampCagePost"), 0.032, 0.62, (cx + math.cos(a) * 0.29, ly, cz + math.sin(a) * 0.29), "BronzeDark", root, vertices=10, bevel=0.006)
    for y in (ly - 0.34, ly + 0.34):
        ring = [(cx + math.cos(TAU * i / 24) * 0.34, y, cz + math.sin(TAU * i / 24) * 0.34) for i in range(24)]
        add_tube_obj(uniq(PREFIX + "LampCageRing"), ring, 0.04, "Copper", root, sides=8, closed=True)
    add_sphere_obj(uniq(PREFIX + "LampFlame"), 0.2, (cx, ly, cz), "FlameGlow", root, scale=(1.0, 1.35, 1.0), subdiv=2)
    add_sphere_obj(uniq(PREFIX + "LampFlameCore"), 0.11, (cx, ly - 0.06, cz), "LampGlow", root, scale=(1, 1.4, 1), subdiv=2)
    add_hip_roof(uniq(PREFIX + "LampRoof"), 0.72, 0.72, 0.34, (cx, ly + 0.45, cz), root, mat="BronzeDark", ridge_ratio=0.2, p=1.5, uplift=0.12, overhang=0.2, thickness=0.045, ribs=False, hip_ridges=False, ridge=False, nx=8, nz=8)
    add_sphere_obj(uniq(PREFIX + "LampFinial"), 0.07, (cx, ly + 0.84, cz), "Copper", root, subdiv=2)
    # two low stone seats nearby
    for px in (cx - 0.85, cx + 0.85):
        add_box(uniq(PREFIX + "LampBench"), (0.55, 0.34, 0.5), (px, FLOOR + 0.19, cz + 0.95), "StoneLight", root, bevel=0.04, seg=2)


def build_memorial(root):
    x0, z0 = 0.2, -4.22
    # a long white memorial wall; the stele and bases are layered at its centre
    add_box(uniq(PREFIX + "MemorialWall"), (6.0, 2.9, 0.32), (x0, FLOOR + 1.45, -4.34), "StoneWhite", root, bevel=0.045, seg=2)
    add_box(uniq(PREFIX + "MemorialWallCap"), (6.2, 0.14, 0.5), (x0, FLOOR + 2.94, -4.34), "SlateLight", root, bevel=0.035, seg=2)
    # central tablet
    add_box(uniq(PREFIX + "SteleBase"), (1.75, 0.32, 0.85), (x0, FLOOR + 0.4, -3.95), "StoneGray", root, bevel=0.045, seg=3)
    add_box(uniq(PREFIX + "SteleBaseTop"), (1.45, 0.12, 0.62), (x0, FLOOR + 0.62, -3.95), "StoneWhite", root, bevel=0.035, seg=2)
    add_box(uniq(PREFIX + "Stele"), (1.2, 1.7, 0.22), (x0, FLOOR + 1.35, -4.05), "StoneWhite", root, bevel=0.035, seg=2)
    add_box(uniq(PREFIX + "StelePlaque"), (0.82, 0.62, 0.08), (x0, FLOOR + 1.94, -3.9), "StoneLight", root, bevel=0.025, seg=2)
    # subtle red ribbon at the base
    add_curtain(root, PREFIX + "SteleRibbon", x0, FLOOR + 0.66, -3.57, 1.0, 0.45, folds=3, amp=0.04, mat="RibbonRed")
    for i in range(2):
        add_sphere_obj(uniq(PREFIX + "SteleLamp"), 0.08, (x0 - 0.55 + i * 1.1, FLOOR + 0.73, -3.62), "FlameGlow", root, scale=(1, 1.3, 1), subdiv=2)
    # stone scatter & paving lines in the memorial approach
    for i in range(3):
        add_box(uniq(PREFIX + "Approach"), (3.0 - i * 0.5, 0.035, 0.45), (x0, FLOOR + 0.04, -2.5 + i * 0.55), "StoneWhite" if i % 2 else "StoneLight", root, bevel=0.04, seg=2)
    # red arching ribbon sweeping from the stele to the left garden
    add_curtain(root, PREFIX + "MemorialRibbonBig", -1.3, FLOOR + 0.95, -2.15, 1.7, 1.2, folds=4, amp=0.15, mat="RibbonRed", yaw=0.22)
    add_curtain(root, PREFIX + "MemorialRibbonSmall", -2.7, FLOOR + 0.35, -1.4, 1.25, 0.9, folds=3, amp=0.13, mat="RibbonRed", yaw=-0.25)
    add_curtain(root, PREFIX + "MemorialRibbonWall", 2.35, FLOOR + 1.2, -4.09, 1.35, 0.8, folds=3, amp=0.09, mat="RibbonRed", yaw=0.0)
    # flower baskets at the base
    for i, (px, pz) in enumerate(((x0 - 1.2, -3.7), (x0 + 1.25, -3.7))):
        add_cyl(uniq(PREFIX + "FlowerBasket"), 0.19, 0.16, (px, FLOOR + 0.17, pz), "Bamboo", root, vertices=22, bevel=0.025)
        for k in range(6):
            a = k * 1.05
            add_sphere_obj(uniq(PREFIX + "FlowerBasketBloom"), 0.075, (px + math.cos(a) * 0.11, FLOOR + 0.31, pz + math.sin(a) * 0.11), "FlowerWhite" if k % 2 else "FlowerGold", root, subdiv=1)


def build_ribbon_path(root):
    pts = [(-4.55, 2.75), (-4.0, 1.9), (-3.15, 1.15), (-2.85, 0.25), (-3.3, -0.75), (-2.5, -1.65), (-1.4, -2.0), (-0.5, -2.2)]
    add_flat_path(root, PREFIX + "RedPath", pts, width=0.92, y=FLOOR + 0.035, mat="RibbonRed", thickness=0.03)
    # gentle raised ribbon folds above the path
    ribbon_specs = [
        (-4.15, 0.25, 1.85, 1.7, 1.05, -0.32, 4),
        (-3.25, 0.35, 0.7, 1.45, 0.95, 0.35, 3),
        (-2.85, 0.28, -0.75, 1.25, 0.92, -0.15, 3),
        (-2.25, 0.25, -1.55, 1.1, 0.8, 0.42, 3),
    ]
    for i, (cx, dy, cz, w, h, yaw, folds) in enumerate(ribbon_specs):
        add_curtain(root, PREFIX + "RaisedRibbon", cx, FLOOR + dy, cz, w, h, folds=folds, amp=0.16, mat="RibbonRed", yaw=yaw)
    # a ribbon arch with two slender white posts
    for px in (-3.75, -2.25):
        add_cyl(uniq(PREFIX + "RibbonArchPost"), 0.045, 1.55, (px, FLOOR + 0.78, -0.1), "StoneWhite", root, vertices=12, bevel=0.01)
    add_curtain(root, PREFIX + "RibbonArch", -3.0, FLOOR + 1.42, -0.1, 1.6, 0.5, folds=4, amp=0.12, mat="RibbonRed")


def lawn_patch(root, x, z, rx=0.9, rz=0.6, seed=1):
    rng = random.Random(seed)
    add_cyl(uniq(PREFIX + "Lawn"), 1.0, 0.025, (x, FLOOR + 0.074, z), "ParkLawn", root, vertices=28, bevel=0.1)
    for i in range(7):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0.2, 0.75)
        add_shrub(root, x + math.cos(a) * rx * rr, z + math.sin(a) * rz * rr, radius=0.1, seed=seed * 10 + i, base_y=FLOOR + 0.07, colors=("LeafSage", "LeafGreen"), height=0.6)
    add_cyl(uniq(PREFIX + "LawnShapeHack"), 0.001, 0.001, (x, FLOOR + 0.01, z), "ParkLawn", root, vertices=6, bevel=0.0)


def main():
    start_scene()
    log("root created", STARTED)
    root = new_group(ROOT_NAME)
    build_ground(root, PREFIX, light="StoneWhite", warm="StoneLight", base="CeramicBase", deck="StoneWhite", disc="StoneLight", disc_top="StoneWhite", with_inlay=False)
    log("ground", STARTED)
    build_memorial(root)
    log("memorial wall", STARTED)
    top = round_plinth(root, PREFIX, base="StoneLight", top="StoneWhite", ring="Gold", ring_radius=0.9, studs=False)
    build_rice_table(root, top)
    log("rice table", STARTED)
    build_long_lamp(root)
    log("long-life lamp", STARTED)
    build_ribbon_path(root)
    log("ribbon path", STARTED)
    # surrounding pines and garden
    pine(root, PREFIX + "PineBackL", -4.9, -3.6, scale=1.15, seed=241, height=2.2, radius=1.0)
    pine(root, PREFIX + "PineBackR", 4.9, -3.55, scale=1.2, seed=242, height=2.25, radius=1.0)
    pine(root, PREFIX + "PineLeft", -4.75, 2.55, scale=0.9, seed=243, height=2.0, radius=0.9)
    pine(root, PREFIX + "PineRight", 4.95, 2.25, scale=1.0, seed=244, height=2.1, radius=0.9)
    pine(root, PREFIX + "PineBackMid", 2.9, -3.7, scale=0.78, seed=245, height=1.9, radius=0.8)
    pine(root, PREFIX + "PineBackSmall", -2.7, -3.7, scale=0.72, seed=246, height=1.8, radius=0.8)
    pine(root, PREFIX + "PineYard", 4.55, 0.25, scale=0.58, seed=247, height=1.7, radius=0.7)
    for i, (lx, lz, rx, rz) in enumerate(((-4.2, 2.9, 0.9, 0.55), (4.3, 3.4, 0.8, 0.5), (-4.6, 0.75, 0.65, 0.85), (3.6, 2.8, 0.65, 0.45))):
        lawn_patch(root, lx, lz, rx=rx, rz=rz, seed=250 + i)
    for i, (sx, sz, r) in enumerate(((-4.5, 1.75, 0.22), (-2.55, 2.65, 0.18), (4.7, 1.2, 0.2), (0.7, -3.85, 0.16))):
        add_shrub(root, sx, sz, radius=r, seed=260 + i, base_y=FLOOR + 0.02, colors=("LeafPine", "LeafPineLight"), height=0.9)
    for i, (rx, rz, rs) in enumerate(((4.95, 1.6, 0.2), (-4.95, 3.55, 0.16), (1.9, 3.0, 0.14))):
        add_rock(root, rx, rz, size=rs, seed=270 + i, base_y=FLOOR + 0.02, mat="StoneGray", squash=0.6)
    perimeter_walls(root, PREFIX, mat="StoneWhite", back_z=-4.55, side_x=6.0, height=2.8, width=12.0, depth=9.2, side_height=1.15)
    # low gray stone seating and a memorial flower bed
    add_box(uniq(PREFIX + "StoneBench"), (1.7, 0.34, 0.48), (0.2, FLOOR + 0.19, 2.75), "StoneLight", root, bevel=0.04, seg=2)
    for i in range(2):
        add_cyl(uniq(PREFIX + "StoneBenchLeg"), 0.16, 0.32, (0.2 - 0.55 + i * 1.1, FLOOR + 0.16, 2.75), "StoneGray", root, vertices=18, bevel=0.02)
    # two quiet warm lanterns at the courtyard edges
    add_lantern(root, -4.35, 2.15, -2.2, size=0.13, cord=0.14)
    add_lantern(root, 4.35, 2.15, -2.2, size=0.13, cord=0.14)
    finish(root, PREFIX, ROOT_NAME, "GensiInteriorSet", "gensi-interior.glb", "gensi-interior.blend", STARTED)


main()
