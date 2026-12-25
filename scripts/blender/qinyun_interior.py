"""
琴韵坊「进入街区」内景 —— Blender 场景构建、GLB 导出

依据 docs/assets/interior/qinyun-board.png（Doubao-Seedream-5.5，1536×1024）
和由它提取的制作规格：
  - 白墙灰瓦两层制琴工坊，正面敞开，暖光室内；
  - 右侧木构檐廊工作台、悬挂的琴身、木料与漆罐；
  - 左侧提琴/大提琴轮廓浅青水池 + 石拱桥；
  - 中前方琥珀色提琴雕塑与圆形石台（主体可交互的「当地特色产物」）；
  - 白墙月洞门、金黄银杏、湿石广场、暖色灯笼。
坐标约定与先前城市建模一致：x 右、y 高、z 朝镜头；V() 转为 Blender 坐标。

运行：
  python scripts/blender/mcp_call.py --code-file scripts/blender/qinyun_interior.py
或后台快速调试：
  blender --background --factory-startup --python scripts/blender/qinyun_interior.py
"""
import bpy
import bmesh
import math
import random
import os
import sys
import time
import traceback

ROOT = r"C:\Users\shee_\OneDrive\Desktop\AdobeAI\家乡文创和AI"
BL = os.path.join(ROOT, "scripts", "blender")
if BL not in sys.path:
    sys.path.insert(0, BL)
# 允许在同一个 Blender 会话中通过 MCP 反复执行本文件
for _m in list(sys.modules):
    if _m in ("tx_helpers", "tx_common", "tx_districts"):
        del sys.modules[_m]

from mathutils import Vector
from tx_helpers import (
    clear_scene, make_materials, new_group, add_box, add_cyl, add_sphere_obj, add_tube_obj,
    add_hip_roof, MeshBuilder, catmull, add_ginkgo, add_broadleaf, add_cypress, add_shrub,
    add_rock, add_rocks_ring, add_reeds, add_fallen_leaves, set_active, TAU,
)
from tx_common import (
    uniq, add_violin, add_violin_lake, add_arch_bridge, add_lantern,
)

T0 = time.time()
FLOOR = 0.065
ROOT_NAME = "QinyunInterior"


def log(msg):
    print(f"[interior {time.time() - T0:6.1f}s] {msg}")


# ---------------------------------------------------------------------------
# Small scale-specific builders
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
    """Perimeter / courtyard wall with stone footing and tiled cap."""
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


# ---------------------------------------------------------------------------
# Ground / paving
# ---------------------------------------------------------------------------
def build_ground(root):
    # warm ceramic plinth + dark grout underlay + individually laid stone slabs
    add_box("QyGroundBase", (12.95, 0.36, 11.0), (0, -0.18, 0), "CeramicBase", root, bevel=0.32, seg=4)
    add_box("QyGroundDeck", (12.55, 0.04, 10.65), (0, -0.005, 0), "StoneGray", root, bevel=0.18, seg=3)
    # thin brass edge line around the plinth top
    for (w, d, x, z) in [(12.3, 0.018, 0, 5.22), (12.3, 0.018, 0, -5.22),
                          (0.018, 10.45, 6.17, 0), (0.018, 10.45, -6.17, 0)]:
        add_box(uniq("QyGroundInlay"), (w, 0.014, d), (x, 0.016, z), "BrassLine", root, bevel=0.006, seg=1, smooth=False, weighted=False)
    # paving joints: 11 x 10 slabs with alternating warm stones
    rng = random.Random(515)
    mb_light = MeshBuilder(uniq("QyPavingLight"), "StoneLight", root, smooth=False)
    mb_warm = MeshBuilder(uniq("QyPavingWarm"), "Sandstone", root, smooth=False)
    cols, rows = 11, 10
    for i in range(cols):
        x = -5.6 + i * 1.12
        for j in range(rows):
            z = -4.8 + j * 1.0667
            mb = mb_warm if ((i * 3 + j * 5 + (1 if i == 0 else 0)) % 7 == 0) else mb_light
            mb.add_box_solid((x, 0.0335, z), (1.045, 0.063, 0.985), yaw=rng.uniform(-0.012, 0.012), bevel=0.022)
    mb_light.build()
    mb_warm.build()
    # a broad circular inlay under the violin plinth (echoes the product display)
    add_cyl(uniq("QyPlazaDisc"), 1.55, 0.05, (1.15, FLOOR + 0.018, 0.8), "StoneGray", root, vertices=56, bevel=0.02)
    add_cyl(uniq("QyPlazaDiscTop"), 1.37, 0.032, (1.15, FLOOR + 0.05, 0.8), "CeramicTrim", root, vertices=56, bevel=0.02)
    ring = [(1.15 + math.cos(TAU * i / 64) * 1.46, FLOOR + 0.068, 0.8 + math.sin(TAU * i / 64) * 1.46) for i in range(64)]
    add_tube_obj(uniq("QyPlazaBrass"), ring, 0.032, "BrassLine", root, sides=7, closed=True)
    # low circular stepping line toward the atelier steps
    for i in range(5):
        x = 0.3 - i * 0.05
        add_box(uniq("QyPathStep"), (1.25 - i * 0.06, 0.022, 0.24), (x, FLOOR + 0.08, 1.8 + i * 0.42), "StoneLight", root, bevel=0.1, seg=2, yaw=(-0.04) ** i)


