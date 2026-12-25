"""Comprehensive functional + responsive QA for 泰兴 · 掌心小城."""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "shots"
SHOTS.mkdir(exist_ok=True)
URL = (ROOT / "index.html").as_uri()
CHROME = r"C:\Users\shee_\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe"
report = []
errors = []

def check(name, condition, extra=""):
    report.append(("PASS" if condition else "FAIL", name, extra))
    print(("PASS " if condition else "FAIL ") + name + ((" :: " + str(extra)) if extra else ""))

def attach_logs(page, bucket):
    page.on("console", lambda m: bucket.append(f"[{m.type}] {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: bucket.append(f"[pageerror] {e}"))

def wait_ready(page):
    page.wait_for_function("document.body.classList.contains('is-ready')", timeout=20000)
    page.wait_for_timeout(1400)

def run_main():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True, executable_path=CHROME,
            args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist", "--hide-scrollbars", "--autoplay-policy=no-user-gesture-required"],
        )
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, accept_downloads=True)
        page = ctx.new_page()
        logs = []
        attach_logs(page, logs)
        page.goto(URL, wait_until="load")
        wait_ready(page)
        check("ready state", page.evaluate("document.body.classList.contains('is-ready')"))
        check("canvas exists", page.locator("#scene").count() == 1)
        check("loader hidden", page.locator("#loader.is-done").count() == 1)
        check("dock has 8 items", page.locator(".dock-item").count() == 8)

        # 3D tile click: project the Yanhuo tile from the live camera to a canvas point
        before = page.locator("#detailName").inner_text()
        pt = page.evaluate("window.__TX_SCENE__.getDistrictScreenPoint('yanhuo')")
        page.mouse.click(pt["x"], pt["y"])
        page.wait_for_timeout(1400)
        selected_via_canvas = page.evaluate("document.body.classList.contains('has-selection')")
        check("3D tile click selects a district", selected_via_canvas and page.locator('#detailName').inner_text() == "烟火集", f"before={before!r} after={page.locator('#detailName').inner_text()!r}")
        page.screenshot(path=str(SHOTS / "qa-canvas-click.png"))

        # Explicit select via dock
        page.locator('.dock-item[data-id="yinxing"]').click()
        page.wait_for_timeout(1300)
        check("detail opens for yinxing", page.locator("#detailName").inner_text() == "银杏里")
        check("hash updates", page.evaluate("location.hash") == "#yinxing")
        check("detail aria-hidden false", page.locator("#detail").get_attribute("aria-hidden") == "false")
        check("selected pin hidden", page.locator('.pin[data-id="yinxing"]').evaluate("el => el.classList.contains('is-hidden')"))
        check("dock active is yinxing", page.locator('.dock-item[data-id="yinxing"]').evaluate("el => el.classList.contains('is-active')"))
        # next / prev / arrow keys
        page.locator("#nextBtn").click()
        page.wait_for_timeout(1250)
        check("next button moves to huangqiao", page.locator("#detailName").inner_text() == "黄桥镇")
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(1250)
        check("ArrowRight moves to qinyun", page.locator("#detailName").inner_text() == "琴韵坊")
        page.keyboard.press("ArrowLeft")
        page.wait_for_timeout(1250)
        check("ArrowLeft returns to huangqiao", page.locator("#detailName").inner_text() == "黄桥镇")

        # Drag rotate + wheel on canvas (left side around free area)
        page.mouse.move(780, 300)
        page.mouse.down()
        page.mouse.move(840, 320, steps=8)
        page.mouse.up()
        page.wait_for_timeout(300)
        page.mouse.wheel(0, -350)
        page.wait_for_timeout(300)
        page.locator("#scene").dblclick(position={"x": 800, "y": 300})
        page.wait_for_timeout(900)
        check("drag + wheel + dblclick do not error", not any("pageerror" in l for l in logs), logs[:2])
        # Since every district is now enterable, a double-click that lands on the selected
        # tile can legitimately start the enter-district loading flow. Cancel it and restore
        # the selected district so the baseline UI tests below keep testing the city UI.
        if page.locator("#interiorExperience.is-open").count() or page.locator("#interiorLoading.is-open").count():
            page.keyboard.press("Escape")
            page.wait_for_timeout(700)
            page.wait_for_function("!document.body.classList.contains('interior-mode')", timeout=8000)
            page.locator('.dock-item[data-id="huangqiao"]').click(force=True)
            page.wait_for_timeout(1300)

        # Theme toggle
        page.locator("#themeBtn").click()
        page.wait_for_timeout(1100)
        check("dusk theme applied", page.evaluate("document.documentElement.dataset.theme") == "dusk")
        check("theme label switches to 日光", page.locator("#themeLabel").inner_text() == "日光")
        page.screenshot(path=str(SHOTS / "qa-dusk-huangqiao.png"))
        page.locator("#themeBtn").click()
        page.wait_for_timeout(1100)
        check("day theme restored", page.evaluate("document.documentElement.dataset.theme") == "day")

        # Sound toggle
        page.locator("#soundBtn").click()
        page.wait_for_timeout(700)
        check("sound toggles on", page.locator("#soundBtn").evaluate("el => el.classList.contains('is-on')"))
        check("sound aria-pressed true", page.locator("#soundBtn").get_attribute("aria-pressed") == "true")
        page.locator("#soundBtn").click()
        page.wait_for_timeout(700)
        check("sound toggles off", not page.locator("#soundBtn").evaluate("el => el.classList.contains('is-on')"))

        # Postcard modal
        page.locator("#postcardBtn").click()
        page.wait_for_timeout(900)
        check("postcard modal open", page.locator("#postcardModal.is-open").count() == 1)
        # switch district in picker
        page.locator('.postcard-pick[data-id="jiangan"]').click()
        page.wait_for_timeout(600)
        check("postcard picker changes selection", page.locator("#postcardCanvas").get_attribute("data-district") == "jiangan")
        data_len = page.evaluate("document.getElementById('postcardCanvas').toDataURL('image/png').length")
        check("postcard canvas is painted", data_len > 200000, data_len)
        page.screenshot(path=str(SHOTS / "qa-postcard-jiangan.png"))
        # copy text
        page.locator("#copyPostcard").click()
        page.wait_for_timeout(500)
        check("copy gives toast", page.locator("#toast.is-visible").count() == 1, page.locator("#toast").inner_text())
        # download
        with page.expect_download(timeout=15000) as dl_info:
            page.locator("#downloadPostcard").click()
        dl = dl_info.value
        out = SHOTS / "qa-downloaded-postcard.png"
        dl.save_as(str(out))
        check("postcard download works", out.exists() and out.stat().st_size > 50000, f"{out.stat().st_size} bytes, {dl.suggested_filename}")
        # Escape closes modal
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)
        check("Escape closes postcard modal", page.locator("#postcardModal.is-open").count() == 0 and page.locator("#detail").get_attribute("aria-hidden") == "false")
        # close detail with Escape
        page.keyboard.press("Escape")
        page.wait_for_timeout(1200)
        check("Escape closes detail", page.evaluate("document.body.classList.contains('has-selection')") == False)
        check("hash cleared", page.evaluate("location.hash") == "")

        # Notes modal
        page.locator("#notesBtn").click()
        page.wait_for_timeout(600)
        check("notes modal open", page.locator("#notesModal.is-open").count() == 1)
        check("notes has 7 image tiles + mascot", page.locator("#notesBody .art-tile").count() == 8)
        check("notes PDF link present", page.locator('#notesBody a[href$=".pdf"]').count() == 1)
        page.locator("#notesModal .close-btn").click()
        page.wait_for_timeout(400)
        check("notes modal closes", page.locator("#notesModal.is-open").count() == 0)

        # initial view link and reload with hash
        page.goto(URL + "#qinyun", wait_until="load")
        wait_ready(page)
        page.wait_for_timeout(1300)
        check("deep link #qinyun opens qinyun", page.locator("#detailName").inner_text() == "琴韵坊" and page.evaluate("document.body.classList.contains('has-selection')"))
        page.screenshot(path=str(SHOTS / "qa-deeplink-qinyun.png"))

        check("no console errors / page errors on desktop", len([l for l in logs if l.startswith("[error]") or l.startswith("[pageerror]")]) == 0, logs[:5])
        ctx.close()
        browser.close()

