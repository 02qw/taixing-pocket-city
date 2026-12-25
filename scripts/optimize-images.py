"""Optimise generated RGBA PNGs into web-friendly WebP assets.

Usage: python scripts/optimize-images.py
Also builds small raster previews for docs and a favicon from the mascot.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets-src" / "raw"
OUT = ROOT / "src" / "assets"
OUT.mkdir(parents=True, exist_ok=True)

DISTRICTS = ["yinxing", "huangqiao", "qinyun", "jiangan", "wenmai", "yanhuo", "gensi"]
MASCOTS = ["mascot-wave", "mascot-letter"]

for name in DISTRICTS:
    im = Image.open(RAW / f"{name}.png").convert("RGBA")
    # Trim fully transparent margins to make the object feel larger in cards,
    # but keep a small breathing gap.
    bbox = im.getchannel("A").getbbox()
    if bbox:
        pad = 36
        left = max(0, bbox[0] - pad)
        top = max(0, bbox[1] - pad)
        right = min(im.width, bbox[2] + pad)
        bottom = min(im.height, bbox[3] + pad)
        im = im.crop((left, top, right, bottom))
    # Fit into a 4:5 canvas (transparent) so every card has identical geometry.
    target_w, target_h = 1120, 1400
    canvas = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    im.thumbnail((target_w - 80, target_h - 80), Image.Resampling.LANCZOS)
    canvas.alpha_composite(im, ((target_w - im.width) // 2, (target_h - im.height) // 2))
    out = OUT / f"{name}.webp"
    canvas.save(out, "WEBP", quality=86, method=6, alpha_quality=92)
    print(f"{out.name}: {out.stat().st_size / 1024:.0f} KB, {canvas.size}")

for name in MASCOTS:
    im = Image.open(RAW / f"{name}.png").convert("RGBA")
    im.thumbnail((760, 760), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (800, 800), (0, 0, 0, 0))
    canvas.alpha_composite(im, ((800 - im.width) // 2, (800 - im.height) // 2))
    out = OUT / f"{name}.webp"
    canvas.save(out, "WEBP", quality=88, method=6, alpha_quality=92)
    print(f"{out.name}: {out.stat().st_size / 1024:.0f} KB, {canvas.size}")

# Favicon: mascot on a clean ivory rounded field.
icon = Image.open(RAW / "mascot-wave.png").convert("RGBA")
icon.thumbnail((180, 180), Image.Resampling.LANCZOS)
fav = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
bg = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
from PIL import ImageDraw
ImageDraw.Draw(bg).rounded_rectangle((0, 0, 255, 255), radius=64, fill=(247, 244, 238, 255))
fav.alpha_composite(bg)
fav.alpha_composite(icon, ((256 - icon.width) // 2, (256 - icon.height) // 2 + 4))
fav.save(OUT / "favicon.png")
print("favicon.png saved")

# Small PNG copies for the design document / docs.
DOC = ROOT / "docs" / "assets"
DOC.mkdir(parents=True, exist_ok=True)
for name in DISTRICTS:
    im = Image.open(RAW / f"{name}.png").convert("RGBA")
    im.thumbnail((720, 900), Image.Resampling.LANCZOS)
    im.save(DOC / f"{name}.png")
for name in MASCOTS:
    im = Image.open(RAW / f"{name}.png").convert("RGBA")
    im.thumbnail((520, 520), Image.Resampling.LANCZOS)
    im.save(DOC / f"{name}.png")
print("docs previews saved")
