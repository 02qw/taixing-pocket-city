"""Capture short real-page GIFs for the product Word document.

Uses the Chromium DevTools screencast (not an AI video model): frames come
from the actual single-file product while it is being used.  Output GIFs and
poster frames go to docs/assets/media/.
"""
from __future__ import annotations

import base64
import io
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "docs" / "assets" / "media"
OUT.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Users\shee_\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe"
ARGS = [
    "--hide-scrollbars",
    "--enable-unsafe-webgpu",
    "--autoplay-policy=no-user-gesture-required",
]


class Screencast:
    def __init__(self, context, page, max_width=1280, max_height=800, quality=82):
        self.cdp = context.new_cdp_session(page)
        self.frames = []
        self.cdp.on("Page.screencastFrame", self._on_frame)
        self.cdp.send(
            "Page.startScreencast",
            {
                "format": "jpeg",
                "quality": quality,
                "maxWidth": max_width,
                "maxHeight": max_height,
                "everyNthFrame": 1,
            },
        )

    def _on_frame(self, event):
        ts = event.get("metadata", {}).get("timestamp") or time.time()
        self.frames.append((float(ts), event["data"]))
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": event["sessionId"]})
        except Exception:
            pass

    def stop(self):
        try:
            self.cdp.send("Page.stopScreencast")
        except Exception:
            pass
        return self.frames


def wait_ready(page):
    page.wait_for_function("document.body.classList.contains('is-ready')", timeout=40000)
    page.wait_for_timeout(450)


def save_gif(frames, out_gif, out_poster, fps=8, size=(800, 500), colors=96):
    if not frames:
        raise RuntimeError("no screencast frames captured")
    frames.sort(key=lambda f: f[0])
    t0 = frames[0][0]
    t1 = frames[-1][0]
    total = max(0.4, t1 - t0)
    count = max(2, int(round(total * fps)))
    chosen = []
    cursor = 0
    for k in range(count):
        target = t0 + k / fps
        while cursor + 1 < len(frames) and frames[cursor + 1][0] <= target:
            cursor += 1
        chosen.append(frames[cursor][1])
    # a short end hold makes the last state readable in Word / loop
    chosen.extend([chosen[-1]] * 5)

    images = []
    for data in chosen:
        im = Image.open(io.BytesIO(base64.b64decode(data))).convert("RGB")
        im = im.resize(size, Image.Resampling.LANCZOS)
        images.append(im)

    # one shared palette avoids frame-to-frame colour flicker and keeps the GIF smaller
    montage = Image.new("RGB", (size[0], size[1] * len(images[:: max(1, len(images) // 10)])))
    for i, im in enumerate(images[:: max(1, len(images) // 10)]):
        montage.paste(im, (0, i * size[1]))
    palette_image = montage.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    p_frames = [im.quantize(palette=palette_image, dither=Image.Dither.FLOYDSTEINBERG) for im in images]
    p_frames[0].save(
        out_gif,
        save_all=True,
        append_images=p_frames[1:],
        duration=int(1000 / fps),
        loop=0,
        optimize=True,
        disposal=2,
    )
    images[-1].save(out_poster, "JPEG", quality=88, optimize=True, progressive=True)
    saved = Image.open(out_gif)
    duration = 0
    for i in range(saved.n_frames):
        saved.seek(i)
        duration += saved.info.get("duration", 0)
    print(
        f"saved {out_gif.relative_to(ROOT)}  {out_gif.stat().st_size / 1024:.0f} KB  "
        f"({count} frames + hold, {duration / 1000:.1f}s)"
    )


def capture_enter_flow(browser):
    """GIF 1: overview → first click → info card → enter → loading → Yixing interior."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    page.goto(URL, wait_until="load")
    wait_ready(page)
    cast = Screencast(ctx, page)
    page.wait_for_timeout(500)
    page.locator('.pin[data-id="yinxing"]').click(force=True)
    page.wait_for_timeout(1400)
    page.locator("#artifactEnterBtn").click(force=True)
    page.wait_for_function(
        "document.getElementById('interiorExperience').classList.contains('is-open')",
        timeout=45000,
    )
    page.wait_for_timeout(650)
    # small orbit to make the last state unmistakably "inside the district"
    page.mouse.move(640, 420)
    page.mouse.down()
    page.mouse.move(790, 455, steps=22)
    page.mouse.up()
    page.wait_for_timeout(600)
    frames = cast.stop()
    ctx.close()
    save_gif(frames, OUT / "01-enter-yinxing.gif", OUT / "01-enter-yinxing-poster.jpg")


def capture_interior_flow(browser):
    """GIF 2: Qinyun interior → lake panel → TSL ripple → panel switch."""
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    page = ctx.new_page()
    page.goto(URL, wait_until="load")
    wait_ready(page)
    page.locator('.dock-item[data-id="qinyun"]').click(force=True)
    page.wait_for_timeout(1300)
    page.locator("#artifactEnterBtn").click(force=True)
    page.wait_for_function(
        "document.getElementById('interiorExperience').classList.contains('is-open')",
        timeout=45000,
    )
    page.wait_for_timeout(800)
    cast = Screencast(ctx, page)
    page.wait_for_timeout(350)
    page.locator(".interior-action[data-spot='lake']").click(force=True)
    page.wait_for_timeout(850)
    page.locator("#interiorPanelAction").click(force=True)
    page.wait_for_timeout(550)
    page.locator("#interiorPanelClose").click(force=True)
    page.wait_for_timeout(500)
    page.locator(".interior-action[data-spot='violin']").click(force=True)
    page.wait_for_timeout(750)
    page.locator("#interiorPanelAction").click(force=True)
    page.wait_for_timeout(450)
    frames = cast.stop()
    ctx.close()
    save_gif(frames, OUT / "02-interior-qinyun.gif", OUT / "02-interior-qinyun-poster.jpg")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=CHROME, args=ARGS)
        capture_enter_flow(browser)
        capture_interior_flow(browser)
        browser.close()


if __name__ == "__main__":
    main()
