# 第二層測試（攔截不送）：第一層送出 → thanks 頁第二層 → 驗證各種填法的 payload；另測直接開 thanks、上一頁回來
# 本機先：cd docs && python -m http.server 5410 --bind 127.0.0.1    然後：python -X utf8 test_form2.py
import os, sys, urllib.parse
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import site_config as C
U = "http://127.0.0.1:5410/"
NOTE = C.GFORM["note"]
fails = 0
def ok(cond, label):
    global fails
    fails += not cond; print(("  [PASS] " if cond else "  [FAIL] ") + label)
def step1(pg):
    pg.goto(U + "consult.html", wait_until="load")
    pg.fill("#name", "測試王"); pg.fill("#phone", "0912-345-678"); pg.click("label.opt:has(input[name=amount][value='10～30 萬'])")
    pg.fill("#county-input", "新竹縣"); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(250); pg.fill("#job", "上班族"); pg.evaluate("document.activeElement.blur()")
    pg.click("label.opt:has(input[name=time][value='都可以'])"); pg.select_option("#by", "1990"); pg.select_option("[name=bm]", "6"); pg.select_option("[name=bd]", "5")
    pg.check("#agree"); pg.wait_for_timeout(4200); pg.click("#lead-form .submit"); pg.wait_for_url("**/thanks.html", timeout=8000); pg.wait_for_timeout(500)
O = lambda n, v: f"#detail-form label.opt:has(input[name={n}][value='{v}'])"
CASES = {
    "全填": (lambda pg: (pg.fill("#idno", "A123456789"), pg.select_option("#purpose", "生活週轉"), pg.click(O("tenure", "1～2 年")), pg.click(O("salary", "3～4 萬")),
                       pg.click(O("asset", "房子")), pg.click(O("asset", "機車")), pg.click(O("payroll", "有")), pg.click(O("labor", "有")),
                       pg.click(O("debt", "有")), pg.fill("[name=debt_note]", "卡債 5 萬")),
           ["【第二層補充】", "身分證字號：A123456789", "資金用途：生活週轉", "工作年資：1～2 年", "月薪：3～4 萬", "名下財產：房子、機車", "薪轉：有", "勞保：有", "其他債務：有：卡債 5 萬"]),
    "只填兩題": (lambda pg: (pg.click(O("salary", "7 萬以上")), pg.click(O("labor", "沒有"))), ["【第二層補充】", "月薪：7 萬以上", "勞保：沒有"]),
    "財產皆無互斥": (lambda pg: (pg.click(O("asset", "房子")), pg.click(O("asset", "汽車")), pg.click(O("asset", "皆無"))), ["【第二層補充】", "名下財產：皆無"]),
    "財產選皆無後再選汽車": (lambda pg: (pg.click(O("asset", "皆無")), pg.click(O("asset", "汽車"))), ["【第二層補充】", "名下財產：汽車"]),
}
with sync_playwright() as p:
    b = p.chromium.launch()
    for vp_name, vp in [("手機", {"width": 390, "height": 844}), ("電腦", {"width": 1366, "height": 768})]:
        for name, (fill, want) in CASES.items():
            if vp_name == "電腦" and name != "全填": continue
            ctx = b.new_context(viewport=vp); pg = ctx.new_page(); sent = []; errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.route("https://docs.google.com/**", lambda r: (sent.append(r.request.post_data), r.fulfill(status=200, body="ok")))
            pg.route(lambda u: any(x in u for x in ["googletagmanager", "facebook", "clarity.ms"]), lambda r: r.abort())
            step1(pg)
            print(f"{vp_name}／{name}")
            ok(pg.is_visible("#detail-form"), "第二層出現")
            ok(pg.get_attribute("#detail-form", "data-clarity-mask") == "true", "第二層有 Clarity 遮罩")
            ok(not pg.evaluate("[...document.scripts].some(s=>/clarity/.test(s.src+s.textContent))"), "感謝頁不載入 Clarity")
            ok(pg.locator(".thanks a[href*='lin.ee']").count() == 0, "感謝頁沒有 LINE 按鈕")
            ok(pg.locator("#addr, #company, #need").count() == 0, "沒有地址／公司／資金需求欄")
            if name == "全填":   # 空送 → 提示、不送
                pg.click("#detail-form .submit"); pg.wait_for_timeout(200)
                ok(pg.inner_text("#detail-msg").startswith("請至少填寫一項") and len(sent) == 1, "什麼都沒填 → 提示且不送")
                pg.fill("#idno", "A123456788"); pg.locator("#purpose").focus(); pg.wait_for_timeout(100)
                ok("格式不對" in pg.locator("[data-f=idno] .err").inner_text(), "錯的身分證字號會提示")
            fill(pg); pg.wait_for_timeout(200)
            pg.click("#detail-form .submit"); pg.wait_for_timeout(900)
            notes = [urllib.parse.parse_qs(s)[NOTE][0] for s in sent]
            n2 = notes[1].split("\n") if len(notes) > 1 else []
            ok(len(sent) == 2 and n2 == want, f"第二層備註＝{want}" + ("" if n2 == want else f"｜實際 {n2}"))
            q1, q2 = urllib.parse.parse_qs(sent[0]), urllib.parse.parse_qs(sent[1]) if len(sent) > 1 else {}
            ok(all(q1[k] == q2.get(k) for k in q1 if k != NOTE), "第二層沿用第一層 8 題的值")
            ok(pg.is_visible("#supp-done") and not pg.is_visible("#detail-form") and pg.evaluate("scrollY") == 0, "送出後換成完成畫面、捲到頂")
            if name == "全填":
                pg.goto(U + "thanks.html"); pg.wait_for_timeout(300)
                ok(pg.is_visible("#supp-done") and not pg.is_visible("#detail-form"), "再開一次 thanks（像按上一頁）→ 顯示已送出、不能重送")
            ok(not errs, f"沒有 JS 錯誤 {errs}")
            ctx.close()
    ctx = b.new_context(viewport={"width": 390, "height": 844}); pg = ctx.new_page(); pg.goto(U + "thanks.html"); pg.wait_for_timeout(300)
    print("直接開 thanks"); ok(not pg.is_visible("#step2") and not pg.is_visible("#supp-done"), "直接開 thanks：不出現第二層也不出現完成畫面")
    b.close()
print("ALL PASS" if not fails else f"{fails} FAIL")
sys.exit(1 if fails else 0)