# ---------------------------------------------------------------------------
# Two-storey violin atelier
# ---------------------------------------------------------------------------
def build_atelier(root):
    x0, z0 = 0.2, -2.2
    w, d = 4.35, 2.25
    front_z, back_z = z0 + d / 2, z0 - d / 2
    left, right = x0 - w / 2, x0 + w / 2
    bx = 0.25
    by = FLOOR + 0.22
    gh, uh = 1.35, 1.15
    upper_base = by + gh
    top = upper_base + uh

    # stone plinth + front steps
    add_box(uniq("QyAtelierPlinth"), (w + 0.64, 0.22, d + 0.64), (x0, FLOOR + 0.11, z0), "StoneLight", root, bevel=0.055, seg=3)
    for i, (step_h, zoff, ww) in enumerate([(0.115, 0.25, 2.25), (0.08, 0.44, 2.42), (0.045, 0.62, 2.6)]):
        add_box(uniq("QyAtelierStep"), (ww, step_h, 0.25), (bx, FLOOR + step_h / 2, front_z + zoff), "StoneLight", root, bevel=0.03, seg=2)
    add_box(uniq("QyAtelierThreshold"), (2.2, 0.06, 0.32), (bx, by + 0.02, front_z + 0.12), "CeramicWhite", root, bevel=0.025, seg=2)

    # ground-floor walls: back / two sides / two front piers (centre bay left open)
    add_box(uniq("QyAtelierBack"), (w, gh, 0.16), (x0, by + gh / 2, back_z + 0.08), "Plaster", root, bevel=0.03, seg=2)
    add_box(uniq("QyAtelierSideL"), (0.16, gh, d), (left + 0.08, by + gh / 2, z0), "Plaster", root, bevel=0.03, seg=2)
    add_box(uniq("QyAtelierSideR"), (0.16, gh, d), (right - 0.08, by + gh / 2, z0), "Plaster", root, bevel=0.03, seg=2)
    bay_l, bay_r = -0.8, 1.3
    lp_w = bay_l - left
    rp_w = right - bay_r
    add_box(uniq("QyAtelierPierL"), (lp_w, gh, 0.18), (left + lp_w / 2, by + gh / 2, front_z - 0.09), "Plaster", root, bevel=0.03, seg=2)
    add_box(uniq("QyAtelierPierR"), (rp_w, gh, 0.18), (right - rp_w / 2, by + gh / 2, front_z - 0.09), "Plaster", root, bevel=0.03, seg=2)
    # warm windows in the piers
    window_front(root, "QyAtelierPierWinL", left + lp_w / 2, by + 0.82, front_z, 0.54, 0.7, cols=2, rows=2)
    window_front(root, "QyAtelierPierWinR", right - rp_w / 2, by + 0.82, front_z, 0.5, 0.7, cols=2, rows=2)

    # timber at ground floor: base / shop posts / lintel / bay frame
    _beam("QyAtelierGFBaseBeam", (w + 0.08, 0.16, 0.2), (x0, by + 0.11, front_z + 0.01), root)
    for px in (bay_l, bx, bay_r):
        add_box(uniq("QyAtelierShopPost"), (0.14, gh + 0.06, 0.15), (px, by + (gh + 0.06) / 2, front_z - 0.01), "WoodDark", root, bevel=0.022, seg=2)
    add_box(uniq("QyAtelierBayLintel"), (bay_r - bay_l + 0.42, 0.17, 0.22), (bx, by + gh - 0.06, front_z - 0.01), "WoodDark", root, bevel=0.025, seg=2)
    add_box(uniq("QyAtelierBayInnerBeam"), (bay_r - bay_l, 0.12, 0.12), (bx, by + 0.1, front_z - 0.05), "WoodDark", root, bevel=0.018, seg=2)
    # little wood corbels under the lintel
    for px in (bay_l, bay_r):
        for s in (-1, 1):
            add_box(uniq("QyAtelierCorbel"), (0.1, 0.14, 0.32), (px + s * 0.16, by + gh - 0.18, front_z + 0.02), "WoodWarm", root, bevel=0.018, seg=2)

    # interior floor and glowing workshop back wall
    add_box(uniq("QyAtelierFloor"), (w - 0.34, 0.05, d - 0.2), (x0, by + 0.035, z0 - 0.02), "WoodWarm", root, bevel=0.02, seg=2)
    glow_z = back_z + 0.23
    add_box(uniq("QyAtelierGlowWall"), (w - 0.9, 1.0, 0.06), (x0, by + 0.63, glow_z), "WindowWarm", root, bevel=0.025, seg=2)
    # wood framing of the warm wall
    for px in (x0 - 1.62, x0 - 0.55, x0 + 0.55, x0 + 1.62):
        add_box(uniq("QyAtelierGlowFrame"), (0.1, 1.03, 0.1), (px, by + 0.63, glow_z + 0.02), "WoodDark", root, bevel=0.016, seg=2)
    add_box(uniq("QyAtelierGlowTop"), (3.35, 0.1, 0.12), (x0, by + 1.15, glow_z + 0.02), "WoodDark", root, bevel=0.02, seg=2)
    # shelves against the glowing wall
    for sy, sw in ((by + 0.36, 2.8), (by + 0.94, 2.65)):
        add_box(uniq("QyAtelierShelf"), (sw, 0.07, 0.34), (x0, sy, glow_z + 0.28), "WoodWarm", root, bevel=0.02, seg=2)
    # back workbench
    add_box(uniq("QyAtelierBenchTop"), (2.7, 0.11, 0.62), (x0, by + 0.56, back_z + 0.68), "WoodWarm", root, bevel=0.03, seg=2)
    for (lx, lz) in ((x0 - 1.15, back_z + 0.42), (x0 + 1.15, back_z + 0.42), (x0 - 1.15, back_z + 0.93), (x0 + 1.15, back_z + 0.93)):
        add_box(uniq("QyAtelierBenchLeg"), (0.12, 0.52, 0.12), (lx, by + 0.26, lz), "WoodDark", root, bevel=0.018, seg=2)
    # work-in-progress violin body, wood blocks and jars on the bench
    add_box(uniq("QyAtelierViolinBlank"), (0.24, 0.08, 0.74), (x0 - 0.25, by + 0.65, back_z + 0.68), "WoodLight", root, bevel=0.075, seg=3, yaw=0.18)
    add_box(uniq("QyAtelierViolinBlank2"), (0.17, 0.07, 0.62), (x0 + 0.36, by + 0.64, back_z + 0.69), "WoodWarm", root, bevel=0.06, seg=3, yaw=-0.1)
    for k, (jx, jh) in enumerate(((x0 + 0.92, 0.24), (x0 + 1.1, 0.19))):
        add_cyl(uniq("QyAtelierJar"), 0.085, jh, (jx, by + 0.615 + jh / 2, back_z + 0.66), "BlueCeramic" if k % 2 == 0 else "CeramicWhite", root, vertices=18, bevel=0.02)
        add_cyl(uniq("QyAtelierJarLid"), 0.075, 0.03, (jx, by + 0.615 + jh + 0.015, back_z + 0.66), "WoodWarm", root, vertices=18, bevel=0.012)
    # hanging violins on the warm wall
    for vx, vs in ((x0 - 0.85, 0.36), (x0 + 0.83, 0.32)):
        add_violin(root, uniq("QyAtelierHangViolin"), (vx, by + 1.01, back_z + 0.42), scale=vs, yaw=0.0, lean=0.0,
                   body_mat="ViolinAmber", dark_mat="ViolinDark", strings=False, rim=True)
    # warm ceiling lamps inside the shop
    for lx in (x0 - 0.62, x0 + 0.62):
        add_cyl(uniq("QyAtelierLampCord"), 0.012, 0.24, (lx, by + 1.25, z0 + 0.05), "WoodDark", root, vertices=6, bevel=0.0, smooth=False)
        add_sphere_obj(uniq("QyAtelierLamp"), 0.085, (lx, by + 1.08, z0 + 0.05), "LampGlow", root, scale=(1, 1.12, 1), subdiv=2)
        add_cyl(uniq("QyAtelierLampCap"), 0.06, 0.04, (lx, by + 1.19, z0 + 0.05), "Brass", root, vertices=12, bevel=0.01)
    # small stools and clutter
    for (sx2, sz2) in ((x0 + 1.0, back_z + 1.0), (x0 - 0.8, back_z + 0.85)):
        add_cyl(uniq("QyAtelierStool"), 0.22, 0.08, (sx2, by + 0.32, sz2), "WoodWarm", root, vertices=18, bevel=0.025)
        for k in range(3):
            a = TAU * k / 3 + 0.3
            add_cyl(uniq("QyAtelierStoolLeg"), 0.035, 0.3, (sx2 + math.cos(a) * 0.14, by + 0.15, sz2 + math.sin(a) * 0.14), "WoodDark", root, vertices=8, bevel=0.006)

    # upper floor white walls
    add_box(uniq("QyAtelierUpper"), (w, uh, d), (x0, upper_base + uh / 2, z0), "Plaster", root, bevel=0.035, seg=2)
    _beam("QyAtelierUpperBase", (w + 0.1, 0.14, 0.18), (x0, upper_base + 0.07, front_z + 0.02), root)
    _beam("QyAtelierUpperTop", (w + 0.14, 0.13, 0.20), (x0, top - 0.08, front_z + 0.02), root)
    _beam("QyAtelierUpperSideBeam", (0.18, 0.13, d + 0.08), (right + 0.02, upper_base + 0.07, z0), root)
    _beam("QyAtelierUpperSideTop", (0.18, 0.13, d + 0.08), (right + 0.02, top - 0.08, z0), root)
    # upper front windows and side windows (lattice, warm glass)
    window_front(root, "QyAtelierUpperWinL", -0.55, upper_base + 0.64, front_z, 0.82, 0.6, cols=3, rows=2)
    window_front(root, "QyAtelierUpperWinR", 1.16, upper_base + 0.64, front_z, 0.82, 0.6, cols=3, rows=2)
    window_side(root, "QyAtelierSideWinA", right, upper_base + 0.64, -2.55, 0.5, 0.55, cols=2, rows=2)
    window_side(root, "QyAtelierSideWinB", right, upper_base + 0.64, -1.62, 0.48, 0.55, cols=2, rows=2)
    # hanging violins on the upper white wall (left & right margins)
    for vx in (-1.46, 2.05):
        add_violin(root, uniq("QyAtelierFacadeViolin"), (vx, upper_base + 0.62, front_z + 0.09), scale=0.45, yaw=0.0, lean=0.0,
                   body_mat="WoodWarm", dark_mat="WoodDark", strings=False, rim=True)

    # balcony: timber deck, posts, rails and balusters
    add_box(uniq("QyBalconyDeck"), (w + 0.26, 0.09, 0.58), (x0, upper_base + 0.045, front_z + 0.29), "WoodWarm", root, bevel=0.03, seg=2)
    add_box(uniq("QyBalconyEdge"), (w + 0.3, 0.12, 0.1), (x0, upper_base + 0.045, front_z + 0.59), "WoodDark", root, bevel=0.02, seg=2)
    for px in (left - 0.06, bx, right + 0.06):
        add_box(uniq("QyBalconyPost"), (0.12, 0.62, 0.12), (px, upper_base + 0.38, front_z + 0.57), "WoodDark", root, bevel=0.02, seg=2)
    add_box(uniq("QyBalconyRailTop"), (w + 0.35, 0.095, 0.11), (x0, upper_base + 0.69, front_z + 0.57), "WoodDark", root, bevel=0.022, seg=2)
    add_box(uniq("QyBalconyRailBottom"), (w + 0.1, 0.07, 0.08), (x0, upper_base + 0.11, front_z + 0.57), "WoodDark", root, bevel=0.018, seg=2)
    n_bal = 17
    for i in range(n_bal):
        px = left + 0.12 + (w - 0.24) * i / (n_bal - 1)
        add_box(uniq("QyBalconyBaluster"), (0.038, 0.53, 0.038), (px, upper_base + 0.4, front_z + 0.57), "WoodWarm", root, bevel=0.012, seg=1, smooth=False, weighted=False)
    # brackets under balcony
    for px in (left + 0.35, bx, right - 0.35):
        add_box(uniq("QyBalconyBracket"), (0.13, 0.26, 0.34), (px, upper_base - 0.14, front_z + 0.16), "WoodDark", root, bevel=0.02, seg=2)

    # big curved tile roof
    add_hip_roof(uniq("QyAtelierRoof"), w, d, 1.28, (x0, top, z0), root, mat="SlateRoof",
                 ridge_ratio=0.56, p=1.65, uplift=0.43, overhang=0.36, thickness=0.075,
                 yaw=0.0, ribs=True, rib_density=0.23, hip_ridges=True, ridge=True,
                 ridge_mat="SlateDark", finial="Gold", nx=30, nz=22)
    # eave brackets (repeated small timber blocks under the roof edge)
    for i in range(9):
        px = left + 0.2 + (w - 0.4) * i / 8
        add_box(uniq("QyAtelierEaveBracket"), (0.16, 0.12, 0.36), (px, top + 0.1, front_z + 0.3), "WoodWarm", root, bevel=0.02, seg=2)