def run_responsive():
    viewports = [
        ("fhd", 1920, 1080, False),
        ("laptop", 1366, 768, False),
        ("tablet-land", 1024, 768, False),
        ("tablet-port", 768, 1024, True),
        ("mobile-small", 360, 800, True),
        ("phone", 390, 844, True),
        ("mobile-land", 844, 390, True),
    ]
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=CHROME, args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist", "--hide-scrollbars"])
        for tag, w, h, touch in viewports:
            ctx = browser.new_context(viewport={"width": w, "height": h}, is_mobile=touch, has_touch=touch, device_scale_factor=1)
            page = ctx.new_page()
            logs = []
            attach_logs(page, logs)
            page.goto(URL, wait_until="load")
            wait_ready(page)
            page.screenshot(path=str(SHOTS / f"resp-{tag}-overview.png"))
            # mobile landscape height too low: detail actions etc.
            if w <= 860 or h <= 520:
                page.locator('.dock-item[data-id="qinyun"]').click(force=True)
            else:
                page.locator('.pin[data-id="qinyun"]').click(force=True)
            page.wait_for_timeout(1500)
            page.screenshot(path=str(SHOTS / f"resp-{tag}-selected.png"))
            # check horizontal overflow of visible UI chrome
            overflow = page.evaluate("({sw: document.documentElement.scrollWidth, iw: innerWidth, bodySel: document.body.classList.contains('has-selection')})")
            check(f"{tag}: no page horizontal overflow", overflow["sw"] <= overflow["iw"] + 1, overflow)
            sel_ok = page.locator("#detailName").inner_text() == "琴韵坊"
            check(f"{tag}: selection works", sel_ok)
            # detail panel bounds inside viewport
            rect = page.evaluate("(() => {const r = document.getElementById('detail').getBoundingClientRect(); return {l:r.left,t:r.top,r:r.right,b:r.bottom,w:innerWidth,h:innerHeight, vis:getComputedStyle(document.getElementById('detail')).visibility}})()")
            check(f"{tag}: detail within viewport", rect["l"] >= -1 and rect["r"] <= rect["w"] + 1 and rect["t"] >= -1 and rect["b"] <= rect["h"] + 1, rect)
            check(f"{tag}: no console errors", len([l for l in logs if l.startswith("[error]") or l.startswith("[pageerror]")]) == 0, logs[:3])
            ctx.close()
        browser.close()

