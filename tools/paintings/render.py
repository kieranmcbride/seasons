"""
Renders the SVG paintings to transparent WebP files for the Android app,
plus a contact sheet for review.

    pip install playwright pillow && playwright install chromium
    python3 paint.py out/svg
    python3 render.py out/svg ../../app/src/main/res/drawable-nodpi out/sheet.png
"""
import io
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

src, dst, sheet_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
dst.mkdir(parents=True, exist_ok=True)
files = sorted(src.glob("ko_*.svg"))
images = []

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 680, "height": 640})
    for f in files:
        page.set_content(
            "<html><body style='margin:0;background:transparent'>" + f.read_text() + "</body></html>"
        )
        png = page.locator("svg").screenshot(omit_background=True)
        img = Image.open(io.BytesIO(png)).convert("RGBA")
        img.save(dst / (f.stem + ".webp"), "WEBP", quality=80, method=4)
        images.append(img)
    browser.close()

cols, tw, th = 8, 170, 160
sheet = Image.new("RGB", (cols * tw, ((len(images) + cols - 1) // cols) * th), "#F5F0E6")
for n, img in enumerate(images):
    t = img.resize((tw, th))
    sheet.paste(t, ((n % cols) * tw, (n // cols) * th), t)
sheet.save(sheet_path)
print(f"rendered {len(images)} paintings")