# ---------------------------------------------------------------------------
# Side timber shed / workbench / wood stock
# ---------------------------------------------------------------------------
def build_shed(root):
    cx, cz = 3.55, -1.15
    w, d = 2.25, 1.8
    fy = FLOOR + 0.08
    add_box(uniq("QyShedBase"), (w + 0.25, 0.08, d + 0.25), (cx, FLOOR + 0.04, cz), "StoneLight", root, bevel=0.045, seg=2)
    # posts
    px_l, px_r = cx - w / 2 + 0.08, cx + w / 2 - 0.08
    pz_b, pz_f = cz - d / 2 + 0.08, cz + d / 2 - 0.08
    for px in (px_l, px_r):
        for pz in (pz_b, pz_f):
            add_box(uniq("QyShedPost"), (0.13, 1.95, 0.13), (px, fy + 0.975, pz), "WoodDark", root, bevel=0.022, seg=2)
            add_box(uniq("QyShedPostBase"), (0.22, 0.10, 0.22), (px, fy + 0.05, pz), "StoneLight", root, bevel=0.03, seg=2)
    # back wall: plaster lower + horizontal wood boards
    add_box(uniq("QyShedBack"), (w - 0.16, 0.85, 0.1), (cx, fy + 0.425, pz_b), "PlasterWarm", root, bevel=0.025, seg=2)
    for k in range(4):
        add_box(uniq("QyShedBackSlat"), (w - 0.28, 0.14, 0.055), (cx, fy + 0.96 + k * 0.21, pz_b + 0.06), "WoodWarm", root, bevel=0.018, seg=2)
    for px in (px_l, px_r):
        add_box(uniq("QyShedSideRail"), (0.08, 0.12, d - 0.2), (px, fy + 1.86, cz), "WoodDark", root, bevel=0.018, seg=2)
    # roof
    add_hip_roof(uniq("QyShedRoof"), w, d, 0.62, (cx, fy + 1.95, cz), root, mat="SlateRoof",
                 ridge_ratio=0.46, p=1.6, uplift=0.27, overhang=0.22, thickness=0.06,
                 yaw=0.0, ribs=True, rib_density=0.25, hip_ridges=True, ridge=True,
                 ridge_mat="SlateDark", nx=22, nz=16)
    # workbench along the back
    bench_z = cz - 0.42
    add_box(uniq("QyShedBenchTop"), (w - 0.35, 0.12, 0.72), (cx, fy + 0.86, bench_z), "WoodWarm", root, bevel=0.035, seg=2)
    for lx in (cx - w / 2 + 0.36, cx + w / 2 - 0.36):
        for lz in (bench_z - 0.25, bench_z + 0.25):
            add_box(uniq("QyShedBenchLeg"), (0.12, 0.8, 0.12), (lx, fy + 0.42, lz), "WoodDark", root, bevel=0.02, seg=2)
    add_box(uniq("QyShedBenchLower"), (w - 0.55, 0.06, 0.52), (cx, fy + 0.25, bench_z), "WoodWarm", root, bevel=0.02, seg=2)
    # work-in-progress violin blank, tools & jars on the bench
    add_box(uniq("QyShedBlank"), (0.23, 0.07, 0.7), (cx - 0.34, fy + 0.955, bench_z + 0.02), "WoodLight", root, bevel=0.07, seg=3, yaw=-0.16)
    add_box(uniq("QyShedBlank2"), (0.2, 0.065, 0.6), (cx + 0.34, fy + 0.95, bench_z - 0.02), "WoodWarm", root, bevel=0.06, seg=3, yaw=0.22)
    add_cyl(uniq("QyShedMalletHead"), 0.085, 0.22, (cx + 0.05, fy + 0.99, bench_z - 0.16), "WoodWarm", root, vertices=18, bevel=0.025, rot_blender=(0, math.pi / 2, 0.2))
    add_cyl(uniq("QyShedMalletHandle"), 0.026, 0.42, (cx + 0.05, fy + 1.12, bench_z - 0.16), "WoodDark", root, vertices=10, bevel=0.006, rot_blender=(0.1, 0, 0.3))
    for k, (jx, jz2, jh, jm) in enumerate(((cx - 0.88, bench_z + 0.2, 0.25, "BlueCeramic"), (cx - 0.7, bench_z + 0.15, 0.19, "CeramicWhite"), (cx + 0.82, bench_z + 0.19, 0.22, "Terracotta"))):
        add_cyl(uniq("QyShedJar"), 0.085, jh, (jx, fy + 0.92 + jh / 2, jz2), jm, root, vertices=18, bevel=0.022)
        add_cyl(uniq("QyShedJarLid"), 0.072, 0.028, (jx, fy + 0.92 + jh + 0.014, jz2), "WoodWarm", root, vertices=18, bevel=0.01)
    # tools hanging on the back wall (simple wooden/steel implements)
    for k, tx in enumerate((cx - 0.65, cx - 0.35, cx + 0.35, cx + 0.65)):
        add_cyl(uniq("QyShedToolHandle"), 0.018, 0.42 + (k % 2) * 0.12, (tx, fy + 1.45, pz_b + 0.12), "WoodDark", root, vertices=8, bevel=0.005, rot_blender=(0.25, 0, 0.15))
        add_box(uniq("QyShedToolHead"), (0.13 + (k % 2) * 0.05, 0.045, 0.05), (tx, fy + 1.22, pz_b + 0.19), "MetalGray", root, bevel=0.012, seg=1, smooth=False, weighted=False)
    # hanging violin bodies
    for vx, vs in ((cx - 0.48, 0.42), (cx + 0.48, 0.4)):
        add_violin(root, uniq("QyShedHanging"), (vx, fy + 1.62, pz_b + 0.23), scale=vs, yaw=0.0, lean=0.0,
                   body_mat="WoodLight", dark_mat="WoodDark", strings=False, rim=True)
    # stacked wood planks at the front-left of the shed
    for i in range(8):
        ww = 0.95 - (i % 3) * 0.12
        add_box(uniq("QyShedPlank"), (ww, 0.075, 0.26), (cx - 0.6 + (i % 2) * 0.12, fy + 0.2 + i * 0.085, cz + 0.52 + (i % 3) * 0.012), "WoodWarm" if i % 2 else "WoodLight", root, bevel=0.02, seg=2, yaw=0.1 + (i % 3) * 0.04)
    # buckets / small crates on the right
    for k, (bx2, bz2) in enumerate(((cx + 0.82, cz + 0.38), (cx + 0.48, cz + 0.6))):
        add_cyl(uniq("QyShedBucket"), 0.2, 0.34, (bx2, fy + 0.17, bz2), "WoodWarm" if k == 0 else "CeramicWhite", root, r_top=0.24, vertices=22, bevel=0.025)
        add_cyl(uniq("QyShedBucketRim"), 0.235, 0.04, (bx2, fy + 0.34, bz2), "WoodDark" if k == 0 else "Brass", root, vertices=22, bevel=0.012)
    # a small warm lantern at the shed entrance
    add_lantern(root, px_l + 0.32, fy + 1.6, pz_f + 0.06, size=0.13, cord=0.08)