def run_mobile_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=CHROME, args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist", "--hide-scrollbars"])
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, accept_downloads=True, device_scale_factor=1)
        page = ctx.new_page()
        logs = []
        attach_logs(page, logs)
        page.goto(URL, wait_until="load")
        wait_ready(page)
        # tap the city tile directly
        page.touchscreen.tap(195, 500)
        page.wait_for_timeout(1400)
        canvas_select = page.evaluate("document.body.classList.contains('has-selection')")
        if not canvas_select:
            page.locator('.dock-item[data-id="yinxing"]').click(force=True)
            page.wait_for_timeout(1400)
        check("mobile: city tap or dock opens detail", page.evaluate("document.body.classList.contains('has-selection')"), page.locator("#detailName").inner_text())
        check("mobile: dock hidden on selection", page.locator(".dock").evaluate("el => getComputedStyle(el).visibility === 'hidden' || getComputedStyle(el).opacity === '0'"))
        # scroll detail and ensure stats reachable
        page.locator("#detailScroll").evaluate("el => el.scrollTo(0, el.scrollHeight)")
        page.wait_for_timeout(500)
        page.screenshot(path=str(SHOTS / "qa-mobile-detail-bottom.png"))
        check("mobile: detail has scrollable content", page.locator("#detailScroll").evaluate("el => el.scrollHeight > el.clientHeight"))
        # postcard open/close
        page.locator("#postcardBtn").click(force=True)
        page.wait_for_timeout(800)
        check("mobile: postcard modal opens", page.locator("#postcardModal.is-open").count() == 1)
        with page.expect_download(timeout=15000) as dl_info:
            page.locator("#downloadPostcard").click()
        out = SHOTS / "qa-mobile-downloaded.png"
        dl_info.value.save_as(str(out))
        check("mobile: postcard download works", out.stat().st_size > 50000, out.stat().st_size)
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        page.wait_for_function("!document.getElementById('postcardModal').classList.contains('is-open')")
        page.locator("#detailClose").click(force=True)
        page.wait_for_timeout(1100)
        check("mobile: close returns to overview", page.evaluate("document.body.classList.contains('has-selection')") == False)
        check("mobile: no console errors", len([l for l in logs if l.startswith("[error]") or l.startswith("[pageerror]")]) == 0, logs[:5])
        ctx.close(); browser.close()

def run_reduced_motion():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=CHROME, args=["--use-gl=angle", "--enable-webgl", "--ignore-gpu-blocklist"])
        ctx = browser.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
        page = ctx.new_page(); logs = []
        attach_logs(page, logs)
        page.goto(URL, wait_until="load"); wait_ready(page)
        page.locator('.pin[data-id="wenmai"]').click(force=True)
        page.wait_for_timeout(500)
        check("reduced-motion: selection works", page.locator("#detailName").inner_text() == "文脉巷")
        page.locator("#themeBtn").click(); page.wait_for_timeout(400)
        check("reduced-motion: theme works", page.evaluate("document.documentElement.dataset.theme") == "dusk")
        check("reduced-motion: no errors", len([l for l in logs if l.startswith("[error]") or l.startswith("[pageerror]")]) == 0, logs[:3])
        ctx.close(); browser.close()

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    t0 = time.time()
    if mode in ("all", "main"):
        run_main()
    if mode in ("all", "responsive"):
        run_responsive()
    if mode in ("all", "mobile"):
        run_mobile_flow()
    if mode in ("all", "reduced"):
        run_reduced_motion()
    (ROOT / "shots" / f"qa-report-{mode}.txt").write_text("\n".join(f"{s} | {n} | {e}" for s, n, e in report), encoding="utf-8")
    failed = [r for r in report if r[0] == "FAIL"]
    print(f"\nSUMMARY: {len(report)-len(failed)} passed, {len(failed)} failed in {time.time()-t0:.1f}s")
    for s, n, e in failed:
        print("FAILED:", n, e)
    sys.exit(1 if failed else 0)
