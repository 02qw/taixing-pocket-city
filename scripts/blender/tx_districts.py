"""District content builders for Blender (Three-like local coordinates: x right, y up, z front)."""
import bpy
import math
import random
from mathutils import Vector, Matrix
from tx_helpers import (
    M, V, add_box, add_cyl, add_sphere_obj, add_tube_obj, add_hip_roof, add_pagoda_roof,
    MeshBuilder, catmull, new_group, add_ginkgo, add_broadleaf, add_cypress,
    add_rocks_ring, add_fallen_leaves, add_shrub, add_rock, add_reeds, TAU,
)
from tx_common import (
    FLOOR, S, TILE, uniq, add_window_front, add_window_side, add_door_front, add_lantern,
    add_courtyard_wall, add_house, add_pavilion_hex, add_arch_bridge, add_pond, add_flat_path,
    add_stone_edge, build_boat, add_violin, add_violin_lake, violin_outline, add_curtain, add_star,
)


# ---------------------------------------------------------------------------
# 01 银杏里
# ---------------------------------------------------------------------------
def build_yinxing(group):
    add_pavilion_hex(group, "YinxingPavilion", -0.40, -0.42, radius=0.38, column_h=0.52, roof_h=0.40,
                     y_base=FLOOR, roof_yaw=math.pi / 6, step=True, roof_mat="SlateRoof", lantern=True)
    add_flat_path(group, "YinxingPath", [(-0.40, 0.51), (-0.15, 0.64), (0.16, 0.76), (0.45, 0.88)],
                  width=0.12, y=FLOOR + 0.004, mat="StoneLight")
    add_pond(group, "Water_YinxingPond", 0.36, 0.28, 0.235, 0.17, y=FLOOR + 0.018)
    add_rocks_ring(group, 0.36, 0.28, 0.26, 0.19, count=9, size=0.05, seed=41, base_y=FLOOR + 0.02, skip_angles=(math.pi / 2,))
    add_box(uniq("PondStep"), (0.13, 0.035, 0.1), (0.26, FLOOR + 0.045, 0.28), "StoneLight", group, bevel=0.035, seg=2, yaw=0.3)
    add_box(uniq("PondStep"), (0.13, 0.035, 0.1), (0.49, FLOOR + 0.045, 0.27), "StoneLight", group, bevel=0.035, seg=2, yaw=-0.2)

    add_ginkgo(group, 0.45, -0.62, height=2.0, radius=0.72, seed=101, base_y=FLOOR, leaf_density=1.0)
    add_ginkgo(group, -0.72, 0.58, height=1.42, radius=0.52, seed=102, base_y=FLOOR, leaf_density=0.85, style="slim")
    add_ginkgo(group, 0.73, 0.04, height=1.08, radius=0.4, seed=103, base_y=FLOOR, leaf_density=0.8, style="slim")
    add_rocks_ring(group, 0.45, -0.62, 0.24, 0.22, count=7, size=0.055, seed=104, base_y=FLOOR + 0.01)
    add_rocks_ring(group, -0.72, 0.58, 0.17, 0.17, count=5, size=0.045, seed=105, base_y=FLOOR + 0.01)

    add_box(uniq("YinxingBench"), (0.42, 0.055, 0.15), (-0.78, FLOOR + 0.14, 0.23), "CeramicWhite", group, bevel=0.04, seg=2, yaw=0.45)
    for s in (-1, 1):
        add_box(uniq("YinxingBenchLeg"), (0.055, 0.13, 0.11),
                (-0.78 + s * 0.15 * math.cos(0.45), FLOOR + 0.065, 0.23 - s * 0.15 * math.sin(0.45)),
                "StoneLight", group, bevel=0.018, seg=1, yaw=0.45)

    add_shrub(group, -0.86, 0.84, radius=0.16, seed=111, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
    add_shrub(group, 0.86, -0.88, radius=0.14, seed=112, base_y=FLOOR, colors=("LeafGreen", "LeafSage"), flower="FlowerWhite")
    add_shrub(group, 0.84, 0.84, radius=0.16, seed=113, base_y=FLOOR, colors=("LeafSage", "LeafDeep"), flower="FlowerGold")
    add_reeds(group, 0.74, 0.38, height=0.3, count=6, seed=114, base_y=FLOOR + 0.02, spread=0.1)
    add_reeds(group, 0.22, 0.84, height=0.25, count=5, seed=115, base_y=FLOOR + 0.01, spread=0.09)
    add_rocks_ring(group, -0.1, 0.9, 0.26, 0.1, count=5, size=0.05, seed=116, base_y=FLOOR + 0.01)
    add_fallen_leaves(group, 0.45, -0.62, spread_x=0.55, spread_z=0.38, count=34, seed=117, base_y=FLOOR + 0.004,
                      avoid=[(-0.4, -0.42, 0.34), (0.36, 0.28, 0.25)])
    add_fallen_leaves(group, -0.72, 0.58, spread_x=0.32, spread_z=0.3, count=14, seed=118, base_y=FLOOR + 0.004)
    add_stone_edge(group, "YinxingBedEdge", 0.45, -0.62, 0.28, 0.26, y=FLOOR + 0.02, n=8, size=0.045, seed=119)


# ---------------------------------------------------------------------------
# 02 黄桥镇
# ---------------------------------------------------------------------------
def _sesame_cake_stack(group, x, z, plate_y=FLOOR, count=3, base_r=0.125):
    add_cyl(uniq("CakePlate"), base_r + 0.055, 0.03, (x, plate_y + 0.036, z), "CeramicWhite", group, vertices=28, bevel=0.012)
    y = plate_y + 0.052
    r = base_r
    seeds = MeshBuilder(uniq("SesameSeeds"), "WoodDark", group, smooth=True)
    rng = random.Random(707)
    for i in range(count):
        add_cyl(uniq("SesameCake"), r, 0.05, (x + rng.uniform(-0.008, 0.008), y + 0.025, z + rng.uniform(-0.008, 0.008)),
                "Gold" if i % 2 == 0 else "FlowerGold", group, vertices=26, bevel=0.02)
        top_y = y + 0.05
        for k in range(14):
            a = rng.uniform(0, TAU)
            rr = rng.uniform(0, r * 0.72)
            seeds.add_ico((x + math.cos(a) * rr, top_y + 0.004, z + math.sin(a) * rr), (0.012, 0.007, 0.012), rng=rng, subdiv=1)
        y += 0.052
        r *= 0.82
    seeds.build()


def build_huangqiao(group):
    # courtyard walls at the back
    add_courtyard_wall(group, -0.86, -0.84, 0.84, -0.84, height=0.34, thickness=0.07, y_base=FLOOR)
    add_courtyard_wall(group, -0.86, -0.84, -0.86, -0.12, height=0.34, thickness=0.07, y_base=FLOOR)
    add_courtyard_wall(group, 0.84, -0.84, 0.84, -0.1, height=0.34, thickness=0.07, y_base=FLOOR)

    r_main = add_house(group, "HQMain", -0.2, -0.46, 0.84, 0.5, 0.52, 0.34, y_base=FLOOR, base_h=0.075,
                       wall="Plaster", roof="SlateRoof", door_x=0.14, windows_front=(-0.27,), windows_side=(-0.08,),
                       front_steps=2, ridge_ratio=0.58, roof_overhang=0.14, uplift=0.16)
    r_wing = add_house(group, "HQWing", 0.43, -0.5, 0.48, 0.47, 0.38, 0.26, y_base=FLOOR, base_h=0.06,
                       wall="PlasterWarm", roof="SlateRoof", door_x=-0.07, windows_front=(0.12,), windows_side=(),
                       front_steps=1, ridge_ratio=0.58, roof_overhang=0.12, uplift=0.13)
    r_gate = add_house(group, "HQGate", -0.64, -0.24, 0.34, 0.28, 0.35, 0.23, y_base=FLOOR, base_h=0.055,
                       wall="Plaster", roof="SlateRoof", door_x=0.0, windows_front=(), windows_side=(),
                       front_steps=1, ridge_ratio=0.5, roof_overhang=0.1, uplift=0.12, beams=False, corner_posts=False)
    # lanterns under the eaves
    for lx, lz in [(-0.47, -0.12), (0.07, -0.12), (0.6, -0.18)]:
        add_lantern(group, lx, r_main["wall_top"] - 0.12, lz, size=0.062, cord=0.045)
    # red flag near the courtyard
    add_cyl(uniq("HQFlagPole"), 0.012, 0.9, (0.7, FLOOR + 0.45, -0.02), "CeramicWhite", group, vertices=10, bevel=0.003)
    add_sphere_obj(uniq("HQFlagFinial"), 0.026, (0.7, FLOOR + 0.92, -0.02), "Gold", group, subdiv=1)
    mb_flag = MeshBuilder(uniq("HQFlag"), "RedFabric", group, smooth=True, recalc=False)
    mb_flag.add_ribbon([(0.7, FLOOR + 0.79, -0.02), (0.6, FLOOR + 0.77, -0.02), (0.5, FLOOR + 0.8, -0.02), (0.42, FLOOR + 0.79, -0.02)],
                       0.18, thickness=0.012, width_dir="vertical", taper=lambda t: 1.0 - 0.25 * t)
    mb_flag.build()

    # canal with stone edging
    canal_pts = [(-1.02, 0.40), (-0.56, 0.37), (0.0, 0.40), (0.56, 0.37), (1.02, 0.40)]
    mbc = MeshBuilder("Water_HuangqiaoCanal", "WaterPlaceholder", group, smooth=False, recalc=True)
    mbc.add_ribbon([(x, FLOOR + 0.025, z) for (x, z) in canal_pts], 0.33, thickness=0.022, width_dir=None)
    mbc.build()
    for off in (-0.195, 0.195):
        add_flat_path(group, "HQCanalEdge", [(x, z + off) for (x, z) in canal_pts], width=0.055, y=FLOOR + 0.03, mat="StoneLight", thickness=0.034)
        add_flat_path(group, "HQCanalCurb", [(x, z + off * 1.25) for (x, z) in canal_pts], width=0.05, y=FLOOR + 0.012, mat="StoneGray", thickness=0.045)
    # stone arch bridge
    add_arch_bridge(group, "HQArchBridge", center=(0.16, FLOOR, 0.39), length=0.7, width=0.3, rise=0.2, arch_r=0.175,
                    y_base=FLOOR, mat="StoneLight", yaw=0.0, railings=True)
    add_box(uniq("HQBridgeApron"), (0.42, 0.035, 0.28), (0.16, FLOOR + 0.018, 0.04), "StoneLight", group, bevel=0.03, seg=2)
    add_box(uniq("HQBridgeApron2"), (0.42, 0.035, 0.16), (0.16, FLOOR + 0.018, 0.78), "StoneLight", group, bevel=0.03, seg=2)

    # bridge-head sesame cakes
    _sesame_cake_stack(group, -0.44, 0.8, plate_y=FLOOR, count=3, base_r=0.125)
    add_box(uniq("CakeTray"), (0.46, 0.035, 0.3), (-0.44, FLOOR + 0.02, 0.8), "WoodWarm", group, bevel=0.025, seg=2, yaw=0.16)

    # paths & details
    add_flat_path(group, "HQPath", [(-0.44, 0.64), (-0.18, 0.72), (0.16, 0.86), (0.56, 0.9)], width=0.1, y=FLOOR + 0.01, mat="StoneLight")
    add_reeds(group, -0.8, 0.55, height=0.3, count=5, seed=201, base_y=FLOOR + 0.025, spread=0.1)
    add_reeds(group, 0.85, 0.55, height=0.28, count=5, seed=202, base_y=FLOOR + 0.025, spread=0.09)
    add_reeds(group, -0.1, 0.56, height=0.25, count=4, seed=203, base_y=FLOOR + 0.022, spread=0.07)
    add_broadleaf(group, -0.86, 0.56, height=1.03, radius=0.42, seed=204, base_y=FLOOR, style="willow", leaf_density=0.9)
    add_broadleaf(group, 0.82, 0.14, height=0.86, radius=0.33, seed=205, base_y=FLOOR, style="rounded", leaf_density=0.6)
    add_rocks_ring(group, -0.86, 0.56, 0.2, 0.2, count=5, size=0.045, seed=206, base_y=FLOOR + 0.006)
    for (sx, sz, seed) in [(-0.82, 0.86, 211), (0.86, 0.84, 212), (0.74, -0.9, 213)]:
        add_shrub(group, sx, sz, radius=0.13, seed=seed, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
    add_fallen_leaves(group, 0.2, 0.82, spread_x=0.45, spread_z=0.16, count=12, seed=214, base_y=FLOOR + 0.006)


# ---------------------------------------------------------------------------
# 03 琴韵坊
# ---------------------------------------------------------------------------
def build_qinyun(group):
    # violin-shaped lake
    add_violin_lake(group, "QinyunLake", center=(0.1, FLOOR + 0.02, 0.2), scale=1.0, yaw=0.0,
                    water_name="Water_QinyunLake", outline="full", scale_x=1.66, scale_z=0.9)
    # white islet with an atelier
    add_cyl(uniq("QyIslet"), 0.34, 0.09, (0.06, FLOOR + 0.085, 0.13), "CeramicWhite", group, vertices=36, bevel=0.04)
    islet = add_cyl(uniq("QyIsletTop"), 0.29, 0.035, (0.06, FLOOR + 0.145, 0.13), "CeramicInset", group, vertices=32, bevel=0.022)
    r = add_house(group, "QyAtelier", 0.06, 0.09, 0.58, 0.42, 0.42, 0.25, y_base=FLOOR + 0.16, base_h=0.055,
                  wall="Plaster", roof="SlateRoof", door_x=-0.14, windows_front=(0.15,), windows_side=(0.0,),
                  front_steps=0, ridge_ratio=0.56, roof_overhang=0.1, uplift=0.12, beams=True, corner_posts=True)
    apex = r["wall_top"] + 0.25
    add_violin(group, "QyViolin", (0.06, apex + 0.33, 0.09), scale=0.66, yaw=0.55, lean=-0.2,
               body_mat="ViolinAmber", dark_mat="ViolinDark", strings=True, rim=True)
    # woodpile / logs beside the atelier
    for i, (lx, lz, rz, mat) in enumerate([(0.54, 0.31, 0.2, "WoodWarm"), (0.56, 0.39, 0.25, "WoodLight"), (0.52, 0.47, 0.18, "WoodWarm")]):
        add_cyl(uniq("QyLog"), 0.052, 0.42, (lx, FLOOR + 0.25 + (0.05 if i == 1 else 0), lz), mat, group, vertices=14, bevel=0.012, rot_blender=(math.pi / 2, 0, 0.55))
    # stepping stones across the lake
    for i, (sx, sz) in enumerate([(0.06, 0.62), (0.06, 0.77), (0.06, 0.9)]):
        add_box(uniq("QyStepStone"), (0.19 - i * 0.02, 0.035, 0.11), (sx, FLOOR + 0.082 - i * 0.002, sz), "CeramicWhite", group, bevel=0.035, seg=2, yaw=0.08 * i)
    # abstract sound waves on the front-right lawn
    mbw = MeshBuilder(uniq("QySoundWaves"), "CeramicWhite", group, smooth=True)
    for rad, a0, a1 in ((0.24, -0.5, 1.3), (0.36, -0.3, 1.15)):
        pts = [(0.58 + math.cos(a) * rad, FLOOR + 0.035, 0.74 + math.sin(a) * rad) for a in [a0 + (a1 - a0) * i / 14 for i in range(15)]]
        mbw.add_tube(pts, 0.02, sides=7)
    mbw.build()
    # trees, rocks and small path
    add_broadleaf(group, -0.78, 0.68, height=1.14, radius=0.44, seed=301, base_y=FLOOR)
    add_ginkgo(group, 0.79, -0.62, height=1.04, radius=0.38, seed=302, base_y=FLOOR, style="slim", leaf_density=0.8)
    add_broadleaf(group, -0.79, -0.65, height=0.86, radius=0.33, seed=303, base_y=FLOOR)
    add_rocks_ring(group, -0.78, 0.68, 0.19, 0.19, count=5, size=0.045, seed=304, base_y=FLOOR + 0.006)
    add_flat_path(group, "QyPath", [(-0.62, 0.92), (-0.26, 0.86), (0.06, 0.92)], width=0.11, y=FLOOR + 0.01, mat="StoneLight")
    add_flat_path(group, "QyPath2", [(0.52, 0.92), (0.74, 0.86), (0.82, 0.7)], width=0.09, y=FLOOR + 0.01, mat="StoneLight")
    add_rocks_ring(group, 0.1, 0.2, 0.42, 0.62, count=12, size=0.04, seed=305, base_y=FLOOR + 0.006, skip_angles=(math.pi / 2, 0))
    for (sx, sz, seed) in [(-0.82, 0.88, 311), (0.84, 0.88, 312), (0.82, -0.86, 313)]:
        add_shrub(group, sx, sz, radius=0.12, seed=seed, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
    add_reeds(group, -0.62, 0.55, height=0.26, count=4, seed=314, base_y=FLOOR + 0.015, spread=0.08)
    add_reeds(group, 0.66, -0.38, height=0.25, count=4, seed=315, base_y=FLOOR + 0.015, spread=0.08)


# ---------------------------------------------------------------------------
# 04 江岸
# ---------------------------------------------------------------------------
def add_lighthouse(group, name, x, z, y_base=FLOOR, height=1.08):
    add_cyl(uniq(name + "_base0"), 0.26, 0.055, (x, y_base + 0.0275, z), "StoneLight", group, vertices=32, bevel=0.02)
    add_cyl(uniq(name + "_base1"), 0.21, 0.055, (x, y_base + 0.082, z), "CeramicWhite", group, vertices=32, bevel=0.02)
    add_cyl(uniq(name + "_base2"), 0.17, 0.045, (x, y_base + 0.132, z), "CeramicWhite", group, vertices=32, bevel=0.02)
    bottom = y_base + 0.15
    add_cyl(uniq(name + "_tower"), 0.145, height, (x, bottom + height / 2, z), "CeramicWhite", group, r_top=0.085, vertices=32, bevel=0.015)
    # red bands following the taper
    for frac, bw in ((0.3, 0.075), (0.64, 0.062)):
        r0 = 0.145 + (0.085 - 0.145) * frac
        r1 = 0.145 + (0.085 - 0.145) * (frac + 0.05)
        add_cyl(uniq(name + "_band"), r0 + 0.003, bw, (x, bottom + height * frac + bw * 0.28, z), "Terracotta", group,
                r_top=r1 + 0.003, vertices=32, bevel=0.012)
    top = bottom + height
    # door & tiny windows
    add_box(uniq(name + "_door"), (0.09, 0.18, 0.026), (x, bottom + 0.1, z + 0.142), "WoodDark", group, bevel=0.02, seg=2)
    add_box(uniq(name + "_doorFrame"), (0.13, 0.035, 0.04), (x, bottom + 0.2, z + 0.146), "CeramicWhite", group, bevel=0.01, seg=1, smooth=False, weighted=False)
    for wy, ang in ((bottom + 0.38, 0.2), (bottom + 0.7, 0.35)):
        add_box(uniq(name + "_win"), (0.052, 0.075, 0.022), (x + math.sin(ang) * 0.125, wy, z + math.cos(ang) * 0.125), "WindowWarm", group, bevel=0.01, seg=1, smooth=False, weighted=False)
    # gallery
    add_cyl(uniq(name + "_gallery"), 0.16, 0.032, (x, top + 0.016, z), "CeramicWhite", group, vertices=28, bevel=0.01)
    ring_pts = [(x + math.cos(TAU * i / 20) * 0.145, top + 0.115, z + math.sin(TAU * i / 20) * 0.145) for i in range(20)]
    add_tube_obj(uniq(name + "_rail"), ring_pts, 0.009, "CeramicWhite", group, sides=5, closed=True)
    for i in range(10):
        a = TAU * i / 10
        add_cyl(uniq(name + "_post"), 0.008, 0.09, (x + math.cos(a) * 0.145, top + 0.075, z + math.sin(a) * 0.145), "CeramicWhite", group, vertices=6, bevel=0.0, smooth=False)
    # lantern room
    add_cyl(uniq(name + "_lanternRoom"), 0.076, 0.115, (x, top + 0.09, z), "LampGlow", group, vertices=20, bevel=0.008)
    for i in range(8):
        a = TAU * i / 8
        add_cyl(uniq(name + "_mullion"), 0.008, 0.125, (x + math.cos(a) * 0.078, top + 0.09, z + math.sin(a) * 0.078), "CeramicWhite", group, vertices=5, bevel=0.0, smooth=False)
    add_cyl(uniq(name + "_roomTop"), 0.095, 0.026, (x, top + 0.16, z), "CeramicWhite", group, vertices=20, bevel=0.008)
    # roof and finial
    add_cyl(uniq(name + "_roof"), 0.13, 0.16, (x, top + 0.25, z), "SlateDark", group, r_top=0.015, vertices=28, bevel=0.01)
    add_sphere_obj(uniq(name + "_finial"), 0.026, (x, top + 0.345, z), "Brass", group, subdiv=2)
    add_cyl(uniq(name + "_spike"), 0.008, 0.1, (x, top + 0.405, z), "Brass", group, vertices=8, bevel=0.003)


def _add_cable_bridge(group):
    deck_y = 0.6
    top = deck_y + 0.038
    z0, z1 = 1.06, 3.62
    length = z1 - z0
    cz = (z0 + z1) / 2
    add_box(uniq("BridgeDeck"), (0.46, 0.075, length), (0, deck_y, cz), "CeramicWhite", group, bevel=0.032, seg=3)
    for sx in (-1, 1):
        add_box(uniq("BridgeEdge"), (0.04, 0.085, length), (sx * 0.235, deck_y + 0.012, cz), "StoneLight", group, bevel=0.02, seg=2)
        # rails & posts
        rail_pts = [(sx * 0.228, top + 0.115, z0 + 0.06 + (length - 0.12) * i / 16) for i in range(17)]
        add_tube_obj(uniq("BridgeRail"), rail_pts, 0.012, "CeramicWhite", group, sides=6)
        for i in range(9):
            pz = z0 + 0.08 + (length - 0.16) * i / 8
            add_cyl(uniq("BridgePost"), 0.014, 0.12, (sx * 0.228, top + 0.06, pz), "CeramicWhite", group, vertices=8, bevel=0.003)
    # lane marks
    for i in range(6):
        add_box(uniq("BridgeLane"), (0.032, 0.012, 0.23), (0, top + 0.006, 1.28 + i * 0.38), "Gold", group, bevel=0.008, seg=1, smooth=False, weighted=False)
    # ramp steps at the tile end
    for i, (sz, sy) in enumerate([(0.84, FLOOR + 0.04), (0.93, FLOOR + 0.115), (1.01, FLOOR + 0.19)]):
        add_box(uniq("BridgeRamp"), (0.44 - i * 0.03, 0.075, 0.11), (0, sy, sz), "CeramicWhite", group, bevel=0.026, seg=2)
    # pylon
    pz = 2.0
    leg_mb = MeshBuilder(uniq("BridgePylon"), "CeramicWhite", group, smooth=True)
    for sx in (-1, 1):
        ctrl = [(sx * 0.19, top + 0.01, pz), (sx * 0.155, top + 0.55, pz), (sx * 0.095, top + 1.08, pz), (sx * 0.055, top + 1.52, pz)]
        leg_mb.add_tube(catmull(ctrl, per_seg=4), [0.048, 0.042, 0.034, 0.028], sides=10)
    leg_mb.build()
    for yy, ww in ((top + 0.56, 0.34), (top + 1.04, 0.25), (top + 1.45, 0.17)):
        add_box(uniq("BridgeCross"), (ww, 0.045, 0.075), (0, yy, pz), "CeramicWhite", group, bevel=0.018, seg=2)
    add_cyl(uniq("BridgePylonTip"), 0.034, 0.16, (0, top + 1.6, pz), "CeramicWhite", group, r_top=0.012, vertices=16, bevel=0.01)
    # cables
    cable_mb = MeshBuilder(uniq("BridgeCables"), "CableWhite", group, smooth=True)
    for sx in (-1, 1):
        anchor_top = (sx * 0.055, top + 1.44, pz)
        for dz in (-0.7, -0.42, 0.28, 0.56, 0.84):
            z_pt = pz + dz
            if z_pt < z0 + 0.12 or z_pt > z1 - 0.12:
                continue
            cable_mb.add_tube([anchor_top, (sx * 0.225, top + 0.02, z_pt)], 0.0065, sides=5)
        # back stays to the tile-side anchors
        cable_mb.add_tube([(sx * 0.06, top + 0.95, pz), (sx * 0.225, top + 0.02, 1.22)], 0.006, sides=5)
    cable_mb.build()
    # river piers
    for pz2 in (1.36, 2.95):
        add_cyl(uniq("BridgePier"), 0.075, 0.62, (0, deck_y - 0.34, pz2), "CeramicWhite", group, vertices=18, bevel=0.018)
    # landing
    add_cyl(uniq("BridgeLanding"), 0.36, 0.56, (0, 0.28, 3.62), "StoneLight", group, vertices=36, bevel=0.04)
    add_cyl(uniq("BridgeLandingTop"), 0.34, 0.035, (0, 0.575, 3.62), "CeramicWhite", group, vertices=36, bevel=0.02)
    land_ring = [(math.cos(TAU * i / 24) * 0.3, 0.69, 3.62 + math.sin(TAU * i / 24) * 0.3) for i in range(24)]
    add_tube_obj(uniq("BridgeLandRail"), land_ring, 0.012, "CeramicWhite", group, sides=6, closed=True)
    for i in range(8):
        a = TAU * i / 8
        px, pzz = math.cos(a) * 0.3, 3.62 + math.sin(a) * 0.3
        add_cyl(uniq("BridgeLandPost"), 0.017, 0.13, (px, 0.63, pzz), "CeramicWhite", group, vertices=8, bevel=0.004)
        if i % 2 == 0:
            add_sphere_obj(uniq("BridgeLandLamp"), 0.032, (px, 0.71, pzz), "LampGlow", group, subdiv=2)


def build_jiangan(group):
    add_lighthouse(group, "JianganLighthouse", -0.5, -0.44, y_base=FLOOR, height=1.05)
    # lantern house at lighthouse base
    add_box(uniq("LighthouseApron"), (0.58, 0.035, 0.58), (-0.5, FLOOR + 0.018, -0.44), "StoneLight", group, bevel=0.14, seg=3)
    _add_cable_bridge(group)
    # riverside path
    add_flat_path(group, "JaPath", [(-0.16, 0.92), (-0.26, 0.48), (-0.36, 0.05), (-0.42, -0.12)], width=0.13, y=FLOOR + 0.01, mat="StoneLight")
    add_flat_path(group, "JaPath2", [(0.3, 0.92), (0.1, 0.86), (-0.08, 0.86)], width=0.12, y=FLOOR + 0.01, mat="StoneLight")
    # dock at the front
    for i in range(6):
        add_box(uniq("JaDockPlank"), (0.52, 0.025, 0.075), (0.62, FLOOR + 0.025, 0.86 + i * 0.028), "WoodWarm", group, bevel=0.012, seg=1, smooth=False, weighted=False, yaw=0.05)
    add_box(uniq("JaDockBase"), (0.56, 0.045, 0.16), (0.62, FLOOR + 0.005, 0.94), "WoodDark", group, bevel=0.015, seg=1)
    # greenery
    add_broadleaf(group, 0.82, 0.15, height=1.1, radius=0.42, seed=401, base_y=FLOOR, style="willow", leaf_density=0.9)
    add_broadleaf(group, -0.82, 0.45, height=0.82, radius=0.32, seed=402, base_y=FLOOR)
    add_ginkgo(group, 0.86, -0.72, height=0.86, radius=0.3, seed=403, base_y=FLOOR, style="slim", leaf_density=0.75)
    add_reeds(group, -0.78, 0.76, height=0.34, count=7, seed=404, base_y=FLOOR + 0.02, spread=0.12)
    add_reeds(group, 0.86, 0.5, height=0.32, count=6, seed=405, base_y=FLOOR + 0.02, spread=0.1)
    add_reeds(group, -0.22, 0.94, height=0.3, count=5, seed=406, base_y=FLOOR + 0.01, spread=0.09)
    add_rocks_ring(group, -0.8, 0.55, 0.22, 0.24, count=7, size=0.055, seed=407, base_y=FLOOR + 0.008)
    add_rocks_ring(group, 0.68, 0.68, 0.2, 0.13, count=5, size=0.045, seed=408, base_y=FLOOR + 0.008)
    add_box(uniq("JaBench"), (0.4, 0.05, 0.13), (0.78, FLOOR + 0.12, 0.76), "CeramicWhite", group, bevel=0.035, seg=2, yaw=-0.15)
    for s in (-1, 1):
        add_box(uniq("JaBenchLeg"), (0.05, 0.11, 0.1), (0.78 + s * 0.14, FLOOR + 0.055, 0.76), "StoneLight", group, bevel=0.016, seg=1)
    add_shrub(group, -0.86, -0.86, radius=0.13, seed=409, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
    add_shrub(group, 0.86, 0.86, radius=0.12, seed=410, base_y=FLOOR, colors=("LeafGreen", "LeafSage"), flower="FlowerWhite")


# ---------------------------------------------------------------------------
# 05 文脉巷
# ---------------------------------------------------------------------------
def build_wenmai(group):
    # academy
    ra = add_house(group, "WenmaiAcademy", -0.38, -0.42, 0.82, 0.54, 0.46, 0.3, y_base=FLOOR, base_h=0.065,
                   wall="Plaster", roof="SlateRoof", door_x=0.12, windows_front=(-0.24,), windows_side=(-0.06,),
                   front_steps=2, ridge_ratio=0.58, roof_overhang=0.13, uplift=0.15)
    add_lantern(group, -0.62, ra["wall_top"] - 0.12, -0.13, size=0.055, cord=0.035)
    add_lantern(group, -0.02, ra["wall_top"] - 0.12, -0.13, size=0.055, cord=0.035)

    # stage
    cx, cz = 0.36, 0.4
    pt = FLOOR + 0.14
    add_box(uniq("StageBase"), (0.86, 0.14, 0.62), (cx, FLOOR + 0.07, cz), "CeramicWhite", group, bevel=0.045, seg=3)
    add_box(uniq("StageFloor"), (0.8, 0.032, 0.56), (cx, pt - 0.006, cz), "WoodWarm", group, bevel=0.025, seg=2)
    # front steps
    for i in range(2):
        add_box(uniq("StageStep"), (0.34 - i * 0.04, 0.055, 0.11), (cx, FLOOR + 0.085 - i * 0.055, cz + 0.35 + i * 0.08), "StoneLight", group, bevel=0.022, seg=2)
    # posts & frame
    for sx in (-1, 1):
        for sz in (-1, 1):
            add_box(uniq("StagePost"), (0.055, 0.64, 0.055), (cx + sx * 0.39, pt + 0.32, cz + sz * 0.28), "CeramicWhite", group, bevel=0.016, seg=2)
    add_box(uniq("StageLintelF"), (0.94, 0.075, 0.075), (cx, pt + 0.62, cz + 0.28), "WoodDark", group, bevel=0.02, seg=2)
    add_box(uniq("StageLintelB"), (0.94, 0.075, 0.075), (cx, pt + 0.62, cz - 0.28), "WoodDark", group, bevel=0.02, seg=2)
    for sx in (-1, 1):
        add_box(uniq("StageLintelS"), (0.075, 0.075, 0.63), (cx + sx * 0.39, pt + 0.62, cz), "WoodDark", group, bevel=0.02, seg=2)
    add_hip_roof(uniq("StageRoof"), 0.8, 0.62, 0.19, (cx, pt + 0.655, cz), group, mat="SlateRoof",
                 ridge_ratio=0.34, p=1.65, uplift=0.15, overhang=0.09, yaw=0.0, ribs=True, rib_density=0.16,
                 hip_ridges=True, ridge=True, ridge_mat="SlateDark", finial="Gold")
    # backdrop & curtains
    add_box(uniq("StageBackdrop"), (0.74, 0.52, 0.035), (cx, pt + 0.26, cz - 0.275), "RedLacquer", group, bevel=0.02, seg=2)
    add_curtain(group, "StageBackCurtain", cx, pt + 0.015, cz - 0.245, 0.68, 0.47, folds=5, amp=0.03, rows=5, cols=48)
    for sx in (-1, 1):
        add_curtain(group, "StageSideCurtain", cx + sx * 0.325, pt + 0.015, cz - 0.01, 0.48, 0.47, folds=2, amp=0.025, yaw=math.pi / 2, rows=4, cols=20)
    # scalloped valance
    add_curtain(group, "StageValance", cx, pt + 0.4, cz + 0.02, 0.74, 0.11, folds=7, amp=0.025, rows=2, cols=52, scallop=0.045)
    mb_trim = MeshBuilder(uniq("StageGoldTrim"), "Gold", group, smooth=True)
    mb_trim.add_tube([(cx - 0.34, pt + 0.495, cz - 0.218 + 0.03 * math.sin(i * 1.2)) for i in range(14)], 0.011, sides=5)
    mb_trim.build()
    # puppet
    px, pz = cx - 0.02, cz + 0.12
    add_cyl(uniq("PuppetRobe"), 0.052, 0.23, (px, pt + 0.135, pz), "RedLacquer", group, r_top=0.058, vertices=18, bevel=0.012)
    add_cyl(uniq("PuppetRobeTrim"), 0.075, 0.03, (px, pt + 0.04, pz), "Gold", group, r_top=0.082, vertices=18, bevel=0.01)
    add_sphere_obj(uniq("PuppetHead"), 0.062, (px, pt + 0.315, pz), "CeramicWhite", group, scale=(1, 1.08, 0.95), subdiv=2)
    add_sphere_obj(uniq("PuppetHair"), 0.064, (px, pt + 0.345, pz - 0.012), "WoodDark", group, scale=(1, 0.7, 0.95), subdiv=2)
    add_sphere_obj(uniq("PuppetHat"), 0.035, (px, pt + 0.385, pz), "Gold", group, scale=(1, 0.75, 1), subdiv=2)
    # sleeves & rods
    add_cyl(uniq("PuppetSleeve"), 0.036, 0.16, (px - 0.1, pt + 0.18, pz), "RedLacquer", group, r_top=0.045, vertices=12, bevel=0.008, rot_blender=(0, -0.85, 0))
    add_cyl(uniq("PuppetSleeve"), 0.036, 0.16, (px + 0.1, pt + 0.18, pz), "RedLacquer", group, r_top=0.045, vertices=12, bevel=0.008, rot_blender=(0, 0.85, 0))
    for sx in (-0.075, 0.075):
        add_cyl(uniq("PuppetRod"), 0.007, 0.36, (px + sx, pt + 0.02, pz + 0.09), "WoodDark", group, vertices=6, bevel=0.0, smooth=False, rot_blender=(0.2, 0, 0))
    add_sphere_obj(uniq("PuppetFaceL"), 0.008, (px - 0.022, pt + 0.33, pz + 0.058), "WoodDark", group, subdiv=1)
    add_sphere_obj(uniq("PuppetFaceR"), 0.008, (px + 0.022, pt + 0.33, pz + 0.058), "WoodDark", group, subdiv=1)

    # drum at stage left
    dx, dz = -0.16, 0.62
    add_cyl(uniq("DrumBody"), 0.125, 0.16, (dx, FLOOR + 0.21, dz), "RedLacquer", group, vertices=24, bevel=0.018)
    add_cyl(uniq("DrumHeadTop"), 0.128, 0.022, (dx, FLOOR + 0.3, dz), "CeramicInset", group, vertices=24, bevel=0.008)
    add_cyl(uniq("DrumHeadBottom"), 0.128, 0.022, (dx, FLOOR + 0.12, dz), "CeramicInset", group, vertices=24, bevel=0.008)
    for i in range(12):
        a = TAU * i / 12
        add_sphere_obj(uniq("DrumStud"), 0.012, (dx + math.cos(a) * 0.128, FLOOR + 0.3, dz + math.sin(a) * 0.128), "Gold", group, subdiv=1)
    for sx in (-1, 1):
        add_box(uniq("DrumLeg"), (0.035, 0.13, 0.035), (dx + sx * 0.1, FLOOR + 0.065, dz), "WoodDark", group, bevel=0.012, seg=1, smooth=False, weighted=False)
    add_cyl(uniq("DrumStick"), 0.01, 0.34, (dx - 0.22, FLOOR + 0.2, dz + 0.05), "WoodWarm", group, vertices=8, bevel=0.003, rot_blender=(0.4, 0.9, 0.2))
    add_cyl(uniq("DrumStick"), 0.01, 0.34, (dx + 0.23, FLOOR + 0.2, dz + 0.06), "WoodWarm", group, vertices=8, bevel=0.003, rot_blender=(-0.3, 0.8, 0.1))

    # scholar's desk, scrolls, brush
    tx, tz = -0.52, 0.62
    add_box(uniq("ScholarDesk"), (0.5, 0.05, 0.3), (tx, FLOOR + 0.24, tz), "WoodWarm", group, bevel=0.025, seg=2, yaw=0.1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            add_box(uniq("DeskLeg"), (0.045, 0.22, 0.045), (tx + sx * 0.2, FLOOR + 0.11, tz + sz * 0.11), "WoodDark", group, bevel=0.012, seg=1, smooth=False, weighted=False)
    add_cyl(uniq("Scroll"), 0.035, 0.34, (tx - 0.1, FLOOR + 0.29, tz - 0.04), "CreamFabric", group, vertices=14, bevel=0.01, rot_blender=(0.1, math.pi / 2, 0.25))
    add_cyl(uniq("Scroll"), 0.03, 0.3, (tx + 0.08, FLOOR + 0.285, tz + 0.03), "CreamFabric", group, vertices=14, bevel=0.01, rot_blender=(0, math.pi / 2, -0.18))
    add_cyl(uniq("ScrollRod"), 0.012, 0.4, (tx + 0.08, FLOOR + 0.285, tz + 0.03), "WoodDark", group, vertices=8, bevel=0.003, rot_blender=(0, math.pi / 2, -0.18))
    add_box(uniq("InkStone"), (0.13, 0.035, 0.1), (tx + 0.02, FLOOR + 0.285, tz + 0.12), "SlateDark", group, bevel=0.02, seg=2)
    add_cyl(uniq("Brush"), 0.009, 0.25, (tx - 0.2, FLOOR + 0.3, tz + 0.08), "WoodWarm", group, vertices=8, bevel=0.003, rot_blender=(0.5, math.pi / 2, 0.4))
    add_sphere_obj(uniq("BrushTip"), 0.02, (tx - 0.09, FLOOR + 0.285, tz + 0.125), "SlateDark", group, scale=(1.6, 0.6, 0.8), subdiv=1)

    # trees & garden
    add_broadleaf(group, 0.85, -0.72, height=0.98, radius=0.4, seed=501, base_y=FLOOR)
    add_ginkgo(group, -0.84, 0.38, height=0.9, radius=0.32, seed=502, base_y=FLOOR, style="slim", leaf_density=0.7)
    add_rocks_ring(group, 0.85, -0.72, 0.17, 0.17, count=5, size=0.044, seed=503, base_y=FLOOR + 0.006)
    add_shrub(group, 0.86, 0.86, radius=0.12, seed=504, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
    add_shrub(group, -0.86, -0.86, radius=0.12, seed=505, base_y=FLOOR, colors=("LeafGreen", "LeafSage"), flower="FlowerWhite")
    add_flat_path(group, "WenmaiPath", [(0.0, 0.94), (0.12, 0.86), (0.3, 0.78)], width=0.1, y=FLOOR + 0.01, mat="StoneLight")
    add_flat_path(group, "WenmaiPath2", [(-0.4, 0.9), (-0.42, 0.55), (-0.18, 0.44)], width=0.09, y=FLOOR + 0.01, mat="StoneLight")
    add_fallen_leaves(group, 0.2, 0.8, spread_x=0.42, spread_z=0.14, count=10, seed=506, base_y=FLOOR + 0.006)


# ---------------------------------------------------------------------------
# 06 烟火集
# ---------------------------------------------------------------------------
def _add_bowl(group, x, y, z, r=0.09, soup="AmberSoup", seed=0):
    add_cyl(uniq("Bowl"), r, 0.07, (x, y + 0.035, z), "CeramicWhite", group, r_top=r * 1.18, vertices=22, bevel=0.016)
    add_cyl(uniq("BowlRim"), r * 1.15, 0.016, (x, y + 0.07, z), "BlueCeramic", group, vertices=22, bevel=0.006)
    add_cyl(uniq("Soup"), r * 0.92, 0.012, (x, y + 0.064, z), "FlowerGold" if soup == "AmberSoup" else "CreamFabric", group, vertices=20, bevel=0.004)


def _add_wontons(group, x, y, z, r=0.09, seed=0):
    rng = random.Random(seed)
    for i in range(4):
        a = TAU * i / 4 + 0.4
        add_sphere_obj(uniq("Wonton"), 0.032, (x + math.cos(a) * r * 0.45, y, z + math.sin(a) * r * 0.45), "CreamFabric", group,
                       scale=(1.1, 0.8, 0.9), subdiv=1, yaw=rng.uniform(0, 3))


def build_yanhuo(group):
    # shop shell
    sx, sz = -0.2, -0.42
    r = add_house(group, "YanhuoShop", sx, sz, 0.92, 0.56, 0.47, 0.32, y_base=FLOOR, base_h=0.06,
                  wall="PlasterWarm", roof="SlateRoof", door_x=None, windows_front=(), windows_side=(-0.07,),
                  front_steps=0, ridge_ratio=0.55, roof_overhang=0.15, uplift=0.16)
    front_z = sz + 0.28
    # warm open shopfront
    add_box(uniq("ShopInterior"), (0.72, 0.32, 0.025), (sx, FLOOR + 0.06 + 0.24, front_z + 0.012), "WindowWarm", group, bevel=0.015, seg=2)
    for px in (-0.37, 0.37):
        add_box(uniq("ShopPost"), (0.05, 0.38, 0.055), (sx + px, FLOOR + 0.06 + 0.19, front_z + 0.025), "WoodDark", group, bevel=0.014, seg=2)
    add_box(uniq("ShopBeam"), (0.84, 0.055, 0.07), (sx, FLOOR + 0.06 + 0.39, front_z + 0.025), "WoodDark", group, bevel=0.016, seg=2)
    # counter
    add_box(uniq("ShopCounterBody"), (0.86, 0.26, 0.13), (sx, FLOOR + 0.17, front_z + 0.11), "WoodWarm", group, bevel=0.03, seg=2)
    add_box(uniq("ShopCounterTop"), (0.92, 0.05, 0.22), (sx, FLOOR + 0.32, front_z + 0.11), "WoodLight", group, bevel=0.025, seg=2)
    # items on the counter
    _add_bowl(group, sx - 0.25, FLOOR + 0.345, front_z + 0.12, r=0.085, soup="AmberSoup", seed=1)
    _add_bowl(group, sx - 0.03, FLOOR + 0.345, front_z + 0.12, r=0.085, seed=2)
    _add_bowl(group, sx + 0.19, FLOOR + 0.345, front_z + 0.12, r=0.08, seed=3)
    # stack of flatbreads on counter right
    add_cyl(uniq("CounterPlate"), 0.14, 0.025, (sx + 0.33, FLOOR + 0.355, front_z + 0.1), "CeramicWhite", group, vertices=22, bevel=0.01)
    add_cyl(uniq("CounterCake"), 0.115, 0.04, (sx + 0.33, FLOOR + 0.39, front_z + 0.1), "Gold", group, vertices=24, bevel=0.018)
    # jars at the shop left
    for i, (jx, jz, jh) in enumerate([(sx - 0.38, front_z + 0.18, 0.16), (sx - 0.48, front_z + 0.22, 0.2)]):
        add_cyl(uniq("Jar"), 0.06, jh, (jx, FLOOR + 0.06 + jh / 2, jz), "BlueCeramic" if i else "CeramicWhite", group, vertices=18, bevel=0.02)
        add_cyl(uniq("JarLid"), 0.055, 0.025, (jx, FLOOR + 0.06 + jh + 0.012, jz), "WoodWarm", group, vertices=18, bevel=0.01)
    # steamers at front-right on a little table
    tx, tz = 0.5, 0.22
    add_box(uniq("SteamerTable"), (0.52, 0.055, 0.46), (tx, FLOOR + 0.23, tz), "WoodWarm", group, bevel=0.03, seg=2, yaw=-0.06)
    for ox in (-0.21, 0.21):
        for oz in (-0.18, 0.18):
            add_box(uniq("SteamerLeg"), (0.045, 0.21, 0.045), (tx + ox, FLOOR + 0.105, tz + oz), "WoodDark", group, bevel=0.012, seg=1, smooth=False, weighted=False)
    base_y = FLOOR + 0.26
    for i in range(3):
        add_cyl(uniq("Steamer"), 0.168, 0.085, (tx, base_y + 0.043 + i * 0.086, tz), "Bamboo" if i % 2 == 0 else "WoodLight", group, vertices=28, bevel=0.014)
        add_cyl(uniq("SteamerBand"), 0.172, 0.022, (tx, base_y + 0.032 + i * 0.086, tz), "WoodWarm", group, vertices=28, bevel=0.008)
    add_cyl(uniq("SteamerLid"), 0.176, 0.036, (tx, base_y + 0.285, tz), "Bamboo", group, vertices=28, bevel=0.022)
    add_cyl(uniq("SteamerKnob"), 0.035, 0.03, (tx, base_y + 0.32, tz), "WoodDark", group, vertices=14, bevel=0.01)
    # top open steamer with buns visible on the side
    add_cyl(uniq("SteamerOpen"), 0.145, 0.075, (tx + 0.34, FLOOR + 0.11, tz + 0.1), "Bamboo", group, vertices=24, bevel=0.012)
    for i in range(3):
        a = TAU * i / 3 + 0.2
        add_sphere_obj(uniq("Bun"), 0.055, (tx + 0.34 + math.cos(a) * 0.06, FLOOR + 0.17, tz + 0.1 + math.sin(a) * 0.06), "CreamFabric", group, scale=(1, 0.8, 1), subdiv=2)

    # foreground table with breakfast spread
    fx, fz = -0.34, 0.5
    add_box(uniq("FoodTable"), (0.68, 0.06, 0.44), (fx, FLOOR + 0.31, fz), "CeramicInset", group, bevel=0.035, seg=2)
    for ox in (-0.28, 0.28):
        for oz in (-0.16, 0.16):
            add_cyl(uniq("FoodTableLeg"), 0.03, 0.28, (fx + ox, FLOOR + 0.14, fz + oz), "WoodWarm", group, vertices=12, bevel=0.008)
    # plate with sesame cake
    add_cyl(uniq("FoodPlate"), 0.15, 0.025, (fx - 0.18, FLOOR + 0.352, fz - 0.03), "CeramicWhite", group, vertices=24, bevel=0.01)
    add_cyl(uniq("FoodCake"), 0.122, 0.045, (fx - 0.18, FLOOR + 0.385, fz - 0.03), "Gold", group, vertices=26, bevel=0.02)
    mbs = MeshBuilder(uniq("FoodSesame"), "WoodDark", group, smooth=True)
    rng = random.Random(33)
    for k in range(18):
        a = rng.uniform(0, TAU)
        rr = rng.uniform(0, 0.085)
        mbs.add_ico((fx - 0.18 + math.cos(a) * rr, FLOOR + 0.41, fz - 0.03 + math.sin(a) * rr), (0.011, 0.007, 0.011), rng=rng, subdiv=1)
    mbs.build()
    # wonton bowl + white fruit porridge bowl
    _add_bowl(group, fx + 0.12, FLOOR + 0.345, fz + 0.02, r=0.095, soup="Broth", seed=4)
    _add_wontons(group, fx + 0.12, FLOOR + 0.415, fz + 0.02, r=0.09, seed=44)
    _add_bowl(group, fx + 0.3 - 0.03, FLOOR + 0.345, fz - 0.1, r=0.075, soup="AmberSoup", seed=5)
    # chopsticks
    for k in (-1, 1):
        add_cyl(uniq("Chopstick"), 0.006, 0.27, (fx - 0.02 + k * 0.025, FLOOR + 0.37, fz + 0.13), "WoodDark", group, vertices=6, bevel=0.0, smooth=False, rot_blender=(0.0, math.pi / 2, -0.3))
    # teapot
    add_sphere_obj(uniq("Teapot"), 0.075, (fx + 0.22, FLOOR + 0.405, fz + 0.13), "BlueCeramic", group, scale=(1, 0.9, 1), subdiv=2)
    add_cyl(uniq("TeapotLid"), 0.04, 0.025, (fx + 0.22, FLOOR + 0.475, fz + 0.13), "BlueCeramic", group, vertices=14, bevel=0.008)
    add_sphere_obj(uniq("TeapotKnob"), 0.02, (fx + 0.22, FLOOR + 0.5, fz + 0.13), "Gold", group, subdiv=1)
    add_cyl(uniq("TeapotSpout"), 0.018, 0.11, (fx + 0.3, FLOOR + 0.43, fz + 0.13), "BlueCeramic", group, r_top=0.01, vertices=12, bevel=0.005, rot_blender=(0, 0.9, 0))
    # stools
    for (ox, oz) in [(-0.76, 0.76), (-0.12, 0.86)]:
        add_cyl(uniq("Stool"), 0.1, 0.055, (ox, FLOOR + 0.22, oz), "WoodWarm", group, vertices=20, bevel=0.02)
        for k in range(3):
            a = TAU * k / 3
            add_cyl(uniq("StoolLeg"), 0.022, 0.22, (ox + math.cos(a) * 0.065, FLOOR + 0.11, oz + math.sin(a) * 0.065), "WoodDark", group, vertices=8, bevel=0.004)
    # lanterns at the shop front
    for lx in (sx - 0.38, sx + 0.38):
        add_lantern(group, lx, FLOOR + 0.47, front_z + 0.18, size=0.068, cord=0.06)
    add_lantern(group, tx, FLOOR + 0.65, tz - 0.04, size=0.055, cord=0.08)
    # hanging sign board
    add_cyl(uniq("SignPole"), 0.018, 0.5, (sx + 0.48, FLOOR + 0.6, front_z - 0.06), "WoodDark", group, vertices=10, bevel=0.004)
    add_cyl(uniq("SignArm"), 0.015, 0.32, (sx + 0.34, FLOOR + 0.82, front_z - 0.06), "WoodDark", group, vertices=8, bevel=0.003, rot_blender=(0, math.pi / 2, 0))
    add_box(uniq("SignBoard"), (0.28, 0.2, 0.035), (sx + 0.24, FLOOR + 0.69, front_z - 0.06), "RedLacquer", group, bevel=0.02, seg=2)
    add_box(uniq("SignInset"), (0.2, 0.12, 0.012), (sx + 0.24, FLOOR + 0.69, front_z - 0.04), "Gold", group, bevel=0.008, seg=1, smooth=False, weighted=False)

    # garden bits
    add_ginkgo(group, 0.83, -0.18, height=0.96, radius=0.34, seed=601, base_y=FLOOR, style="slim", leaf_density=0.8)
    add_broadleaf(group, -0.84, -0.74, height=0.98, radius=0.38, seed=602, base_y=FLOOR)
    add_rocks_ring(group, 0.83, -0.18, 0.16, 0.16, count=4, size=0.04, seed=603, base_y=FLOOR + 0.006)
    add_shrub(group, -0.86, 0.86, radius=0.12, seed=604, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
    add_shrub(group, 0.86, 0.86, radius=0.12, seed=605, base_y=FLOOR, colors=("LeafGreen", "LeafSage"), flower="FlowerWhite")
    add_flat_path(group, "YanhuoPath", [(0.0, 0.95), (0.02, 0.82), (0.36, 0.72)], width=0.12, y=FLOOR + 0.01, mat="StoneLight")
    add_reeds(group, -0.82, 0.56, height=0.26, count=4, seed=606, base_y=FLOOR + 0.01, spread=0.08)
    add_fallen_leaves(group, 0.2, 0.82, spread_x=0.44, spread_z=0.14, count=9, seed=607, base_y=FLOOR + 0.006)


# ---------------------------------------------------------------------------
# 07 根思里
# ---------------------------------------------------------------------------
def build_gensi(group):
    cx, cz = -0.05, -0.08
    # stepped plinth
    add_box(uniq("ObeliskPlinth1"), (0.86, 0.085, 0.86), (cx, FLOOR + 0.0425, cz), "StoneLight", group, bevel=0.045, seg=3)
    add_box(uniq("ObeliskPlinth2"), (0.68, 0.095, 0.68), (cx, FLOOR + 0.085 + 0.0475, cz), "CeramicWhite", group, bevel=0.04, seg=3)
    add_box(uniq("ObeliskPlinth3"), (0.5, 0.09, 0.5), (cx, FLOOR + 0.18 + 0.045, cz), "CeramicWhite", group, bevel=0.035, seg=3)
    base_y = FLOOR + 0.27
    add_cyl(uniq("ObeliskShaft"), 0.115, 1.02, (cx, base_y + 0.51, cz), "CeramicWhite", group, r_top=0.085, vertices=4, bevel=0.018, yaw=math.pi / 4)
    add_cyl(uniq("ObeliskCap"), 0.085, 0.14, (cx, base_y + 1.02 + 0.07, cz), "CeramicWhite", group, r_top=0.012, vertices=4, bevel=0.012, yaw=math.pi / 4)
    add_star(group, "ObeliskStar", cx, base_y + 0.68, cz + 0.099, size=0.068, mat="Gold", yaw=0.0)
    add_box(uniq("ObeliskInscription"), (0.14, 0.2, 0.014), (cx, base_y + 0.32, cz + 0.095), "CeramicTrim", group, bevel=0.02, seg=2)

    # ribbon loop and tails
    mbr = MeshBuilder(uniq("GensiRibbon"), "RibbonRed", group, smooth=True)
    loop_n = 46
    loop_pts = []
    for i in range(loop_n):
        t = i / (loop_n - 1)
        ang = math.radians(70) - t * TAU * 1.08
        rad = 0.37 + 0.05 * math.sin(t * TAU * 1.5)
        y = FLOOR + 0.14 + 0.17 * math.sin(t * math.pi) + 0.045 * math.sin(t * TAU * 2.4)
        loop_pts.append((cx + math.cos(ang) * rad, y, cz + math.sin(ang) * rad))
    mbr.add_ribbon(loop_pts, width=0.155, thickness=0.018, width_dir="vertical", taper=lambda t: 0.86 + 0.14 * math.sin(t * math.pi))
    tail1 = catmull([loop_pts[0], (cx - 0.25, FLOOR + 0.11, cz + 0.5), (cx - 0.5, FLOOR + 0.06, cz + 0.57), (cx - 0.7, FLOOR + 0.055, cz + 0.45)], per_seg=5)
    mbr.add_ribbon([tuple(p) for p in tail1], width=0.155, thickness=0.018, width_dir="vertical", taper=lambda t: 0.9 - 0.38 * t)
    tail2 = catmull([loop_pts[-1], (cx + 0.28, FLOOR + 0.1, cz + 0.5), (cx + 0.48, FLOOR + 0.055, cz + 0.58), (cx + 0.68, FLOOR + 0.05, cz + 0.48)], per_seg=5)
    mbr.add_ribbon([tuple(p) for p in tail2], width=0.155, thickness=0.018, width_dir="vertical", taper=lambda t: 0.88 - 0.36 * t)
    mbr.build()

    # cypress grove
    for (tx, tz, th, tr, sd) in [(-0.82, -0.64, 1.28, 0.25, 701), (-0.16, -0.86, 1.08, 0.22, 702), (0.64, -0.72, 1.18, 0.24, 703),
                                 (-0.86, 0.3, 1.06, 0.22, 704), (0.79, 0.28, 1.12, 0.23, 705)]:
        add_cypress(group, tx, tz, height=th, radius=tr, seed=sd, base_y=FLOOR)
        add_rocks_ring(group, tx, tz, tr * 0.82, tr * 0.82, count=4, size=0.044, seed=sd + 50, base_y=FLOOR + 0.006)
    # curved stone path from the front
    add_flat_path(group, "GensiPath", [(-0.34, 0.96), (-0.18, 0.74), (cx, 0.5), (cx, 0.38)], width=0.2, y=FLOOR + 0.012, mat="StoneLight")
    add_flat_path(group, "GensiPath2", [(0.42, 0.94), (0.3, 0.72), (0.14, 0.54), (cx + 0.1, 0.36)], width=0.14, y=FLOOR + 0.012, mat="StoneLight")
    # long-life lamps
    for (lx, lz) in [(-0.46, 0.72), (0.36, 0.74), (-0.86, 0.04), (0.8, 0.02)]:
        add_cyl(uniq("GensiLampBase"), 0.055, 0.16, (lx, FLOOR + 0.08, lz), "StoneLight", group, vertices=14, bevel=0.015)
        add_sphere_obj(uniq("GensiLampGlow"), 0.052, (lx, FLOOR + 0.2, lz), "LampGlow", group, scale=(0.9, 1.05, 0.9), subdiv=2)
        add_cyl(uniq("GensiLampCap"), 0.065, 0.03, (lx, FLOOR + 0.26, lz), "StoneLight", group, vertices=14, bevel=0.01)
    add_shrub(group, 0.88, 0.88, radius=0.13, seed=711, base_y=FLOOR, colors=("LeafPine", "LeafSage"), flower="FlowerGold")
    add_shrub(group, -0.88, 0.86, radius=0.12, seed=712, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerWhite")
    add_rocks_ring(group, -0.5, 0.5, 0.22, 0.2, count=5, size=0.05, seed=713, base_y=FLOOR + 0.006)
    add_rocks_ring(group, 0.48, 0.55, 0.2, 0.17, count=5, size=0.05, seed=714, base_y=FLOOR + 0.006)
    add_fallen_leaves(group, 0.0, 0.6, spread_x=0.45, spread_z=0.2, count=8, seed=715, base_y=FLOOR + 0.006)


# ---------------------------------------------------------------------------
# Center plaza
# ---------------------------------------------------------------------------
def build_center(group):
    cx, cz = 0.0, 0.0
    # circular plaza + brass inlays
    add_cyl(uniq("CenterPlaza"), 0.955, 0.1, (cx, FLOOR + 0.05, cz), "CeramicInset", group, vertices=64, bevel=0.025)
    for rad, tube in ((0.91, 0.022), (0.41, 0.016)):
        ring = [(cx + math.cos(TAU * i / 72) * rad, FLOOR + 0.104, cz + math.sin(TAU * i / 72) * rad) for i in range(72)]
        add_tube_obj(uniq("CenterInlay"), ring, tube, "BrassLine", group, sides=6, closed=True)
    # ring-shaped reflecting pool
    outer, inner = 0.72, 0.43
    n = 64
    mbw = MeshBuilder("Water_CenterPool", "WaterPlaceholder", group, smooth=False, recalc=True)
    vs = []
    for i in range(n):
        a = TAU * i / n
        vs.append((cx + math.cos(a) * inner, FLOOR + 0.104, cz + math.sin(a) * inner))
        vs.append((cx + math.cos(a) * outer, FLOOR + 0.104, cz + math.sin(a) * outer))
    fs = []
    for i in range(n):
        a = 2 * i
        b = 2 * ((i + 1) % n)
        fs.append((a, a + 1, b + 1, b))
    mbw.add(vs, fs)
    mbw.build()
    # planter
    add_cyl(uniq("CenterPlanter"), 0.39, 0.17, (cx, FLOOR + 0.085, cz), "CeramicWhite", group, vertices=48, bevel=0.03)
    add_cyl(uniq("CenterSoil"), 0.34, 0.04, (cx, FLOOR + 0.17, cz), "TrunkDark", group, vertices=48, bevel=0.02)
    ring = [(cx + math.cos(TAU * i / 64) * 0.41, FLOOR + 0.19, cz + math.sin(TAU * i / 64) * 0.41) for i in range(64)]
    add_tube_obj(uniq("CenterRim"), ring, 0.028, "StoneLight", group, sides=8, closed=True)
    # central ginkgo as a separate scalable group
    cg = new_group("CenterGinkgo", group, loc=(0, FLOOR + 0.17, 0))
    add_ginkgo(cg, 0.0, 0.0, height=2.28, radius=0.84, seed=901, base_y=0.0, leaf_density=1.25, trunk_radius=0.12)
    # benches
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        bx, bz = cx + math.cos(a) * 0.86, cz + math.sin(a) * 0.86
        add_box(uniq("CenterBench"), (0.38, 0.045, 0.12), (bx, FLOOR + 0.15, bz), "CeramicWhite", group, bevel=0.03, seg=2, yaw=-a + math.pi / 2)
        add_box(uniq("CenterBenchLeg"), (0.28, 0.08, 0.075), (bx, FLOOR + 0.09, bz), "StoneLight", group, bevel=0.02, seg=2, yaw=-a + math.pi / 2)
    # low lamps
    for i in range(4):
        a = i * math.pi / 2
        lx, lz = cx + math.cos(a) * 0.84, cz + math.sin(a) * 0.84
        add_cyl(uniq("CenterLampBase"), 0.035, 0.07, (lx, FLOOR + 0.13, lz), "Brass", group, vertices=12, bevel=0.01)
        add_sphere_obj(uniq("CenterLamp"), 0.042, (lx, FLOOR + 0.19, lz), "LampGlow", group, scale=(1, 1.2, 1), subdiv=2)
    # corner gardens
    for (sx2, sz2, seed) in [(-0.87, -0.87, 811), (0.87, -0.87, 812), (-0.87, 0.87, 813), (0.87, 0.87, 814)]:
        add_shrub(group, sx2, sz2, radius=0.12, seed=seed, base_y=FLOOR, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
        add_rocks_ring(group, sx2 * 0.82, sz2 * 0.82, 0.13, 0.13, count=3, size=0.035, seed=seed + 20, base_y=FLOOR + 0.005)
    add_fallen_leaves(group, cx, cz, spread_x=0.8, spread_z=0.8, count=36, seed=821, base_y=FLOOR + 0.115, avoid=[(0, 0, 0.42)])
    add_flat_path(group, "CenterPath", [(0.0, 0.99), (0.0, 0.94)], width=0.22, y=FLOOR + 0.012, mat="StoneLight")


def build_park(group):
    # lawn
    add_box(uniq("ParkLawn"), (1.86, 0.035, 1.86), (0, FLOOR + 0.018, 0), "ParkLawn", group, bevel=0.16, seg=3)
    # winding path
    add_flat_path(group, "ParkPath", [(-0.82, 0.78), (-0.4, 0.42), (0.0, 0.06), (0.4, -0.34), (0.84, -0.78)], width=0.15, y=FLOOR + 0.043, mat="Sandstone", thickness=0.018)
    # pond
    add_pond(group, "Water_ParkPond", -0.32, 0.28, 0.29, 0.22, y=FLOOR + 0.053)
    add_rocks_ring(group, -0.32, 0.28, 0.31, 0.24, count=9, size=0.048, seed=911, base_y=FLOOR + 0.045)
    for i, (sx, sz) in enumerate([(-0.4, 0.33), (-0.25, 0.27), (-0.12, 0.22)]):
        add_box(uniq("ParkPondStep"), (0.12, 0.032, 0.095), (sx, FLOOR + 0.072, sz), "StoneLight", group, bevel=0.03, seg=2, yaw=0.3 + i * 0.3)
    # trees
    add_broadleaf(group, 0.56, -0.42, height=1.15, radius=0.46, seed=912, base_y=FLOOR + 0.03)
    add_ginkgo(group, -0.6, -0.56, height=1.12, radius=0.42, seed=913, base_y=FLOOR + 0.03, style="slim", leaf_density=0.85)
    add_broadleaf(group, 0.38, 0.66, height=0.86, radius=0.35, seed=914, base_y=FLOOR + 0.03)
    add_rocks_ring(group, 0.56, -0.42, 0.18, 0.18, count=5, size=0.044, seed=915, base_y=FLOOR + 0.035)
    add_rocks_ring(group, -0.6, -0.56, 0.18, 0.18, count=4, size=0.042, seed=916, base_y=FLOOR + 0.035)
    # modern white ring sculpture
    scx, scz = 0.54, 0.16
    add_cyl(uniq("ParkSculptBase"), 0.2, 0.07, (scx, FLOOR + 0.08, scz), "CeramicWhite", group, vertices=28, bevel=0.02)
    mb_ring = MeshBuilder(uniq("ParkSculptRing"), "CeramicWhite", group, smooth=True)
    yaw = 0.55
    ring_pts = []
    for i in range(36):
        a = TAU * i / 36
        lx, ly = math.cos(a) * 0.14, 0.22 + math.sin(a) * 0.14
        rx = lx * math.cos(yaw)
        rz = -lx * math.sin(yaw)
        ring_pts.append((scx + rx, FLOOR + ly, scz + rz))
    mb_ring.add_tube(ring_pts, 0.032, sides=8, closed=True)
    mb_ring.build()
    # benches & lamps
    for (bx, bz, byaw) in [(-0.24, 0.64, 0.5), (0.46, -0.68, -0.3)]:
        add_box(uniq("ParkBench"), (0.4, 0.045, 0.13), (bx, FLOOR + 0.14, bz), "CeramicWhite", group, bevel=0.03, seg=2, yaw=byaw)
        add_box(uniq("ParkBenchLeg"), (0.3, 0.07, 0.08), (bx, FLOOR + 0.08, bz), "StoneLight", group, bevel=0.02, seg=2, yaw=byaw)
    # reeds, flowers, shrubs
    add_reeds(group, -0.62, 0.45, height=0.32, count=7, seed=917, base_y=FLOOR + 0.045, spread=0.11)
    add_reeds(group, -0.03, 0.42, height=0.28, count=6, seed=918, base_y=FLOOR + 0.045, spread=0.1)
    add_shrub(group, 0.86, 0.82, radius=0.14, seed=919, base_y=FLOOR + 0.03, colors=("LeafSage", "LeafGreen"), flower="FlowerGold")
    add_shrub(group, -0.85, -0.82, radius=0.14, seed=920, base_y=FLOOR + 0.03, colors=("LeafGreen", "LeafDeep"), flower="FlowerWhite")
    add_shrub(group, -0.78, 0.86, radius=0.11, seed=921, base_y=FLOOR + 0.03, colors=("LeafSage", "LeafDeep"), flower="FlowerGold")
    add_fallen_leaves(group, -0.6, -0.5, spread_x=0.3, spread_z=0.26, count=12, seed=922, base_y=FLOOR + 0.04)