# ---------------------------------------------------------------------------
# Lake (violin / cello body silhouette) + arch bridge
# ---------------------------------------------------------------------------
def build_lake(root):
    add_violin_lake(root, "QyLake", center=(-2.95, 0.06, 0.75), scale=3.05, yaw=0.0,
                    water_name="Water_QinyunInterior", y_base=0.06, outline="body",
                    scale_x=1.85, scale_z=1.0, with_line=True)
    # stone arch bridge at the narrow upper bout
    add_arch_bridge(root, "QyLakeBridge", center=(-2.95, 0.055, -0.2), length=1.95, width=0.78,
                    rise=0.38, arch_r=0.36, y_base=FLOOR, mat="StoneLight", yaw=math.pi / 2, railings=True)
    # rocks around the pond edge
    rock_specs = [
        (-4.35, 0.32, 0.2), (-4.22, 1.3, 0.17), (-4.05, 2.18, 0.19), (-3.25, 2.32, 0.15),
        (-2.15, 2.26, 0.2), (-1.62, 1.55, 0.16), (-1.38, 0.62, 0.2), (-1.55, -0.15, 0.16),
        (-2.05, -0.6, 0.14), (-3.8, -0.35, 0.15),
    ]
    for i, (rx, rz, rs) in enumerate(rock_specs):
        add_rock(root, rx, rz, size=rs, seed=420 + i, base_y=FLOOR + 0.02, mat="StoneLight" if i % 3 else "StoneGray", squash=0.55)
    # lily pads & a few white blossoms
    pads = [(-3.3, 1.25, 0.16), (-2.55, 1.55, 0.13), (-2.16, 0.92, 0.14), (-3.52, 0.56, 0.13), (-2.65, 2.02, 0.1)]
    for i, (px, pz, pr) in enumerate(pads):
        add_cyl(uniq("QyLilyPad"), pr, 0.018, (px, 0.114, pz), "LeafSage" if i % 2 == 0 else "LeafGreen", root, vertices=20, bevel=0.04)
        if i in (1, 3):
            add_sphere_obj(uniq("QyLilyFlower"), 0.055, (px + 0.03, 0.145, pz), "FlowerWhite", root, scale=(1, 0.7, 1), subdiv=2)
    # reeds at the back edge
    for i, (rx, rz) in enumerate(((-4.0, 2.15), (-1.72, 1.95), (-1.6, 0.7), (-3.95, 0.0))):
        add_reeds(root, rx, rz, height=0.5, count=6, seed=440 + i, base_y=FLOOR + 0.02, spread=0.16)


