# 表單測試：填好送出，攔截送往 Google 表單的請求（不真的送），檢查 9 題欄位與備註來源段；並測驗證錯誤與手機首屏
# 本機先：cd docs && python -m http.server 5410 --bind 127.0.0.1    然後：python -X utf8 test_form.py
# 2026-12-23：金額／時段改大按鈕；測 4 種來源（B、A、W、B 加 fbclid＋跨頁）
import os, sys, urllib.parse
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_config as C
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots"); os.makedirs(OUT, exist_ok=True)
U = "http://127.0.0.1:5410/"
G = C.GFORM
EXPECT = {G["name"]: "測試王", G["phone"]: "0912345678", G["amount"]: "10～30 萬", G["birthday"]: "1990/06/05", G["job"]: "上班族（有薪轉）",
          G["county"]: "新竹縣", G["line"]: "未提供", G["time"]: "晚上 18:00–21:00"}
CASES = [
    ("來源B", ["consult.html?utm_source=fb_b&utm_medium=messenger&utm_campaign=c1&utm_content=ad_test_001"],
     "來源：網站/consult.html｜ch=B｜utm_source=fb_b｜utm_medium=messenger｜utm_campaign=c1｜utm_content=ad_test_001｜landing=/consult.html"),
    ("來源A", ["consult.html?utm_source=fb_a&utm_medium=messenger&utm_campaign=c1"],
     "來源：網站/consult.html｜ch=A｜utm_source=fb_a｜utm_medium=messenger｜utm_campaign=c1｜landing=/consult.html"),
    ("來源W", ["consult.html"], "來源：網站/consult.html｜ch=W"),
    # App 內建瀏覽器：utm 連結自帶 fbclid → 逛到文章 → 從只帶 fbclid 的連結回到首頁填單，utm 不能掉
    ("來源B+fbclid跨頁", ["consult.html?utm_source=fb_b&utm_medium=messenger&utm_campaign=c1&fbclid=AAA111", "knowledge.html", "index.html?fbclid=BBB222"],
     "來源：網站/index.html｜ch=B｜utm_source=fb_b｜utm_medium=messenger｜utm_campaign=c1｜fbclid=BBB222｜landing=/consult.html"),
]
fails = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for label, urls, want_src in CASES:
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); sent = []; errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.route("https://docs.google.com/**", lambda r: (sent.append(r.request.post_data), r.fulfill(status=200, body="ok")))
        pg.route(lambda u: any(x in u for x in ["googletagmanager", "facebook", "clarity.ms"]), lambda r: r.abort())
        # 平滑捲動會讓 Playwright 點到移動中的位置（真人不受影響）→ 測試時關掉
        pg.add_init_script("document.addEventListener('DOMContentLoaded',function(){var s=document.createElement('style');s.textContent='html{scroll-behavior:auto!important}';document.head.appendChild(s)})")
        pg.add_init_script("window.gtag=function(){window.__ev=(window.__ev||[]).concat([Array.from(arguments)])};")
        for u in urls: pg.goto(U + u, wait_until="load")
        if label == "來源B":
            pg.screenshot(path=os.path.join(OUT, "m_consult_fold.png"))
            pg.click("#lead-form .submit"); pg.wait_for_timeout(1200)   # 等錯誤時的平滑捲動結束
            print("errors shown:", pg.locator(".err.show").count(), pg.locator(".err.show").all_inner_texts())
        pg.fill("#name", "測試王"); pg.fill("#phone", "0912-345-678"); pg.click("label.opt:has(input[name=amount][value='10～30 萬'])")
        pg.fill("#county-input", "新竹縣"); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(250); pg.click("label.opt:has(input[name=time][value='晚上 18:00–21:00'])")
        pg.fill("#job", "上班族（有薪轉）"); pg.evaluate("document.activeElement.blur()");   # 離開工作欄（收起常見工作按鈕）
        pg.select_option("#by", "1990"); pg.select_option("[name=bm]", "6"); pg.select_option("[name=bd]", "5")
        if label == "來源B":
            pg.wait_for_timeout(400); pg.click(".memo-box summary"); pg.fill("#memo", "想整合兩張卡債")
        pg.check("#agree"); pg.wait_for_timeout(4200)
        if label == "來源B": print("   GA4 事件（dataLayer）:", pg.evaluate("(window.dataLayer||[]).filter(function(a){return a[0]==='event'}).map(function(a){return a[1]})"))
        pg.click("#lead-form .submit")
        try: pg.wait_for_url("**/thanks.html", timeout=8000); pg.wait_for_timeout(500)
        except Exception: print("   沒跳到 thanks，畫面上的錯誤：", pg.locator(".err.show").all_inner_texts(), pg.evaluate("document.activeElement.outerHTML.slice(0,80)"))
        q = urllib.parse.parse_qs(sent[0], keep_blank_values=True) if sent else {}
        flat = {k: v[0] for k, v in q.items()}
        note = flat.get(G["note"], "")
        src_line = [l for l in note.split("\n") if l.startswith("來源：網站")]
        ok_fields = all(flat.get(k) == v for k, v in EXPECT.items()) and len(flat) == 9
        ok_src = src_line == [want_src] and "諮詢主題" not in note and note.split("\n")[-1] == want_src
        ok = ok_fields and ok_src and len(sent) == 1 and not errs
        fails += not ok
        print(f"[{'PASS' if ok else 'FAIL'}] {label}  posts={len(sent)} fields_ok={ok_fields} pageerrors={errs}")
        print("   note:", note.replace("\n", " / "))
        if not ok_fields: print("   payload:", flat)
        if not ok_src: print("   want:", want_src)
        ctx.close()
    b.close()
print("ALL PASS" if not fails else f"{fails} FAIL")
sys.exit(1 if fails else 0)
