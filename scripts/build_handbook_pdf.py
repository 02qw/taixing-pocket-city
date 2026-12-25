"""Build the designed PDF handbook from docs/handbook.html and render page previews."""
from pathlib import Path
import base64, re, sys
from playwright.sync_api import sync_playwright
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CHROME = r"C:\Users\shee_\AppData\Local\ms-playwright\chromium-1228\chrome-win64\chrome.exe"
OUT_PDF = ROOT / "AI提问与创作手记.pdf"

html = (DOCS / "handbook.html").read_text(encoding="utf-8")

def data_url(path: Path, mime: str) -> str:
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")

css = f'''
@font-face {{
  font-family: "Inter";
  src: url("{data_url(ROOT / "src/assets/fonts/Inter-var.woff2", "font/woff2")}") format("woff2");
  font-weight: 100 900; font-style: normal; font-display: block;
}}
@font-face {{
  font-family: "Noto Sans SC";
  src: url("{data_url(ROOT / "src/assets/fonts/NotoSansSC-var.woff2", "font/woff2")}") format("woff2");
  font-weight: 100 900; font-style: normal; font-display: block;
}}
'''
html_print = html.replace("/*__FONTS__*/", css)
print_path = DOCS / "handbook.print.html"
print_path.write_text(html_print, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch(
        headless=True,
        executable_path=CHROME,
        args=["--allow-file-access-from-files", "--hide-scrollbars"],
    )
    page = browser.new_page(viewport={"width": 1240, "height": 1754})
    logs = []
    page.on("pageerror", lambda e: logs.append(str(e)))
    page.on("console", lambda m: logs.append(f"[{m.type}] {m.text}") if m.type == "error" else None)
    page.goto(print_path.as_uri(), wait_until="load")
    page.evaluate("document.fonts.ready.then(() => true)")
    page.wait_for_function(
        "Array.from(document.images).every(img => img.complete && img.naturalWidth > 0)",
        timeout=20000,
    )
    page.emulate_media(media="print")
    page.wait_for_timeout(700)
    page.pdf(
        path=str(OUT_PDF),
        format="A4",
        print_background=True,
        prefer_css_page_size=True,
        margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        display_header_footer=False,
    )
    browser.close()
    print("pdf logs:", logs)

doc = pymupdf.open(OUT_PDF)
print("pages:", doc.page_count, "size:", OUT_PDF.stat().st_size, "bytes")
preview = DOCS / "pdf-preview"
preview.mkdir(exist_ok=True)
for old in preview.glob("page-*.png"):
    old.unlink()
for i, pg in enumerate(doc):
    pix = pg.get_pixmap(dpi=96)
    out = preview / f"page-{i+1:02d}.png"
    pix.save(out)
print("previews:", len(list(preview.glob('page-*.png'))))