# ---------------------------------------------------------------------------
# Hero violin on circular plinth + bow
# ---------------------------------------------------------------------------
def build_violin_showpiece(root):
    px, pz_ = 1.15, 0.8
    add_cyl(uniq("QyViolinPlinth0"), 1.17, 0.13, (px, FLOOR + 0.065, pz_), "StoneLight", root, vertices=52, bevel=0.04)
    add_cyl(uniq("QyViolinPlinth1"), 0.96, 0.09, (px, FLOOR + 0.13 + 0.045, pz_), "CeramicWhite", root, vertices=52, bevel=0.035)
    ring = [(px + math.cos(TAU * i / 64) * 0.99, FLOOR + 0.176, pz_ + math.sin(TAU * i / 64) * 0.99) for i in range(64)]
    add_tube_obj(uniq("QyViolinPlinthRing"), ring, 0.035, "BrassLine", root, sides=7, closed=True)
    top = FLOOR + 0.22
    scale = 2.05
    cy = top + 0.44 * scale
    add_violin(root, "QyHeroViolin", (px, cy, pz_), scale=scale, yaw=0.42, lean=-0.055,
               body_mat="ViolinAmber", dark_mat="ViolinDark", strings=True, rim=True)
    # a giant bow leaning on the plinth
    add_tube_obj(uniq("QyHeroBowStick"), [(2.18, 0.27, 1.13), (2.33, 0.95, 1.02), (2.46, 1.72, 0.88)], [0.055, 0.045, 0.032], "WoodDark", root, sides=10)
    add_tube_obj(uniq("QyHeroBowHair"), [(2.21, 0.3, 1.115), (2.36, 0.96, 1.005), (2.47, 1.7, 0.885)], 0.009, "CableWhite", root, sides=5)
    add_box(uniq("QyHeroBowFrog"), (0.11, 0.16, 0.075), (2.22, 0.38, 1.12), "Gold", root, bevel=0.018, seg=2, yaw=-0.1)
    # ring of little brass studs around the plinth floor
    for i in range(18):
        a = TAU * i / 18
        add_sphere_obj(uniq("QyPlinthStud"), 0.028, (px + math.cos(a) * 1.35, FLOOR + 0.075, pz_ + math.sin(a) * 1.35), "Brass", root, subdiv=1)


