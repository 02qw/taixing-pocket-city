"""Build labelled mosaics and an interaction-flow figure for the Word document."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs" / "assets"
OUT = DOCS / "media"
OUT.mkdir(parents=True, exist_ok=True)

FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"


def fit_card(src: Path, size: tuple[int, int], radius: int = 20) -> Image.Image:
    im = Image.open(src).convert("RGB")
    im = ImageOps.fit(im, size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    out = Image.new("RGB", size, (246, 241, 232))
    out.paste(im, (0, 0), mask)
    return out


def make_grid(entries, out_name, info_title, info_lines):
    W, H = 1600, 690
    bg = (247, 242, 233)
    sheet = Image.new("RGB", (W, H), bg)
    draw = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(FONT_BOLD, 28)
    sub_font = ImageFont.truetype(FONT, 20)
    card_w, card_h, gap, margin = 370, 232, 18, 28
    for idx, (img, title, sub) in enumerate(entries):
        col, row = idx % 4, idx // 4
        x = margin + col * (card_w + gap)
        y = margin + row * (card_h + 94)
        card = fit_card(img, (card_w, card_h))
        sheet.paste(card, (x, y))
        draw.text((x + 4, y + card_h + 16), title, font=title_font, fill=(32, 28, 22))
        draw.text((x + 4, y + card_h + 53), sub, font=sub_font, fill=(125, 112, 94))
    # last tile: short summary
    x = margin + 3 * (card_w + gap)
    y = margin + card_h + 94
    draw.rounded_rectangle((x, y, x + card_w, y + card_h), 20, fill=(239, 229, 211))
    draw.text((x + 30, y + 46), info_title, font=ImageFont.truetype(FONT_BOLD, 42), fill=(111, 77, 31))
    for i, line in enumerate(info_lines):
        draw.text((x + 32, y + 112 + i * 38), line, font=ImageFont.truetype(FONT, 21), fill=(84, 69, 48))
    sheet.save(OUT / out_name, "JPEG", quality=92, optimize=True, progressive=True)
    print("saved", out_name, sheet.size)


def build_grids():
    interior_entries = [
        (DOCS / "interior" / "yinxing-interior.png", "01 / 银杏里", "银杏茶 · 白果 / 古银杏"),
        (DOCS / "interior" / "huangqiao-interior.png", "02 / 黄桥镇", "黄桥烧饼 / 古桥"),
        (DOCS / "screens" / "12-interior-hero.png", "03 / 琴韵坊", "黄桥提琴 / 提琴湖"),
        (DOCS / "interior" / "jiangan-interior.png", "04 / 江岸", "江沙蟹 / 灯塔 / 大桥"),
        (DOCS / "interior" / "wenmai-interior.png", "05 / 文脉巷", "泰兴杖头木偶 / 花鼓台"),
        (DOCS / "interior" / "yanhuo-interior.png", "06 / 烟火集", "宣堡小馄饨 / 早市"),
        (DOCS / "interior" / "gensi-interior.png", "07 / 根思里", "根思新米 / 长明灯"),
    ]
    make_grid(interior_entries, "interiors-grid.jpg", "7 套内景", ["Blender 5.2 建模", "WebGPU / TSL 引擎", "一街一景、一街一物"])
    board_entries = [
        (DOCS / "interior" / "yinxing-board.png", "01 / 银杏里", "银杏茶 · 白果"),
        (DOCS / "interior" / "huangqiao-board.png", "02 / 黄桥镇", "黄桥烧饼"),
        (DOCS / "interior" / "qinyun-board.png", "03 / 琴韵坊", "黄桥提琴"),
        (DOCS / "interior" / "jiangan-board.png", "04 / 江岸", "江沙蟹 / 大桥"),
        (DOCS / "interior" / "wenmai-board.png", "05 / 文脉巷", "泰兴杖头木偶"),
        (DOCS / "interior" / "yanhuo-board.png", "06 / 烟火集", "宣堡小馄饨"),
        (DOCS / "interior" / "gensi-board.png", "07 / 根思里", "根思新米"),
    ]
    make_grid(board_entries, "boards-grid.jpg", "一街一板", ["7 × 1536 × 1024", "Seedream 5.5", "建模 + 着色双用参考"])


def build_stills():
    """Compress the real product screenshots used in the Word brief."""
    still = OUT / "still"
    still.mkdir(exist_ok=True)
    for name in ("01-overview", "02-qinyun", "11-interior-loading", "12-interior-hero", "05-postcard"):
        im = Image.open(DOCS / "screens" / f"{name}.png").convert("RGB")
        im.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        im.save(still / f"{name}.jpg", "JPEG", quality=87, optimize=True, progressive=True)
        print("saved", f"still/{name}.jpg", im.size)


FLOW_HTML = """
<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<style>
  * { box-sizing: border-box; }
  body { margin:0; background:#f7f2e9; font-family:"Microsoft YaHei","Noto Sans SC",sans-serif; color:#231f19; }
  .wrap { width:1600px; padding:36px 40px 32px; }
  .top { display:flex; align-items:flex-end; justify-content:space-between; margin-bottom:26px; }
  .kicker { font-size:15px; letter-spacing:3px; color:#b08a4d; font-weight:700; }
  h1 { margin:8px 0 0; font-size:38px; letter-spacing:1px; }
  .note { font-size:17px; color:#81735f; margin-bottom:7px; }
  .steps { display:flex; align-items:stretch; gap:12px; }
  .step { position:relative; flex:1; background:#fffdf8; border:1px solid #e3d8c5; border-radius:22px; padding:24px 20px 22px; box-shadow:0 8px 20px rgba(110,84,45,.07); min-height:168px; }
  .num { display:inline-flex; width:40px; height:40px; align-items:center; justify-content:center; border-radius:50%; background:#c09752; color:#fff; font-size:17px; font-weight:700; }
  .step h2 { margin:17px 0 8px; font-size:25px; letter-spacing:.3px; }
  .step p { margin:0; font-size:17px; line-height:1.65; color:#796b57; }
  .arrow { display:flex; align-items:center; color:#bf9b60; font-size:28px; flex:0 0 16px; justify-content:center; }
  .footer { margin-top:24px; background:#24352d; color:#f7f0e1; border-radius:18px; padding:18px 24px; display:flex; justify-content:space-between; align-items:center; font-size:17px; }
  .footer b { color:#e4bb77; font-weight:700; }
  .dot { color:#d0aa6c; padding:0 8px; }
</style></head><body><div class="wrap">
  <div class="top">
    <div><div class="kicker">INTERACTION FLOW / 交互流程</div><h1>两次点击，走进一座街区</h1></div>
    <div class="note">桌面与手机共用同一套路径</div>
  </div>
  <div class="steps">
    <div class="step"><span class="num">01</span><h2>第一次点击</h2><p>聚焦街区<br>右侧弹出信息卡</p></div>
    <div class="arrow">→</div>
    <div class="step"><span class="num">02</span><h2>再次点击</h2><p>或点「走进街区」<br>进入该街区的加载页</p></div>
    <div class="arrow">→</div>
    <div class="step"><span class="num">03</span><h2>加载页</h2><p>展示该街区参考板<br>进度与阶段提示</p></div>
    <div class="arrow">→</div>
    <div class="step"><span class="num">04</span><h2>进入内景</h2><p>环视 / 缩放 / 复位<br>3 个 3D 热点</p></div>
    <div class="arrow">→</div>
    <div class="step"><span class="num">05</span><h2>动手交互</h2><p>点特产或看工序<br>动作 / 音效 / 粒子</p></div>
  </div>
  <div class="footer">
    <span><b>全局</b>　拖动旋转<span class="dot">·</span>滚轮 / 双指缩放<span class="dot">·</span>双击复位<span class="dot">·</span>日暮主题<span class="dot">·</span>声音</span>
    <span><b>随时</b>　创作手记<span class="dot">·</span>明信片<span class="dot">·</span>Esc 两层返回</span>
  </div>
</div></body></html>
"""


def build_flow():
    from playwright.sync_api import sync_playwright

    chrome = r"C:\Users\shee_\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=chrome, args=["--hide-scrollbars"])
        page = browser.new_page(viewport={"width": 1600, "height": 760}, device_scale_factor=1)
        page.set_content(FLOW_HTML, wait_until="load")
        page.wait_for_timeout(300)
        target = OUT / "interaction-flow.png"
        page.locator(".wrap").screenshot(path=str(target))
        browser.close()
    print("saved", target.relative_to(ROOT))


if __name__ == "__main__":
    build_grids()
    build_stills()
    build_flow()
