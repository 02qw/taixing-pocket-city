"""Visual QA harness — takes deterministic screenshots with Playwright."""
import sys, time, json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "shots"
SHOTS.mkdir(exist_ok=True)
URL = (ROOT / "index.html").as_uri()

def shoot(page, name):
    page.screenshot(path=str(SHOTS / name), full_page=False)
    print("shot", name)

def run(viewport, tag, mobile=False):
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path=r"C:\Users\shee_\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe",
            args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist", "--hide-scrollbars"],
        )
        context = browser.new_context(viewport=viewport, device_scale_factor=1, is_mobile=mobile, has_touch=mobile)
        page = context.new_page()
        logs = []
        page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}"))
        page.on("pageerror", lambda e: logs.append(f"[pageerror] {e}"))
        page.goto(URL, wait_until="load")
        try:
            page.wait_for_function("document.body.classList.contains('is-ready')", timeout=20000)
        except Exception as e:
            logs.append(f"[wait] {e}")
        page.wait_for_timeout(1800)
        shoot(page, f"{tag}-01-overview.png")
        print("ready classes:", page.evaluate("document.body.className"))
        # select yinxing
        if mobile:
            page.locator('.dock-item[data-id="yinxing"]').click(force=True)
        else:
            page.locator('.pin[data-id="yinxing"]').click(force=True)
        page.wait_for_timeout(1700)
        shoot(page, f"{tag}-02-yinxing.png")
        print("selection:", page.evaluate("document.body.dataset.view"), page.evaluate("document.getElementById('detailName').textContent"))
        # select gensi
        if mobile:
            page.locator('#detailClose').click(force=True)
            page.wait_for_timeout(700)
            page.locator('.dock-item[data-id="gensi"]').click(force=True)
        else:
            page.locator('.dock-item[data-id="gensi"]').click(force=True)
        page.wait_for_timeout(1700)
        shoot(page, f"{tag}-03-gensi.png")
        # theme dusk
        page.locator('#themeBtn').click(force=True)
        page.wait_for_timeout(1600)
        shoot(page, f"{tag}-04-gensi-dusk.png")
        # postcard
        page.locator('#postcardBtn').click(force=True)
        page.wait_for_timeout(900)
        shoot(page, f"{tag}-05-postcard.png")
        page.locator('#postcardModal .modal-close').click(force=True)
        page.wait_for_timeout(500)
        # notes
        page.locator('#notesBtn').click(force=True)
        page.wait_for_timeout(700)
        shoot(page, f"{tag}-06-notes.png")
        page.locator('#notesModal .close-btn').click(force=True)
        page.wait_for_timeout(400)
        # back to day + overview
        page.locator('#themeBtn').click(force=True)
        page.wait_for_timeout(1100)
        page.locator('#detailClose').click(force=True)
        page.wait_for_timeout(1300)
        shoot(page, f"{tag}-07-overview-dusk-before-reset.png")
        print("--- logs ---")
        for line in logs:
            print(line)
        browser.close()

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "desktop"
    if which == "desktop":
        run({"width": 1440, "height": 900}, "desktop")
    elif which == "mobile":
        run({"width": 390, "height": 844}, "mobile", mobile=True)
