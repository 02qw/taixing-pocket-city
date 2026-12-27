"""QA for the six districts added after Qinyun (same workshop, different scenes).

Usage: python scripts/qa_districts.py
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
OUT = ROOT / "shots" / "interior-qa"
OUT.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Users\shee_\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe"
ARGS = ["--hide-scrollbars", "--enable-unsafe-webgpu", "--autoplay-policy=no-user-gesture-required"]

EXPECT = {
    "yinxing": {
        "name": "银杏里", "index": "01", "title": "银杏茶院", "water": True,
        "titles": ["银杏茶 · 白果", "一叶银杏茶", "古银杏与浅池"], "steps": {"roast"},
    },
    "huangqiao": {
        "name": "黄桥镇", "index": "02", "title": "黄桥老街 · 炉火", "water": True,
        "titles": ["黄桥烧饼", "一炉芝麻香", "黄桥古桥"], "steps": {"oven"},
    },
    "jiangan": {
        "name": "江岸", "index": "04", "title": "江岸 · 灯塔渡口", "water": True,
        "titles": ["江沙蟹", "白色灯塔", "常泰长江大桥"], "steps": set(),
    },
    "wenmai": {
        "name": "文脉巷", "index": "05", "title": "文脉巷 · 木偶戏台", "water": False,
        "titles": ["泰兴杖头木偶", "一尊木偶的诞生", "花鼓小戏台"], "steps": {"work"},
    },
    "yanhuo": {
        "name": "烟火集", "index": "06", "title": "烟火集 · 早市长街", "water": False,
        "titles": ["宣堡小馄饨", "一张馄饨皮", "早市长街"], "steps": {"wrap"},
    },
    "gensi": {
        "name": "根思里", "index": "07", "title": "根思里 · 松柏庭院", "water": False,
        "titles": ["根思新米", "长明灯", "红绸步道"], "steps": set(),
    },
}

checks = []


def check(name, ok, detail=""):
    checks.append((name, bool(ok), detail))
    print(("PASS" if ok else "FAIL"), name, (":: " + str(detail)) if detail else "")


def wait_ready(page):
    page.wait_for_function("document.body.classList.contains('is-ready')", timeout=40000)
    page.wait_for_timeout(700)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, executable_path=CHROME, args=ARGS)
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    logs = []
    page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: logs.append(f"PAGEERROR {e}"))
    page.goto(URL, wait_until="load")
    wait_ready(page)

    for did, exp in EXPECT.items():
        logs_before = len(logs)
        page.wait_for_function(
            "!document.body.classList.contains('interior-open') && !document.body.classList.contains('interior-mode')",
            timeout=10000,
        )
        page.wait_for_timeout(700)
        page.locator(f".dock-item[data-id='{did}']").click(force=True)
        page.wait_for_timeout(1200)
        check(f"{did}: dock selects {exp['name']}", page.locator("#detailName").inner_text() == exp["name"])
        check(f"{did}: enter affordance visible", page.locator("#artifactEnterBtn").is_visible())
        page.locator("#artifactEnterBtn").click(force=True)
        page.wait_for_function("document.getElementById('interiorLoading').classList.contains('is-open')", timeout=5000)
        page.wait_for_timeout(240)
        kicker = page.locator("#interiorLoadingKicker").inner_text()
        img_ok = page.locator("#interiorLoadingImg").evaluate("img => img.complete && img.naturalWidth === 1536")
        check(f"{did}: loading page carries its own reference board", (exp["name"] in kicker) and img_ok, kicker.replace("\n", " "))
        check(
            f"{did}: loading title + lead are customised",
            page.locator("#interiorLoadingTitle").inner_text() == f"走进{exp['name']}"
            and len(page.locator("#interiorLoadingLead").inner_text()) > 8,
            page.locator("#interiorLoadingTitle").inner_text(),
        )
        page.screenshot(path=str(OUT / f"{did}-01-loading.png"))
        page.wait_for_function(
            "document.getElementById('interiorExperience').classList.contains('is-open')",
            timeout=45000,
        )
        page.wait_for_timeout(950)
        st = page.evaluate("window.__TX_INTERIOR__.debugState()")
        check(f"{did}: opens its own interior", st.get("district") == did and st.get("sceneId") == did, st.get("district"))
        check(f"{did}: WebGPU backend", st.get("backend") == "webgpu", st.get("backend"))
        check(f"{did}: water flag matches scene", st.get("water") == exp["water"], st.get("water"))
        check(f"{did}: 3 markers + 3 action buttons + back", page.locator(".interior-marker").count() == 3 and page.locator(".interior-action[data-spot]").count() == 3 and page.locator("#interiorBack").count() == 1)
        check(f"{did}: top title updated", page.locator("#interiorTitle").inner_text() == exp["title"], page.locator("#interiorTitle").inner_text())
        page.screenshot(path=str(OUT / f"{did}-02-home.png"))

        # 3D picking of the featured product at its projected hotspot
        first = st["spots"][0]
        pt = page.evaluate("(id) => window.__TX_INTERIOR__.getSpotScreenPoint(id)", first)
        page.mouse.click(pt["x"], pt["y"])
        page.wait_for_timeout(900)
        check(
            f"{did}: 3D click opens the featured product",
            page.locator("#interiorPanel").evaluate("el => el.classList.contains('is-open')")
            and page.locator("#interiorPanelTitle").inner_text() == exp["titles"][0],
            page.locator("#interiorPanelTitle").inner_text(),
        )
        page.screenshot(path=str(OUT / f"{did}-03-product.png"))
        page.locator("#interiorPanelClose").click(force=True)
        page.wait_for_timeout(450)

        # all three hotspots via the bottom controls
        for i, spot in enumerate(st["spots"]):
            page.locator(f".interior-action[data-spot='{spot}']").click(force=True)
            page.wait_for_timeout(800)
            title = page.locator("#interiorPanelTitle").inner_text()
            check(f"{did}: {spot} panel copy", title == exp["titles"][i], title)
            if spot in exp["steps"]:
                check(f"{did}: {spot} has 4 steps", page.locator(".interior-step").count() == 4)
                page.locator(".interior-step[data-step='1']").click(force=True)
                page.wait_for_timeout(250)
                check(f"{did}: {spot} step highlight", page.locator(".interior-step[data-step='1']").evaluate("el => el.classList.contains('is-active')"))
            page.locator("#interiorPanelAction").click(force=True)
            page.wait_for_timeout(350)
        check(f"{did}: interactions keep console clean", len(logs) == logs_before, logs[logs_before:logs_before + 2])
        page.locator("#interiorPanelClose").click(force=True)
        page.wait_for_timeout(350)
        page.locator("#interiorBack").click(force=True)
        page.wait_for_timeout(800)
        check(f"{did}: back returns to city", not page.locator("#interiorExperience").evaluate("el => el.classList.contains('is-open')") and "interior-mode" not in (page.locator("body").get_attribute("class") or ""))

    check("desktop: no console errors across six interiors", not logs, logs[:3])
    ctx.close()

    # One phone-sized pass on a district without water to cover the dynamic buttons + sheet
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    page = ctx.new_page()
    logs2 = []
    page.on("console", lambda m: logs2.append(f"[{m.type}] {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: logs2.append(f"PAGEERROR {e}"))
    page.goto(URL, wait_until="load")
    wait_ready(page)
    page.locator(".dock-item[data-id='gensi']").click(force=True)
    page.wait_for_timeout(1200)
    page.locator("#artifactEnterBtn").click(force=True)
    page.wait_for_function("document.getElementById('interiorExperience').classList.contains('is-open')", timeout=45000)
    page.wait_for_timeout(1000)
    row = page.locator(".interior-actions").bounding_box()
    check("mobile: four dynamic actions fit in the viewport", row and row["x"] >= -1 and row["x"] + row["width"] <= 391, row)
    check("mobile: gensi buttons labels render", page.locator(".interior-action[data-spot]").count() == 3)
    page.locator(".interior-action[data-spot='rice']").click(force=True)
    page.wait_for_timeout(850)
    check("mobile: product sheet opens with local product", page.locator("#interiorPanelTitle").inner_text() == "根思新米")
    page.screenshot(path=str(OUT / "gensi-04-mobile.png"))
    check("mobile: no console errors", not logs2, logs2[:2])
    ctx.close()
    browser.close()

failed = [c for c in checks if not c[1]]
print(f"\nSUMMARY: {len(checks) - len(failed)} passed, {len(failed)} failed")
for name, _ok, detail in failed:
    print("FAILED:", name, detail)
raise SystemExit(1 if failed else 0)
