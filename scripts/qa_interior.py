"""QA for the new 'enter the district' flow (Qinyun interior, WebGPU/TSL + fallback).

Usage: python scripts/qa_interior.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "shots" / "interior-qa"
OUT.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Users\shee_\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe"
ARGS = ["--hide-scrollbars", "--enable-unsafe-webgpu", "--autoplay-policy=no-user-gesture-required"]

checks = []


def check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, (":: " + str(detail)) if detail else "")


def attach(page, logs):
    page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: logs.append(f"PAGEERROR {e}"))


def wait_ready(page):
    page.wait_for_function("document.body.classList.contains('is-ready')", timeout=40000)
    page.wait_for_timeout(700)


def open_via_second_tile_click(page):
    """First click selects; second click on the same tile enters via the 3D hitbox."""
    page.locator(".dock-item[data-id='qinyun']").click(force=True)
    page.wait_for_timeout(1500)
    pt = page.evaluate("window.__TX_SCENE__.getDistrictScreenPoint('qinyun')")
    page.mouse.click(pt["x"], pt["y"])
    page.wait_for_timeout(120)


def wait_interior(page):
    page.wait_for_function("document.getElementById('interiorExperience').classList.contains('is-open')", timeout=45000)
    page.wait_for_timeout(1000)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME, args=ARGS)

    # ---------------- Desktop: WebGPU path, second-click entry ----------------
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    logs = []
    attach(page, logs)
    page.goto(URL, wait_until="load")
    wait_ready(page)
    page.locator(".dock-item[data-id='qinyun']").click(force=True)
    page.wait_for_timeout(1300)
    check("first click selects 琴韵坊 and opens info card", page.locator("#detailName").inner_text() == "琴韵坊" and page.locator("#detail").get_attribute("aria-hidden") == "false")
    check("first click does not enter interior", not page.locator("#interiorExperience").evaluate("el => el.classList.contains('is-open')"))
    check("'走进街区' affordance visible on Qinyun", page.locator("#artifactEnterBtn").is_visible())
    pt = page.evaluate("window.__TX_SCENE__.getDistrictScreenPoint('qinyun')")
    page.mouse.click(pt["x"], pt["y"])
    page.wait_for_timeout(260)
    loading_open = page.locator("#interiorLoading").evaluate("el => el.classList.contains('is-open')")
    loading_opacity = page.locator("#interiorLoading").evaluate("el => Number(getComputedStyle(el).opacity)")
    check("second click on the same district starts loading page", loading_open and loading_opacity > 0.9, f"open={loading_open}, opacity={loading_opacity}")
    check("loading page shows the Seedream production board", page.locator("#interiorLoadingImg").evaluate("img => img.complete && img.naturalWidth > 0"))
    page.screenshot(path=str(OUT / "01-loading.png"))
    wait_interior(page)
    check("interior experience opens after loading", page.locator("#interiorExperience").evaluate("el => el.classList.contains('is-open')"))
    check("loading page hides after open", not page.locator("#interiorLoading").evaluate("el => el.classList.contains('is-open')"))
    badge = page.locator("#interiorBackend").inner_text()
    state = page.evaluate("window.__TX_INTERIOR__.debugState()")
    check("renderer badge reports WebGPU or WebGL", ("WebGPU" in badge) or ("WebGL" in badge), badge)
    check("interior renderer has WebGPU backend in this Chromium", state.get("backend") == "webgpu", state.get("backend"))
    check("3 interactive hotspot markers exist", page.locator(".interior-marker").count() == 3)
    check("interior canvas is full-viewport and sized", page.locator("#interiorCanvas").bounding_box()["width"] >= 1400)
    page.screenshot(path=str(OUT / "02-hero.png"))

    # 3D picking: close panel is not open yet; click the actual violin at its projected center
    vpt = page.evaluate("window.__TX_INTERIOR__.getSpotScreenPoint('violin')")
    page.mouse.click(vpt["x"], vpt["y"])
    page.wait_for_timeout(1000)
    check("clicking the 3D violin opens its product panel", page.locator("#interiorPanel").evaluate("el => el.classList.contains('is-open')") and page.locator("#interiorPanelTitle").inner_text() == "黄桥提琴")
    check("panel action button present for local product", page.locator("#interiorPanelAction").inner_text() == "拨动琴弦")
    page.locator("#interiorPanelAction").click(force=True)
    page.wait_for_timeout(500)
    check("violin action fires without console errors", not logs, logs[:2])
    page.screenshot(path=str(OUT / "03-violin.png"))

    # Workbench steps
    page.locator(".interior-action[data-spot='workbench']").click(force=True)
    page.wait_for_timeout(1100)
    check("workbench panel opens with 4 craft steps", page.locator("#interiorPanelTitle").inner_text() == "一把琴的诞生" and page.locator(".interior-step").count() == 4)
    page.locator(".interior-step[data-step='2']").click(force=True)
    page.wait_for_timeout(300)
    check("clicking a craft step changes active state", page.locator(".interior-step[data-step='2']").evaluate("el => el.classList.contains('is-active')"))
    page.locator("#interiorPanelAction").click(force=True)
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / "04-workbench.png"))

    # Lake / TSL ripple
    page.locator(".interior-action[data-spot='lake']").click(force=True)
    page.wait_for_timeout(1100)
    state2 = page.evaluate("window.__TX_INTERIOR__.debugState()")
    check("lake panel opens with TSL water story", page.locator("#interiorPanelTitle").inner_text() == "提琴湖" and "TSL" in page.locator("#interiorPanelBody").inner_text() + page.locator("#interiorPanelPoints").inner_text())
    page.locator("#interiorPanelAction").click(force=True)
    page.wait_for_timeout(250)
    state3 = page.evaluate("window.__TX_INTERIOR__.debugState()")
    check("lake action starts a new TSL ripple", state3.get("ripple", {}).get("age", 99) < 2.0, state3.get("ripple"))
    page.screenshot(path=str(OUT / "05-lake.png"))
    check("hover/click 3D interactions kept console clean", not logs, logs[:2])

    # Escape closes panel first, then interior
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    check("Escape closes panel but stays in interior", not page.locator("#interiorPanel").evaluate("el => el.classList.contains('is-open')") and page.locator("#interiorExperience").evaluate("el => el.classList.contains('is-open')"))
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    check("second Escape returns to the selected city view", not page.locator("#interiorExperience").evaluate("el => el.classList.contains('is-open')") and page.locator("#detailName").inner_text() == "琴韵坊" and "interior-mode" not in page.locator("body").get_attribute("class"))
    page.screenshot(path=str(OUT / "06-return.png"))
    ctx.close()

    # ---------------- WebGL2 fallback path ----------------
    ctx = browser.new_context(viewport={"width": 1280, "height": 800})
    ctx.add_init_script("Object.defineProperty(navigator, 'gpu', { value: undefined, configurable: true });")
    page = ctx.new_page()
    logs2 = []
    attach(page, logs2)
    page.goto(URL, wait_until="load")
    wait_ready(page)
    page.locator(".dock-item[data-id='qinyun']").click(force=True)
    page.wait_for_timeout(1300)
    page.locator("#artifactEnterBtn").click(force=True)
    wait_interior(page)
    state4 = page.evaluate("window.__TX_INTERIOR__.debugState()")
    badge2 = page.locator("#interiorBackend").inner_text()
    check("same TSL scene works on WebGL 2 fallback", state4.get("backend") == "webgl" and "WebGL" in badge2, badge2)
    check("WebGL fallback has no console errors", not logs2, logs2[:2])
    page.screenshot(path=str(OUT / "07-webgl-fallback.png"))
    ctx.close()

    # ---------------- Mobile entry + sheet ----------------
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    logs3 = []
    attach(page, logs3)
    page.goto(URL, wait_until="load")
    wait_ready(page)
    page.locator(".dock-item[data-id='qinyun']").click(force=True)
    page.wait_for_timeout(1400)
    check("mobile shows the enter affordance", page.locator("#artifactEnterBtn").is_visible())
    page.locator("#artifactEnterBtn").click(force=True)
    wait_interior(page)
    check("mobile interior opens", page.locator("#interiorExperience").evaluate("el => el.classList.contains('is-open')"))
    page.locator(".interior-action[data-spot='violin']").click(force=True)
    page.wait_for_timeout(1000)
    check("mobile product sheet opens", page.locator("#interiorPanel").evaluate("el => el.classList.contains('is-open')"))
    page.screenshot(path=str(OUT / "08-mobile.png"))
    page.locator("#interiorPanelClose").click(force=True)
    page.wait_for_timeout(500)
    page.locator("#interiorBack").click(force=True)
    page.wait_for_timeout(500)
    check("mobile back returns to city", "interior-mode" not in page.locator("body").get_attribute("class"))
    check("mobile has no console errors", not logs3, logs3[:2])
    ctx.close()
    browser.close()

failed = [c for c in checks if not c[1]]
print(f"\nSUMMARY: {len(checks) - len(failed)} passed, {len(failed)} failed")
for name, ok, detail in failed:
    print("FAILED:", name, detail)
raise SystemExit(1 if failed else 0)