# ---------------------------------------------------------------------------
# Moon-gate wall, perimeter walls, garden
# ---------------------------------------------------------------------------
def cut_moon_gate(root):
    wcx, wcz = -4.15, -4.0
    wh, ww = 2.9, 4.3
    wall_cy = FLOOR + wh / 2
    wall = add_box("QyMoonWall", (ww, wh, 0.34), (wcx, wall_cy, wcz), "Plaster", root, bevel=0.045, seg=2)
    gcx, gcy, gr = -4.42, FLOOR + 1.36, 0.94
    cutter = add_cyl(uniq("QyMoonCutter"), gr, 0.75, (gcx, gcy, wcz), None, root, vertices=64, bevel=0.0, rot_blender=(math.pi / 2, 0, 0))
    set_active(wall)
    mod = wall.modifiers.new("MoonGateCut", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    mod.solver = "EXACT"
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)
    # circular stone frame around the moon gate (front & back)
    for zoff, mat in ((0.185, "CeramicWhite"), (-0.185, "StoneLight")):
        pts = [(gcx + math.cos(TAU * i / 56) * (gr + 0.055), gcy + math.sin(TAU * i / 56) * (gr + 0.055), wcz + zoff) for i in range(56)]
        add_tube_obj(uniq("QyMoonTrim"), pts, 0.065, mat, root, sides=9, closed=True)
    # wall footing and tiled cap
    add_box(uniq("QyMoonFoot"), (ww + 0.08, 0.14, 0.5), (wcx, FLOOR + 0.07, wcz), "StoneLight", root, bevel=0.03, seg=2)
    add_box(uniq("QyMoonCap"), (ww + 0.35, 0.13, 0.58), (wcx, FLOOR + wh + 0.055, wcz), "SlateDark", root, bevel=0.035, seg=2)
    add_box(uniq("QyMoonRidge"), (ww + 0.45, 0.075, 0.18), (wcx, FLOOR + wh + 0.155, wcz), "SlateLight", root, bevel=0.025, seg=2)
    # lanterns flanking the opening
    for lx in (wcx - 0.1, wcx + 0.1):
        pass
    for lx in (gcx - 1.55, gcx + 1.55):
        add_lantern(root, lx, FLOOR + 1.68, wcz + 0.28, size=0.16, cord=0.1)
        add_box(uniq("QyMoonLampBracket"), (0.1, 0.1, 0.28), (lx, FLOOR + 1.91, wcz + 0.15), "WoodDark", root, bevel=0.02, seg=2)


