# 欄位情境測試（攔截不送）：縣市可打可選、工作建議按鈕、生日年份顯示
# 本機先：cd docs && python -m http.server 5410 --bind 127.0.0.1    然後：python -X utf8 test_form_fields.py
import os, sys, urllib.parse
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_config as C
G = C.GFORM; U = "http://127.0.0.1:5410/"
fails = 0
def ok(cond, label):
    global fails
    fails += not cond; print(("  [PASS] " if cond else "  [FAIL] ") + label)

def fill_base(pg, county_step, job_step):
    pg.fill("#name", "測試王"); pg.fill("#phone", "0912345678"); pg.click("label.opt:has(input[name=amount][value='5 萬以下'])")
    county_step(pg)
    job_step(pg)
    pg.click("label.opt:has(input[name=time][value='都可以'])")
    pg.select_option("#by", "1998"); pg.select_option("[name=bm]", "3"); pg.select_option("[name=bd]", "4"); pg.check("#agree")

def type_blur(text):
    return lambda pg: (pg.click("#county-input"), pg.keyboard.type(text), pg.evaluate("document.activeElement.blur()"), pg.wait_for_timeout(300))
def type_click(text, pick):
    return lambda pg: (pg.click("#county-input"), pg.keyboard.type(text), pg.click(f"#county-list li[data-v='{pick}']"), pg.wait_for_timeout(200))
def type_enter(text):
    return lambda pg: (pg.click("#county-input"), pg.keyboard.type(text), pg.keyboard.press("Enter"), pg.wait_for_timeout(200))
def click_only(pick):
    return lambda pg: (pg.click("#county-input"), pg.click(f"#county-list li[data-v='{pick}']"), pg.wait_for_timeout(200))
job_chip = lambda v: (lambda pg: (pg.click("#job"), pg.click(f"#job-sug .sug-btn[data-v='{v}']"), pg.wait_for_timeout(200)))
job_type = lambda v: (lambda pg: (pg.click("#job"), pg.keyboard.type(v), pg.evaluate("document.activeElement.blur()"), pg.wait_for_timeout(250)))

CASES = [  # (名稱, 縣市步驟, 工作步驟, 預期縣市（None＝應擋下不送）, 預期工作)
    ("打「台中」點選台中市", type_click("台中", "台中市"), job_chip("司機／外送"), "台中市", "司機／外送"),
    ("打「臺北」離開欄位 → 自動補全", type_blur("臺北"), job_type("水電師傅"), "台北市", "水電師傅"),
    ("打「中」按 Enter", type_enter("中"), job_chip("上班族"), "台中市", "上班族"),
    ("點欄位直接選澎湖縣", click_only("澎湖縣"), job_chip("其他"), "澎湖縣", "其他"),
    ("打「新」（三個候選）離開 → 擋下", type_blur("新"), job_chip("業務"), None, None),
    ("打亂字離開 → 擋下", type_blur("abc亂"), job_type("工程師"), None, None),
]
with sync_playwright() as p:
    b = p.chromium.launch()
    for vp_name, vp, mob in [("手機", {"width": 390, "height": 844}, True), ("電腦", {"width": 1366, "height": 768}, False)]:
        for name, cstep, jstep, want_c, want_j in CASES:
            if vp_name == "電腦" and name not in ("打「台中」點選台中市", "打亂字離開 → 擋下"): continue
            ctx = b.new_context(viewport=vp, is_mobile=mob, has_touch=mob); pg = ctx.new_page(); sent = []; errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("https://docs.google.com/**", lambda r: (sent.append(r.request.post_data), r.fulfill(status=200, body="ok")))
            pg.route(lambda u: any(x in u for x in ["googletagmanager", "facebook", "clarity.ms"]), lambda r: r.abort())
            pg.goto(U + "consult.html", wait_until="load")
            print(f"{vp_name}／{name}")
            yopt = pg.eval_on_selector("#by", "s=>[...s.options].map(o=>o.text)")
            if name.startswith("打「台中」"):
                ok("西元1998年 / 民國87年" in yopt and yopt[1].startswith("西元") and len(yopt) == 62, f"年份選項格式（{yopt[1]} … {yopt[-1]}，共 {len(yopt) - 1} 年）")
            fill_base(pg, cstep, jstep)
            pg.wait_for_timeout(4300); pg.click("#lead-form .submit"); pg.wait_for_timeout(1500)
            if want_c is None:
                ok(not sent, "沒有送出")
                ok("請從清單選擇縣市" in pg.locator("[data-f=county] .err").inner_text(), "縣市欄顯示「請從清單選擇縣市」")
            else:
                q = {k: v[0] for k, v in urllib.parse.parse_qs(sent[0]).items()} if sent else {}
                ok(q.get(G["county"]) == want_c, f"縣市＝{want_c}（實際 {q.get(G['county'])}）")
                ok(q.get(G["job"]) == want_j, f"工作＝{want_j}（實際 {q.get(G['job'])}）")
                ok(q.get(G["birthday"]) == "1998/03/04", f"生日值格式不變（{q.get(G['birthday'])}）")
                ok(len(q) == 9, "9 個欄位都在")
            ok(not errs, f"沒有 JS 錯誤 {errs}")
            ctx.close()
    b.close()
print("ALL PASS" if not fails else f"{fails} FAIL")
sys.exit(1 if fails else 0)
