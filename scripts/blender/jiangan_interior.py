"""
江岸「进入街区」内景 — 参考 docs/assets/interior/jiangan-board.png
白色江岸驿站、白色灯塔、跨江斜拉桥、江面、堤岸台阶与一笼江沙蟹。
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
    add_pond, add_lantern, add_shrub, add_rock, add_sphere_obj, add_cyl, add_box,
    add_tube_obj, add_hip_roof, build_boat, add_reeds, uniq, FLOOR, TAU, finish, make_wall,
)

ROOT_NAME = "JianganInterior"
PREFIX = "Jg"
STARTED = time.time()


def build_station(root):
    x0, z0 = 0.2, -2.85
    w, d = 4.75, 2.15
    front_z, back_z = z0 + d / 2, z0 - d / 2
    by = FLOOR + 0.14
    # plinth & three broad steps
    add_box(uniq(PREFIX + "StationPlinth"), (w + 0.7, 0.22, d + 0.7), (x0, FLOOR + 0.11, z0), "StoneLight", root, bevel=0.06, seg=3)
    for i in range(3):
        add_box(uniq(PREFIX + "StationStep"), (2.7 - i * 0.15, 0.08, 0.28), (x0, FLOOR + 0.04 + i * 0.08, front_z + 0.48 - i * 0.22), "StoneLight", root, bevel=0.03, seg=2)
    # white side/back walls and a glowing interior core
    add_box(uniq(PREFIX + "StationBack"), (w, 1.78, 0.16), (x0, by + 0.89, back_z + 0.08), "ConcreteWhite", root, bevel=0.03, seg=2)
    add_box(uniq(PREFIX + "StationSideL"), (0.16, 1.78, d), (x0 - w / 2 + 0.08, by + 0.89, z0), "ConcreteWhite", root, bevel=0.03, seg=2)
    add_box(uniq(PREFIX + "StationSideR"), (0.16, 1.78, d), (x0 + w / 2 - 0.08, by + 0.89, z0), "ConcreteWhite", root, bevel=0.03, seg=2)
    add_box(uniq(PREFIX + "StationFloor"), (w - 0.32, 0.05, d - 0.2), (x0, by + 0.035, z0), "WoodWarm", root, bevel=0.02, seg=2)
    add_box(uniq(PREFIX + "StationWarmWall"), (w - 1.0, 1.35, 0.06), (x0, by + 0.82, back_z + 0.36), "WindowWarm", root, bevel=0.025, seg=2)
    # timber display counter + rail inside
    add_box(uniq(PREFIX + "StationCounter"), (2.3, 0.85, 0.48), (x0, by + 0.45, back_z + 0.72), "WoodWarm", root, bevel=0.035, seg=2)
    add_box(uniq(PREFIX + "StationCounterTop"), (2.45, 0.09, 0.56), (x0, by + 0.91, back_z + 0.72), "WoodLight", root, bevel=0.025, seg=2)
    # front glazing with white frames
    for i, px in enumerate((x0 - 1.35, x0 - 0.45, x0 + 0.45, x0 + 1.35)):
        add_box(uniq(PREFIX + "StationGlass"), (0.78, 1.5, 0.06), (px, by + 0.92, front_z - 0.06), "GlassCool" if i % 2 else "WindowWarm", root, bevel=0.025, seg=2)
        add_box(uniq(PREFIX + "StationMullion"), (0.12, 1.62, 0.14), (px - 0.44, by + 0.92, front_z), "ConcreteWhite", root, bevel=0.025, seg=2)
    add_box(uniq(PREFIX + "StationMullionEnd"), (0.12, 1.62, 0.14), (x0 + 1.79, by + 0.92, front_z), "ConcreteWhite", root, bevel=0.025, seg=2)
    add_box(uniq(PREFIX + "StationGlassTop"), (w - 0.2, 0.16, 0.16), (x0, by + 1.69, front_z), "ConcreteWhite", root, bevel=0.03, seg=2)
    # thin floating white roof
    add_box(uniq(PREFIX + "StationRoof"), (w + 0.85, 0.18, d + 0.85), (x0, by + 1.88, z0), "ConcreteWhite", root, bevel=0.08, seg=3)
    add_box(uniq(PREFIX + "StationRoofInner"), (w - 0.3, 0.05, d - 0.1), (x0, by + 1.78, z0), "WoodLight", root, bevel=0.02, seg=2)
    for lx in (x0 - 1.0, x0 + 1.0):
        add_cyl(uniq(PREFIX + "StationLampCord"), 0.012, 0.25, (lx, by + 1.64, z0 + 0.1), "ConcreteWhite", root, vertices=6, bevel=0.0, smooth=False)
        add_sphere_obj(uniq(PREFIX + "StationLamp"), 0.09, (lx, by + 1.7, z0 + 0.1), "LampGlow", root, subdiv=2)
    # long low bench outside the glass
    add_box(uniq(PREFIX + "StationBench"), (2.1, 0.1, 0.4), (x0 - 0.25, FLOOR + 0.43, front_z + 0.86), "WoodLight", root, bevel=0.03, seg=2)
    for lx in (x0 - 1.15, x0 + 0.65):
        add_box(uniq(PREFIX + "StationBenchLeg"), (0.12, 0.4, 0.36), (lx, FLOOR + 0.21, front_z + 0.86), "WoodDark", root, bevel=0.02, seg=2)


def build_lighthouse(root):
    cx, cz = 4.0, -1.25
    add_cyl(uniq(PREFIX + "LighthouseBase"), 0.66, 0.26, (cx, FLOOR + 0.13, cz), "StoneLight", root, vertices=40, bevel=0.045)
    add_cyl(uniq(PREFIX + "LighthouseBaseTop"), 0.56, 0.1, (cx, FLOOR + 0.31, cz), "StoneGray", root, vertices=40, bevel=0.03)
    add_cyl(uniq(PREFIX + "LighthouseTower"), 0.46, 2.25, (cx, FLOOR + 1.49, cz), "ConcreteWhite", root, r_top=0.31, vertices=40, bevel=0.03)
    for i, y in enumerate((0.62, 1.15, 1.67)):
        add_cyl(uniq(PREFIX + "LighthouseBand"), 0.47 - i * 0.055, 0.1, (cx, FLOOR + y, cz), "StoneGray" if i != 1 else "BrickWarm", root, vertices=40, bevel=0.02)
    # door & tiny windows
    add_box(uniq(PREFIX + "LighthouseDoor"), (0.26, 0.5, 0.08), (cx, FLOOR + 0.58, cz + 0.42), "WoodDark", root, bevel=0.02, seg=2)
    for y in (1.2, 1.65):
        add_box(uniq(PREFIX + "LighthouseWindow"), (0.14, 0.22, 0.05), (cx, FLOOR + y, cz + 0.36 - (y - 1.2) * 0.14), "WindowWarm", root, bevel=0.015, seg=2)
    # gallery ring / lantern room / cap
    add_cyl(uniq(PREFIX + "LighthouseGallery"), 0.46, 0.12, (cx, FLOOR + 2.7, cz), "ConcreteWhite", root, vertices=36, bevel=0.03)
    for px in (cx - 0.46, cx + 0.46):
        add_cyl(uniq(PREFIX + "LighthouseRailPost"), 0.025, 0.38, (px, FLOOR + 2.95, cz), "MetalGray", root, vertices=8, bevel=0.005)
    ring = [(cx + math.cos(TAU * i / 32) * 0.48, FLOOR + 3.12, cz + math.sin(TAU * i / 32) * 0.48) for i in range(32)]
    add_tube_obj(uniq(PREFIX + "LighthouseRail"), ring, 0.025, "MetalGray", root, sides=6, closed=True)
    add_cyl(uniq(PREFIX + "LighthouseLampRoom"), 0.29, 0.5, (cx, FLOOR + 3.0, cz), "LampGlow", root, vertices=28, bevel=0.025)
    add_cyl(uniq(PREFIX + "LighthouseLampFrame"), 0.33, 0.06, (cx, FLOOR + 2.75, cz), "MetalGray", root, vertices=28, bevel=0.015)
    add_hip_roof(uniq(PREFIX + "LighthouseCap"), 0.62, 0.62, 0.36, (cx, FLOOR + 3.27, cz), root, mat="SlateRoof", ridge_ratio=0.18, p=1.5, uplift=0.12, overhang=0.2, thickness=0.045, ribs=False, hip_ridges=True, ridge=True, ridge_mat="SlateDark", finial="Brass", nx=12, nz=12)
    add_sphere_obj(uniq(PREFIX + "LighthouseFinial"), 0.075, (cx, FLOOR + 3.73, cz), "Brass", root, subdiv=2)
    # low stone path to the lighthouse
    for i in range(3):
        add_cyl(uniq(PREFIX + "LighthouseStep"), 0.35 - i * 0.04, 0.05, (cx - 0.25 - i * 0.38, FLOOR + 0.085, cz + 0.42 + i * 0.16), "StoneLight", root, vertices=24, bevel=0.06)


def build_bridge(root):
    # white cable-stayed bridge across the left-hand water
    deck_z = -1.35
    deck_y = FLOOR + 0.87
    add_box(uniq(PREFIX + "BridgeDeck"), (4.8, 0.16, 0.7), (-2.95, deck_y, deck_z), "ConcreteWhite", root, bevel=0.04, seg=2)
    add_box(uniq(PREFIX + "BridgeRailN"), (4.8, 0.1, 0.08), (-2.95, deck_y + 0.3, deck_z - 0.32), "ConcreteWhite", root, bevel=0.02, seg=2)
    add_box(uniq(PREFIX + "BridgeRailS"), (4.8, 0.1, 0.08), (-2.95, deck_y + 0.3, deck_z + 0.32), "ConcreteWhite", root, bevel=0.02, seg=2)
    for px in (-4.4, -2.95, -1.5):
        add_box(uniq(PREFIX + "BridgePier"), (0.2, 0.9, 0.32), (px, FLOOR + 0.38, deck_z), "StoneGray", root, bevel=0.025, seg=2)
    px, pz = -2.95, deck_z
    pylon_h = 2.75
    add_box(uniq(PREFIX + "BridgePylon"), (0.24, pylon_h, 0.3), (px, deck_y + pylon_h / 2 - 0.05, pz), "ConcreteWhite", root, bevel=0.035, seg=2)
    add_box(uniq(PREFIX + "BridgePylonCross"), (0.8, 0.14, 0.22), (px, deck_y + pylon_h - 0.55, pz), "ConcreteWhite", root, bevel=0.025, seg=2)
    top_y = deck_y + pylon_h - 0.3
    for side in (-0.28, 0.28):
        for i in range(5):
            dx = 0.45 + i * 0.39
            for sign in (-1, 1):
                add_tube_obj(uniq(PREFIX + "BridgeCable"), [(px, top_y, pz + side), (px + sign * dx, deck_y + 0.1, pz + side * 2.2)], 0.014, "CableWhite", root, sides=5)
    for i in range(7):
        add_sphere_obj(uniq(PREFIX + "BridgeLight"), 0.045, (-4.7 + i * 0.65, deck_y + 0.42, deck_z + 0.34), "LampGlow", root, subdiv=1)
    # warm harbor lamp near the bridge foot
    add_cyl(uniq(PREFIX + "QuayLampPost"), 0.035, 0.95, (-0.65, FLOOR + 0.53, -0.4), "MetalGray", root, vertices=10, bevel=0.005)
    add_sphere_obj(uniq(PREFIX + "QuayLampGlow"), 0.13, (-0.65, FLOOR + 1.06, -0.4), "LampGlow", root, subdiv=2)


def crab(root, x, y, z, yaw=0.0, scale=1.0):
    add_sphere_obj(uniq(PREFIX + "CrabBody"), 0.17 * scale, (x, y, z), "CrabOrange", root, scale=(1.15, 0.6, 0.92), subdiv=2)
    add_sphere_obj(uniq(PREFIX + "CrabShell"), 0.13 * scale, (x, y + 0.055 * scale, z), "CrabDark", root, scale=(1.2, 0.3, 0.95), subdiv=2)
    for side in (-1, 1):
        for i in range(3):
            lx = x + side * (0.2 + i * 0.035) * scale
            lz = z + (i - 1) * 0.09 * scale
            pts = [(x + side * 0.11 * scale, y - 0.01, z + (i - 1) * 0.06 * scale), (lx, y - 0.06 * scale, lz), (lx + side * 0.08 * scale, y - 0.13 * scale, lz + 0.02)]
            add_tube_obj(uniq(PREFIX + "CrabLeg"), pts, 0.025 * scale, "CrabDark" if i == 1 else "CrabOrange", root, sides=6)
        # claw arm
        pts = [(x + side * 0.12 * scale, y + 0.02 * scale, z + 0.08), (x + side * 0.28 * scale, y + 0.08 * scale, z + 0.17), (x + side * 0.34 * scale, y + 0.03 * scale, z + 0.22)]
        add_tube_obj(uniq(PREFIX + "CrabArm"), pts, 0.03 * scale, "CrabOrange", root, sides=6)
        add_sphere_obj(uniq(PREFIX + "CrabClaw"), 0.07 * scale, (pts[-1][0], pts[-1][1], pts[-1][2]), "CrabOrange", root, scale=(1, 0.7, 1.2), subdiv=1)
    # eyes
    for dx in (-0.06, 0.06):
        add_sphere_obj(uniq(PREFIX + "CrabEye"), 0.022 * scale, (x + dx * scale, y + 0.08 * scale, z + 0.13 * scale), "InkDark", root, subdiv=1)


def build_crab_table(root, top):
    px, pz = 1.15, 0.8
    # bamboo steamer, lid pushed aside, crabs and ginger-vinegar dish
    sy = top + 0.11
    add_cyl(uniq(PREFIX + "CrabSteamer"), 0.56, 0.22, (px, sy, pz), "Bamboo", root, vertices=40, bevel=0.03)
    add_cyl(uniq(PREFIX + "CrabSteamerRim"), 0.59, 0.055, (px, sy + 0.11, pz), "BambooDark", root, vertices=40, bevel=0.02)
    add_cyl(uniq(PREFIX + "CrabSteamerFloor"), 0.52, 0.02, (px, sy + 0.072, pz), "SteamWhite", root, vertices=36, bevel=0.008)
    for i, (dx, dz, yaw) in enumerate(((-0.22, 0.1, 0.2), (0.18, 0.13, -0.3), (0.06, -0.18, 0.5))):
        crab(root, px + dx, sy + 0.2, pz + dz, yaw=yaw, scale=0.95)
    # tilted bamboo lid
    add_cyl(uniq(PREFIX + "CrabSteamerLid"), 0.55, 0.09, (px + 0.8, sy + 0.12, pz - 0.42), "Bamboo", root, vertices=40, bevel=0.025, rot_blender=(0.22, 0.16, 0.3))
    add_sphere_obj(uniq(PREFIX + "CrabSteamerKnob"), 0.07, (px + 0.8, sy + 0.19, pz - 0.42), "BambooDark", root, scale=(1, 0.7, 1), subdiv=2)
    # ginger-vinegar bowl
    add_cyl(uniq(PREFIX + "VinegarBowl"), 0.13, 0.075, (px - 0.25, top + 0.06, pz + 0.66), "PorcelainBlue", root, vertices=24, bevel=0.02)
    add_cyl(uniq(PREFIX + "VinegarLiquid"), 0.115, 0.008, (px - 0.25, top + 0.1, pz + 0.66), "TeaAmber", root, vertices=24, bevel=0.0)
    # bamboo crab cage & a small coil of rope
    cx2, cz2 = px - 0.7, pz + 0.5
    for i in range(3):
        ring = [(cx2 + math.cos(TAU * k / 24) * (0.25 - i * 0.05), FLOOR + 0.16 + i * 0.14, cz2 + math.sin(TAU * k / 24) * (0.25 - i * 0.05)) for k in range(24)]
        add_tube_obj(uniq(PREFIX + "CrabCageRing"), ring, 0.03, "Bamboo", root, sides=7, closed=True)
        if i < 2:
            for k in range(6):
                a = TAU * k / 6
                add_tube_obj(uniq(PREFIX + "CrabCageSlat"), [(cx2 + math.cos(a) * 0.24, FLOOR + 0.15 + i * 0.14, cz2 + math.sin(a) * 0.24), (cx2 + math.cos(a) * (0.24 - 0.05), FLOOR + 0.29 + i * 0.14, cz2 + math.sin(a) * (0.24 - 0.05))], 0.012, "BambooDark", root, sides=5)
    # steam
    for i in range(4):
        add_sphere_obj(uniq(PREFIX + "CrabSteam"), 0.05 + i * 0.014, (px - 0.05 + i * 0.035, sy + 0.3 + i * 0.12, pz + (i % 2) * 0.04), "SteamWhite", root, scale=(1, 1.1, 1), subdiv=1)


def main():
    start_scene()
    log("root created", STARTED)
    root = new_group(ROOT_NAME)
    build_ground(root, PREFIX, light="StoneLight", warm="Sandstone", base="CeramicBase", deck="StoneGray", disc="StoneGray", disc_top="WoodLight", with_inlay=False)
    log("ground", STARTED)
    build_station(root)
    log("station", STARTED)
    build_lighthouse(root)
    log("lighthouse", STARTED)
    top = round_plinth(root, PREFIX, base="StoneLight", top="WoodLight", ring="BrassLine", studs=False)
    build_crab_table(root, top)
    log("crab table", STARTED)
    # river basin left and front; deck grows out of it
    add_pond(root, "Water_JianganInterior", -2.85, 0.5, rx=2.05, rz=3.25, y=0.074, depth=0.04, rim_mat="StoneLight")
    build_bridge(root)
    log("bridge", STARTED)
    for i, (rx, rz, rs, rm) in enumerate(((-4.75, 1.9, 0.2, "StoneGray"), (-4.7, -0.2, 0.16, "StoneLight"), (-1.15, 1.4, 0.18, "StoneGray"), (-1.35, 2.55, 0.16, "StoneLight"), (-4.5, 3.2, 0.18, "StoneGray"))):
        add_rock(root, rx, rz, size=rs, seed=710 + i, base_y=FLOOR + 0.02, mat=rm, squash=0.6)
    for i, (px, pz) in enumerate(((-4.3, 2.6), (-1.55, 2.2), (-4.45, 1.3), (-1.2, 0.8))):
        add_reeds(root, px, pz, height=0.58, count=6, seed=720 + i, base_y=FLOOR + 0.02, spread=0.16)
    build_boat(root, "JgSmallBoat", (-4.05, 0.08, 1.9), heading=0.45, scale=0.62, cabin=True)
    # modern planters, quay edge and a few grasses on the right
    for i, (px, pz, sz) in enumerate(((5.1, 2.55, 0.24), (2.70, 2.85, 0.2), (-4.95, -2.8, 0.2))):
        potted_plant(root, PREFIX + "GrassPot", px, pz, size=sz, seed=180 + i, colors=("LeafSage", "LeafGreen"), flower=None)
    for i, (sx, sz, r) in enumerate(((4.95, 3.65, 0.18), (-0.2, -3.85, 0.17), (5.2, 0.4, 0.2))):
        add_shrub(root, sx, sz, radius=r, seed=190 + i, base_y=FLOOR + 0.02, colors=("LeafSage", "LeafGreen"), height=0.8)
    # low white sea-wall / quay parapet behind the scene
    make_wall(root, PREFIX + "QuayWall", 0, -4.55, 12.0, 0.26, 0.72, mat="ConcreteWhite", cap=False)
    for i in range(5):
        add_cyl(uniq(PREFIX + "QuayBollard"), 0.085, 0.4, (4.9 - i * 1.2, FLOOR + 0.25, -4.25), "MetalGray", root, vertices=16, bevel=0.02)
    finish(root, PREFIX, ROOT_NAME, "JianganInteriorSet", "jiangan-interior.glb", "jiangan-interior.blend", STARTED)


main()