def build_walls(root):
    # perimeter white walls with dark tile caps
    make_wall(root, "QyWallLeft", -6.1, -1.2, 0.24, 5.6, 1.8, mat="Plaster", cap=True)
    make_wall(root, "QyWallRight", 6.02, -2.3, 0.24, 4.3, 1.7, mat="Plaster", cap=True)
    make_wall(root, "QyWallBackR", 2.25, -4.62, 7.0, 0.24, 1.65, mat="Plaster", cap=True)
    # small stone piers at wall corners for silhouette
    for (px, pz) in ((-6.1, 1.65), (-6.1, -4.0), (6.02, -0.12), (6.02, -4.5), (5.76, -4.62)):
        add_box(uniq("QyWallPier"), (0.5, 2.15, 0.5), (px, FLOOR + 1.075, pz), "StoneLight", root, bevel=0.045, seg=2)
        add_box(uniq("QyWallPierCap"), (0.64, 0.12, 0.64), (px, FLOOR + 2.21, pz), "SlateDark", root, bevel=0.035, seg=2)
    # a long low white wall/lane behind the atelier on the left, meeting the moon wall
    make_wall(root, "QyWallMid", -2.2, -4.3, 3.5, 0.24, 1.55, mat="PlasterWarm", cap=True)


def build_garden(root):
    # large ginkgo / broadleaf trees (scaled helper groups)
    scaled_tree(root, "QyTreeGinkgoA", -3.0, -3.3, "ginkgo", 2.1, 1201, height=2.0, radius=0.88, density=0.66)
    scaled_tree(root, "QyTreeGinkgoB", 4.72, -3.35, "ginkgo", 1.9, 1202, height=2.0, radius=0.86, density=0.64)
    scaled_tree(root, "QyTreeGinkgoC", -4.42, -4.95, "ginkgo", 1.55, 1203, height=1.95, radius=0.82, density=0.5)
    scaled_tree(root, "QyTreeBroadleafA", -5.45, 0.4, "broadleaf", 1.55, 1211, height=1.9, radius=0.82, density=0.55)
    scaled_tree(root, "QyTreeBroadleafB", 5.35, 0.35, "broadleaf", 1.4, 1212, height=1.8, radius=0.8, density=0.5)
    # potted plants at door / courtyard edges
    potted_plant(root, "QyPotA", -1.35, 0.7, size=0.28, seed=1301, colors=("LeafGreen", "LeafSage"), flower="FlowerGold")
    potted_plant(root, "QyPotB", 2.0, 0.38, size=0.26, seed=1302, colors=("LeafSage", "LeafDeep"), flower="FlowerWhite")
    potted_plant(root, "QyPotC", -5.1, 2.0, size=0.3, seed=1303, colors=("LeafGreen", "LeafSage"), flower="FlowerGold", pot_mat="Terracotta")
    potted_plant(root, "QyPotD", 5.1, -2.35, size=0.3, seed=1304, colors=("LeafSage", "LeafGreen"), flower="FlowerWhite")
    # shrubs at wall corners and around the garden
    for i, (sx, sz, sr, sd) in enumerate(((-5.55, 2.55, 0.45, 1401), (5.5, -0.55, 0.42, 1402), (2.8, -4.15, 0.42, 1403), (-1.25, -4.0, 0.4, 1404), (4.65, 1.85, 0.34, 1405))):
        add_shrub(root, sx, sz, radius=sr, seed=sd, base_y=FLOOR, colors=("LeafSage", "LeafGreen") if i % 2 == 0 else ("LeafGreen", "LeafDeep"), height=0.8, flower="FlowerGold" if i % 2 == 0 else "FlowerWhite")
    # rocks in the foreground and by the walls
    for i, (rx, rz, rs) in enumerate(((-4.8, 3.8, 0.22), (-4.35, 4.12, 0.16), (4.9, 3.45, 0.23), (5.25, 3.12, 0.15), (4.75, -3.0, 0.18), (-5.4, -3.3, 0.2), (-1.0, 4.35, 0.14))):
        add_rock(root, rx, rz, size=rs, seed=1500 + i, base_y=FLOOR + 0.01, mat="StoneLight" if i % 2 == 0 else "StoneGray", squash=0.55)
    # scattered golden leaves
    add_fallen_leaves(root, -2.95, 2.9, spread_x=2.3, spread_z=1.3, count=24, seed=1601, base_y=FLOOR + 0.01)
    add_fallen_leaves(root, 4.7, 2.6, spread_x=1.5, spread_z=1.2, count=18, seed=1602, base_y=FLOOR + 0.01)
    add_fallen_leaves(root, 1.0, 2.2, spread_x=1.3, spread_z=0.9, count=12, seed=1603, base_y=FLOOR + 0.01)
    # tall cypress pair to frame the right rear
    scaled_tree(root, "QyCypressA", -5.5, -3.4, "cypress", 1.6, 1701, height=1.9, radius=0.26, density=0.8)
    scaled_tree(root, "QyCypressB", 5.6, -4.0, "cypress", 1.7, 1702, height=1.9, radius=0.27, density=0.8)


