# 截圖檢查：python shots.py [頁面...]（全頁桌機 1280 + 手機 390）
import sys, os
from playwright.sync_api import sync_playwright
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots"); os.makedirs(OUT, exist_ok=True)
pages = sys.argv[1:] or ["index.html", "knowledge.html", "about.html", "consult.html"]
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, vp in [("d", {"width": 1280, "height": 800}), ("m", {"width": 390, "height": 844})]:
        ctx = b.new_context(viewport=vp, device_scale_factor=1)
        pg = ctx.new_page()
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        for u in pages:
            pg.goto("http://127.0.0.1:5410/" + u, wait_until="networkidle")
            pg.wait_for_timeout(500)
            f = os.path.join(OUT, f"{name}_{u.replace('/', '_').replace('.html', '')}.png")
            pg.screenshot(path=f, full_page=True)
            print(f, errs); errs.clear()
    b.close()