# ---------------------------------------------------------------------------
# Final join / export / save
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


def join_static(root):
    meshes = []
    collect_meshes(root, meshes)
    static = [o for o in meshes if not o.name.startswith("Water_")]
    log(f"static meshes before join: {len(static)}; total meshes {len(meshes)}")
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in static:
        o.select_set(True)
    active = bpy.data.objects.get("QyGroundBase")
    if active is None or active not in static:
        active = static[0]
    bpy.context.view_layer.objects.active = active
    bpy.ops.object.join()
    active.name = "QinyunInteriorSet"
    active.data.name = "QinyunInteriorSet"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # clear leftover empty helper groups (keep root; water stays direct child)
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


def main():
    clear_scene()
    make_materials()
    root = new_group(ROOT_NAME)
    log("root created")
    build_ground(root); log("ground")
    build_atelier(root); log("atelier")
    build_shed(root); log("shed")
    build_lake(root); log("lake")
    build_violin_showpiece(root); log("violin showpiece")
    cut_moon_gate(root); log("moon gate")
    build_walls(root); log("walls")
    build_garden(root); log("garden")
    join_static(root); log("joined static")
    glb = os.path.join(ROOT, "src", "assets", "qinyun-interior.glb")
    export_glb(root, glb)
    size = os.path.getsize(glb)
    log(f"exported {glb} ({size / 1024:.0f} KB)")
    blend = os.path.join(BL, "qinyun-interior.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    log(f"saved {blend}")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    log(f"objects={len(bpy.data.objects)} meshes={len(meshes)} tris≈{tris}")
    log("DONE")


main()
