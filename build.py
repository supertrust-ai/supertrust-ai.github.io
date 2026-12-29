# 產生整個網站到 docs/：python build.py   （改內容改這支，改設定改 site_config.py）
import os, json, shutil, html, datetime
import site_config as C

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "docs")   # GitHub Pages 從 main 分支的 /docs 發布
# 2026-12-28 客戶案例候選（待老闆挑）：CASES_VARIANT=A/B 才會出現；SITE_OUT 可改輸出到別的資料夾做本機預覽。兩個都沒設＝跟原本完全一樣
CASES_VARIANT = os.environ.get("CASES_VARIANT", "A").upper()   # 2026-12-29 老闆選 A（輪播＋卡片）；設 CASES_VARIANT=off 可整個關掉
FIRST_VARIANT = os.environ.get("FIRST_VARIANT", "2").replace("off", "")   # 2026-12-29 老闆選 2（短標＋月付行，只用在填表頁）；1/3 是候選、off＝原本版本
if os.environ.get("SITE_OUT"): OUT = os.path.join(ROOT, os.environ["SITE_OUT"])
TODAY = datetime.date.today().isoformat()
import hashlib   # 2026-12-23：css／js 版本號改用內容雜湊（同一天改兩次時，舊快取的 form.js 配新 HTML 會壞表單）
VER = hashlib.md5(b"".join(open(os.path.join(ROOT, "assets", d, n), "rb").read() for d, n in [("css", "site.css"), ("js", "site.js"), ("js", "form.js"), ("js", "form2.js")])).hexdigest()[:8]
FORM_JS = f'<script>window.GFORM={json.dumps(C.GFORM, ensure_ascii=False)};window.GFORM_START={json.dumps(getattr(C, "GFORM_START", None))};</script><script src="assets/js/form.js?v={VER}"></script>'
B = C.BRAND
from urllib.parse import urlparse
BASEPRE = urlparse(C.SITE_URL).path.rstrip("/") + "/"   # 根路徑網站時就是 /

# ---------- 圖示（Feather 風格線條，MIT） ----------
def ic(name):
    P = {
        "coins": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v6c0 1.7 3.6 3 8 3s8-1.3 8-3V5"/><path d="M4 11v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6"/>',
        "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
        "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h8M8 9h2"/>',
        "chart": '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 6-6"/><path d="M15 8h5v5"/>',
        "thumb": '<path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.3a2 2 0 0 0 2-1.7l1.4-9A2 2 0 0 0 19.7 9z"/><path d="M7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"/>',
        "scale": '<path d="M12 3v18M7 21h10M5 7h14M5 7l-3 7a3 3 0 0 0 6 0zM19 7l-3 7a3 3 0 0 0 6 0z"/><circle cx="12" cy="4" r="1"/>',
        "file-check": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M9 15l2 2 4-4"/>',
        "calc": '<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M8 6h8M8 10h.01M12 10h.01M16 10h.01M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h4"/>',
        "target": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
        "cap": '<path d="M22 10L12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>',
        "hand": '<path d="M11 17l2 2a1 1 0 0 0 1.4 0l5.3-5.3a2 2 0 0 0 0-2.8L15 6.2a2 2 0 0 0-2.8 0L11 7.4"/><path d="M13 7.4L10.4 5a2 2 0 0 0-2.8 0L3 9.6a2 2 0 0 0 0 2.8L8.6 18"/><path d="M8 13l2 2M10 11l3 3"/>',
        "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
        "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
        "phone": '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
        "laptop": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M2 20h20M7 12l3-3 2 2 4-4"/>',
        "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="M9 12l2 2 4-4"/>',
        "lock": '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
        "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
        "search": '<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.3-4.3"/>',
        "pin": '<path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/>',
    }[name]
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{P}</svg>'

# ---------- 共用版面 ----------
NAV = [("index.html", "當舖借款"), ("knowledge.html", "借款知識"), ("about.html", f"關於{C.BRAND_SHORT}")]

def tracking_head(path=""):
    T, s = C.TRACKING, []
    if T.get("gsc_verify"): s.append(f'<meta name="google-site-verification" content="{T["gsc_verify"]}">')
    if T.get("bing_verify") and path == "index.html": s.append(f'<meta name="msvalidate.01" content="{T["bing_verify"]}" />')   # 2026-12-29 Bing 驗證只放首頁
    if T.get("ga4"):
        s.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={T["ga4"]}"></script>'
                 f'<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag("js",new Date());gtag("config","{T["ga4"]}");</script>')
    if T.get("meta_pixel"):
        s.append("<script>!function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};"
                 "if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];"
                 f"s.parentNode.insertBefore(t,s)}}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');fbq('init','{T['meta_pixel']}');fbq('track','PageView');</script>")
    if T.get("clarity") and path != "thanks.html":   # 感謝頁有第二層（身分證、收入、負債），Clarity 不載入
        s.append('<script>(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;'
                 f't.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)}})(window,document,"clarity","script","{T["clarity"]}");</script>')
    return "\n".join(s)

def LINE_A(where, text, cls=""):
    u = C.COMPANY.get("line_url")
    if not u: return ""
    return f'<a{(" class=" + chr(34) + cls + chr(34)) if cls else ""} href="{u}" target="_blank" rel="noopener" data-cta="line-{where}">{text}</a>'

def org_ld():
    co = C.COMPANY
    d = {"@context": "https://schema.org", "@type": "FinancialService", "name": B, "url": C.SITE_URL + "/",
         "logo": C.SITE_URL + "/assets/img/logo-600.png", "image": C.SITE_URL + "/assets/img/og.jpg",
         "description": "全台合法立案當舖借款媒合與諮詢，月利率 2.5%、分 24 期本息平均攤還；AI 初步分析搭配真人顧問，免費評估。",
         "areaServed": "TW", "priceRange": "免費諮詢"}
    if co.get("name"): d["legalName"] = co["name"]
    if co.get("phone"): d["telephone"] = co["phone"]
    if co.get("line_url"): d["sameAs"] = [co["line_url"]]
    if co.get("address"): d["address"] = {"@type": "PostalAddress", "streetAddress": co["address"], "addressCountry": "TW"}
    if co.get("tax_id"): d["taxID"] = co["tax_id"]
    return d

def page(path, title, desc, body, active="", ld=None, hero_img=None, scripts="", noindex=False, mcta=True, mcta_href=None, og_type="website", published=None):
    url = C.SITE_URL + "/" + ("" if path == "index.html" else path)
    depth = path.count("/")
    pre = "../" * depth
    if path == "404.html": pre = BASEPRE   # 404 會出現在任何深度的網址，資源用絕對路徑
    nav = "".join(f'<a href="{pre}{h}"{" aria-current=page" if h == active else ""}>{t}</a>' for h, t in NAV)
    lds = [org_ld()] + (ld or [])
    co = C.COMPANY
    info = "　".join(x for x in [co.get("name"), ("統一編號 " + co["tax_id"]) if co.get("tax_id") else "", co.get("address"),
                                  ("電話 " + co["phone"]) if co.get("phone") else "", co.get("hours")] if x)
    og = C.SITE_URL + "/assets/img/" + (hero_img or "og.jpg")
    return f'''<!doctype html>
<html lang="zh-Hant-TW">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{"" if path == "404.html" else f'<link rel="canonical" href="{url}">'}
{'<meta name="robots" content="noindex,follow">' if noindex else ''}
<meta property="og:type" content="{og_type}">{f'<meta property="article:published_time" content="{published}">' if published else ""}<meta property="og:locale" content="zh_TW"><meta property="og:site_name" content="{B}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#102c54">
<link rel="icon" href="{pre}assets/img/favicon.png" type="image/png"><link rel="apple-touch-icon" href="{pre}assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/css/site.css?v={VER}">
<script type="application/ld+json">{json.dumps(lds if len(lds) > 1 else lds[0], ensure_ascii=False)}</script>
{tracking_head(path)}
</head>
<body{' class="has-mcta"' if mcta else ''}>
<header class="site-header"><div class="wrap">
<a class="logo" href="{pre}index.html" aria-label="{B} 首頁"><img src="{pre}assets/img/logo-header.png" alt="{B}" width="322" height="96"></a>
<button class="menu-btn" aria-label="選單" aria-expanded="false">☰</button>
<nav class="nav" aria-label="主選單">{nav}<a class="btn sm" href="{pre}consult.html" data-cta="nav">預約真人顧問</a></nav>
</div></header>
<main>
{body}
</main>
<footer class="site-footer"><div class="wrap">
<div class="top"><div><a class="logo" href="{pre}index.html"><img src="{pre}assets/img/logo-header.png" alt="{B}" width="322" height="96"></a><p style="margin:8px 0 0">{C.TAGLINE}</p></div>
<nav aria-label="頁尾選單"><a href="{pre}index.html">當舖借款</a><a href="{pre}knowledge.html">借款知識</a><a href="{pre}about.html">關於{C.BRAND_SHORT}</a><a href="{pre}consult.html">預約真人顧問</a><a href="{pre}privacy.html">隱私權與個資告知</a>{LINE_A("footer", "加入官方 LINE")}</nav></div>
<div class="legal">{(info + "<br>") if info else ""}本網站提供合法當舖借款之媒合與諮詢服務，非銀行或金融機構，不保證核貸；實際借款金額、利率、期數與相關費用，以合作當舖核定及契約為準。本公司僅為您媒合借貸機構，不會出售您的資料，也不會轉作其他用途。諮詢過程中，我們不會向您收取任何費用，也不會要求您交付存摺、提款卡或密碼。若有人以本公司名義要求匯款或提供帳戶，請撥 165 反詐騙專線查證。<br>© {datetime.date.today().year} {B}</div>
</div></footer>
{'<div class="m-cta"><a class="btn" href="' + (mcta_href or pre + 'consult.html') + '" data-cta="mobile-bar">' + ('立即填寫免費諮詢 ↑' if mcta_href else '免費預約真人顧問 →') + '</a>' + LINE_A("mobile-bar", "LINE 詢問", "btn line") + '</div>' if mcta else ''}
<script>window.SITE_CFG={{}};</script>
<script src="{pre}assets/js/site.js?v={VER}"></script>
{scripts}
</body>
</html>'''

def hero(img, h1, lead, p, cta=None):
    b = f'<a class="btn" href="{cta[0]}" data-cta="hero">{cta[1]} <span class="arr"></span></a>' if cta else ""
    return f'<section class="hero" style="--hero:url(../img/{img})"><div class="wrap"><h1>{h1}</h1><p class="lead">{lead}</p><p>{p}</p>{b}</div></section>'

def hero_form(img, h1, lead, points, note="", fv=""):
    sv = lambda i: ic(i).replace("<svg", '<svg width="22" height="22"')
    pts = "".join(f'<li>{sv(i)}<span><b>{t.split("，")[0]}</b><small>，{t.split("，")[1]}</small></span></li>' for i, t in points)
    # 2026-12-23 RWD：手機／平板（≤820）順序＝標題＋一句說明＋重點一行 → 表單 → 月繳表與揭露（hf-more 用 grid-area 排到表單下面；桌機仍在左欄）
    head = f'<h1>{h1}</h1><p class="lead">{lead}</p><ul class="hf-points">{pts}</ul>'
    if fv:   # 2026-12-29 第一屏候選（本機預覽用；月付數字只用 PLANS 既有的）
        payl = "｜".join(f"借 {a}月繳 <b>{m}</b> 元" for a, m, t in PLANS[:2])
        fvcss = '<style>.fv-lead{font-size:17px;font-weight:800;color:var(--navy);margin:4px 0 6px;line-height:1.5}.fv-lead em{font-style:normal;color:var(--red)}.fv-pay{margin:6px 0 0;font-size:14px;color:var(--ink);background:#eef4fb;border-radius:8px;padding:5px 10px}.fv-pay b{color:var(--red)}.fv-steps{display:flex;flex-wrap:wrap;gap:4px 6px;margin:6px 0 0;padding:0;list-style:none;font-size:14px;font-weight:700;color:var(--navy)}.fv-steps li{background:#fff;border:1px solid var(--line);border-radius:20px;padding:2px 10px}.fv-steps i{font-style:normal;color:var(--red);margin-right:3px}</style>'
        if fv == "1":
            head = f'<h1>{h1}</h1><p class="fv-lead"><em>填 1 分鐘</em>、<em>不查聯徵</em>，專人依您選的時段回電<br>免費評估，聽完條件再決定</p><ul class="hf-points">{pts}</ul>'
        elif fv == "2":
            head = f'<h1>{h1}</h1><p class="fv-lead">填 1 分鐘、不查聯徵、專人回電</p><p class="fv-pay">{payl}<sup>※</sup></p>'
        elif fv == "3":
            head = f'<h1>{h1}</h1><ul class="fv-steps"><li><i>1</i>填 1 分鐘・不查聯徵</li><li><i>2</i>專人回電</li><li><i>3</i>條件說清楚再決定</li></ul><p class="fv-pay">{payl}<sup>※</sup></p>'
        head = fvcss + head
    return f'''<section class="hero-form" id="form"><div class="wrap hf-grid">
<div class="hf-text">{head}{cases_ticker()}</div>
<div class="hf-form">{lead_form()}</div>
<div class="hf-more">{(pay_table("hf-table") + '<p class="rate-note">※ ' + note + '</p>') if note else f'<img class="hf-photo" src="assets/img/{img}" alt="" width="1376" height="768">'}</div></div></section>'''

# ---------- 客戶案例（2026-12-28 候選；全部匿名，對照檔在本機、不進 repo） ----------
# (縣市, 稱呼, 職業大類, 當品, 金額, 一兩句說明)
# (縣市, 稱呼, 職業大類, 當品, 金額, 一兩句說明, 大頭貼檔名)；大頭貼是插畫（非真人照片），依追蹤表年齡層＋職業生成
CASES = [
    ("高雄", "柯先生", "上班族", "汽車", "4 萬", "跟銀行協商中、車子也還有貸款，問了好幾家都說不行；用汽車評估，借到 4 萬。", "c1"),
    ("台北", "張先生", "業務", "", "17 萬", "做業務工作、收入穩定，沒有當品也可以評估；這次借 17 萬，主要幫他把其他小額負債整合起來，每月要繳的錢降低很多。", "c2"),
    ("新北", "杜小姐", "內勤上班族", "", "3 萬", "原本有一筆小額欠款，這次借 3 萬，也順便把那筆 1 萬清掉。", "c3"),
    ("台中", "唐先生", "餐飲業", "汽車", "10 萬", "在餐飲業工作，用汽車評估，借到 10 萬。", "c4"),
    ("桃園", "方先生", "工廠技術人員", "機車", "5 萬", "原本想借 10 萬，評估後用機車借 5 萬。", "c5"),
    ("高雄", "許先生", "退休", "黃金", "3 萬", "已經退休，用自己的黃金評估，借到 3 萬。", "c6"),
    ("屏東", "張先生", "務農", "機車", "4 萬", "務農，用機車評估，借到 4 萬。", "c7"),
]

def cases_section(h="近期成交案例"):
    if CASES_VARIANT not in ("A", "B"): return ""
    cards = "".join(f'<div class="case"><img class="av" src="assets/img/cases/{im}.webp" alt="" width="64" height="64" loading="lazy" decoding="async"><div class="cb"><div class="who"><b>{c} {n}</b><span class="amt">{a}</span></div><div class="meta">{j}{("・" + p) if p else ""}</div><p>{t}</p></div></div>' for c, n, j, p, a, t, im in CASES)
    return f'<section class="cases"><div class="wrap"><h2 class="h2">{h}</h2><div class="grid">{cards}</div></div></section>'

def cases_ticker():
    if CASES_VARIANT != "A": return ""
    items = "".join(f'<li><img src="assets/img/cases/{im}-s.webp" alt="" width="26" height="26" {"fetchpriority=high" if k == 0 else "loading=lazy"} decoding="async"><span>{c} {n}　{p or j}　{a} 已撥款</span></li>' for k, (c, n, j, p, a, t, im) in enumerate(CASES))
    return f'<div class="ticker" aria-label="近期成交"><span class="lb">近期成交</span><div class="win"><ul>{items}</ul></div></div>'

# 月繳試算：月利率 2.5%、24 期本息平均攤還（月繳四捨五入到元，總還款＝月繳×24），跟 C.RATE_NOTE 同口徑
RATE_M, TERMS = 0.025, 24
def monthly(p): return round(p * RATE_M / (1 - (1 + RATE_M) ** -TERMS))
PLANS = [(f"{w} 萬", f"{monthly(w * 10000):,}", f"{monthly(w * 10000) * TERMS:,}") for w in (5, 10, 20)]   # 2026-12-29 老闆：加 20 萬
assert PLANS[0][1:] == ("2,796", "67,104") and PLANS[1][1:] == ("5,591", "134,184")   # 跟原本手寫的數字一致
def pay_table(cls=""):
    rows = "".join(f'<tr><td><b class="amt">{a}</b></td><td>2.5%</td><td>24 期</td><td><b class="mon">{m} 元</b></td><td>約 {t} 元</td></tr>' for a, m, t in PLANS)
    return f'<div class="pay-table {cls}"><table><thead><tr><th>借款金額</th><th>月利率</th><th>期數</th><th>每月繳款</th><th>總還款</th></tr></thead><tbody>{rows}</tbody></table><p class="pt-foot">本息平均攤還，24 期繳完本金全部還清</p></div>'

def faq_html(items):
    return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</div>"

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def crumbs_ld(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": C.SITE_URL + "/" + u} for i, (n, u) in enumerate(items)]}

def cta_band(h, p, label="預約真人顧問諮詢", key="band"):
    return f'<div class="cta-band" style="--cta:url(../img/cta-city.jpg)"><h2>{h}</h2><p>{p}</p><a class="btn" href="consult.html" data-cta="{key}">{label} <span class="arr"></span></a></div>'

# 2026-12-29 需求金額旁的月付參考候選（AMOUNT_HINT=B 乙固定方案參考／C 丙寫在按鈕裡／D 丁＝乙＋點選後對應行亮起；只做本機預覽，預設不出現）
# 數字只用 PLANS（月利率 2.5%、24 期本息平均攤還，同月繳表與 C.RATE_NOTE）；10 萬以上沒有對應數字 → 專員依條件說明
AMOUNT_HINT = os.environ.get("AMOUNT_HINT", "C").upper()   # 2026-12-29 老闆選丙；B／D 是候選、OFF＝不顯示
def amount_field(fld, opts, amounts):
    m5, m10, m20 = PLANS[0][1], PLANS[1][1], PLANS[2][1]
    rows = [("5 萬以下", f"月繳 {m5} 元以內"), ("5～10 萬", f"月繳 {m5}～{m10} 元"), ("10 萬以上／還不確定", "專員依條件說明")]
    key = {"5 萬以下": 0, "5～10 萬": 1}
    if AMOUNT_HINT == "C":   # 2026-12-29 老闆選定（丙）
        sub = {"5 萬以下": f"月繳 {m5} 內", "5～10 萬": f"月繳 {m10} 內", "10～20 萬": f"月繳 {m20} 內", "20 萬以上": f"月繳 {m20} 起", "還不確定": "專員說明"}
        inner = opts("amount", amounts, 5, lambda x: f'{x}<small class="ah-sub">{sub[x]}</small>')
        css = '<style>.opt .ah-sub{display:block;font-size:11.5px;font-weight:600;color:var(--muted);margin-top:2px;letter-spacing:0}.opt input:checked+span .ah-sub{color:inherit;opacity:.9}</style>'
        return css + fld("amount", "需求金額", inner + '<p class="ah-note">※ 月利率 2.5%・24 期試算，依合作當舖核定</p>', full=True, group=True).replace('<p class="ah-note">', '<p class="ah-note" style="margin:6px 0 0;font-size:12px;color:var(--muted)">')
    inner = opts("amount", amounts, 5)
    if AMOUNT_HINT in ("B", "D"):
        lis = "".join(f'<li data-r="{i}"><b>{a}</b><span>{t}</span></li>' for i, (a, t) in enumerate(rows))
        box = f'<div class="ah-box" aria-label="方案參考"><p class="ah-t">方案參考<small>月利率 2.5%・24 期本息平均攤還※</small></p><ul>{lis}</ul></div>'
        css = '<style>.ah-box{margin:6px 0 0;padding:5px 10px 4px;background:#f5f8fc;border:1px solid #dbe6f3;border-radius:10px}.ah-t{margin:0;font-size:12.5px;line-height:18px;font-weight:800;color:var(--navy)}.ah-t small{font-weight:500;color:var(--muted);margin-left:6px;font-size:11.5px}.ah-box ul{list-style:none;margin:0;padding:0}.ah-box li{display:flex;justify-content:space-between;gap:8px;font-size:13.5px;line-height:20px;color:var(--ink);transition:opacity .2s,color .2s}.ah-box li b{font-weight:700}.ah-box li span{color:var(--red);font-weight:800}.ah-box li[data-r="2"] span{color:var(--muted);font-weight:600}.ah-box.sel li{opacity:.35}.ah-box.sel li.on{opacity:1}.ah-box.sel li.on b{color:var(--navy)}.ah-box li.on{background:#fff;border-radius:6px;margin:0 -6px;padding:0 6px}</style>'
        js = ""
        if AMOUNT_HINT == "D":
            js = '<script>(function(){var f=document.getElementById("lead-form");if(!f)return;var bx=f.querySelector(".ah-box"),K={"5 萬以下":0,"5～10 萬":1};f.addEventListener("change",function(e){if(e.target.name!=="amount")return;var r=K.hasOwnProperty(e.target.value)?K[e.target.value]:2;bx.classList.add("sel");[].forEach.call(bx.querySelectorAll("li"),function(li){li.classList.toggle("on",+li.getAttribute("data-r")===r);});});})();</script>'
        return css + fld("amount", "需求金額", inner + box, full=True, group=True) + js
    return fld("amount", "需求金額", inner, full=True, group=True)

def lead_form():
    counties = ["台北市", "新北市", "基隆市", "桃園市", "新竹市", "新竹縣", "苗栗縣", "台中市", "彰化縣", "南投縣", "雲林縣", "嘉義市", "嘉義縣", "台南市", "高雄市", "屏東縣", "宜蘭縣", "花蓮縣", "台東縣", "澎湖縣", "金門縣", "連江縣"]
    amounts = ["5 萬以下", "5～10 萬", "10～20 萬", "20 萬以上", "還不確定"]   # 2026-12-23 由 7 個精簡為 5 個；2026-12-29 老闆改 10～20／20 以上（Google 表單這題是簡答，任何文字都收得下）
    times = ["都可以", "上午 9:00–12:00", "中午 12:00–14:00", "下午 14:00–18:00", "晚上 18:00–21:00"]
    jobs = ["上班族", "作業員", "服務業", "餐飲業", "司機／外送", "工程／營造", "業務", "自營商／老闆", "軍公教", "自由業／接案", "家管", "退休", "待業中", "其他"]   # 2026-12-23 改自製建議按鈕（不用 datalist：各內建瀏覽器表現不一）
    opt = lambda xs, ph: f'<option value="">{ph}</option>' + "".join(f"<option>{x}</option>" for x in xs)
    def fld(name, label, inner, req=True, full=False, hint="", half=False, group=False):
        lab = f'{label}{"<span class=req>*</span>" if req else " <small>（選填）</small>"}{(" <small>" + hint + "</small>") if hint else ""}'
        head = f'<span class="f" id="lb-{name}">{lab}</span>' if group else f'<label class="f" for="{name}">{lab}</label>'
        return f'<div data-f="{name}" class="{"full" if full else ""}{" half" if half else ""}">{head}{inner}<div class="err" aria-live="polite"></div></div>'
    # 大按鈕式單選（2026-12-23）：value 跟 Google 表單選項文字完全一樣（amounts／times 原字串），畫面上只是換行顯示
    def opts(name, xs, cols, show=lambda x: x):
        return f'<div class="opts c{cols}" role="radiogroup" aria-labelledby="lb-{name}">' + "".join(f'<label class="opt"><input type="radio" name="{name}" value="{html.escape(x)}"><span>{show(x)}</span></label>' for x in xs) + '</div>'
    tshow = lambda x: x if " " not in x else x.split(" ")[0] + "<small>" + x.split(" ")[1] + "</small>"
    county_html = '<div data-f="county" class="full"><label class="f" for="county-input">現居縣市<span class=req>*</span></label><div class="combo"><input class="inp" id="county-input" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="county-list" autocomplete="off" autocapitalize="off" enterkeyhint="done" placeholder="輸入或點選縣市（例：台中）"><input type="hidden" id="county" name="county"><ul class="combo-list" id="county-list" role="listbox" aria-label="縣市清單" hidden>' + "".join(f'<li role="option" id="cty-{i}" data-v="{c}" aria-selected="false">{c}</li>' for i, c in enumerate(counties)) + '</ul></div><div class="err" aria-live="polite"></div></div>'
    return f'''<form id="lead-form" class="form-card lead" data-clarity-mask="true" novalidate>
<div class="form-head"><img class="fh-mascot" src="assets/img/mascot.png" alt="" width="52" height="64"><b>免費評估・嚴格保密</b><span>填寫約 1 分鐘，專人與您聯繫</span></div>
<p class="form-warn">這是<b>合法當舖</b>的借款，利息公開、皆為低利息。</p>
<div class="fgrid">
{fld("name", "姓名", '<input class="inp" id="name" name="name" autocomplete="name" enterkeyhint="next" placeholder="請輸入姓名">', half=True)}
{fld("phone", "手機號碼", '<input class="inp" id="phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" enterkeyhint="next" placeholder="09 開頭，共 10 碼" maxlength="12">', half=True)}
{amount_field(fld, opts, amounts)}
{county_html}
{fld("job", "目前工作", '<input class="inp" id="job" name="job" autocomplete="off" enterkeyhint="next" placeholder="可直接輸入，或點下方常見工作" aria-describedby="job-sug-lb"><div class="sug" id="job-sug" role="group" aria-label="常見工作，點一下填入" hidden><span class="sr-only" id="job-sug-lb">點欄位會出現常見工作，可點選或自行輸入</span>' + "".join(f'<button type="button" class="sug-btn" data-v="{j}">{j}</button>' for j in jobs) + '</div>', full=True)}
{fld("time", "方便聯絡的時段", opts("time", times, 5, tshow), full=True, group=True)}
{fld("line", "LINE ID", '<input class="inp" id="line" name="line" autocomplete="off" autocapitalize="off" placeholder="方便顧問用 LINE 傳資料給您">', req=False, full=True)}
<div data-f="by" class="full"><label class="f" for="by">出生年月日<span class="req">*</span></label><div class="bday"><select class="inp" id="by" name="by" aria-label="出生年"><option value="">年</option></select><select class="inp" name="bm" aria-label="出生月"><option value="">月</option></select><select class="inp" name="bd" aria-label="出生日"><option value="">日</option></select></div><div class="err" aria-live="polite"></div></div>
<details class="memo-box full" data-f="memo"><summary>補充說明 <small>（選填，點此展開）</small></summary><textarea class="inp" id="memo" name="memo" maxlength="500" aria-label="補充說明" placeholder="可簡單描述您的需求或想了解的重點"></textarea></details>
</div>
<input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
<div data-f><label class="consent"><input type="checkbox" id="agree" name="agree"><span>我已閱讀並同意<a href="privacy.html" target="_blank" rel="noopener">《隱私權與個資告知事項》</a>，並同意提供上述資料作為本次諮詢聯繫與服務安排之用。</span></label><div class="err"></div></div>
<button class="btn submit" type="submit">送出預約申請 →</button>
<div class="err" id="send-err">網路不穩，送出失敗，請再按一次；若仍無法送出，請改用官方 LINE 詢問。</div>
{('<p class="alt-line">不方便填表？' + LINE_A("form", "加官方 LINE 直接詢問") + '</p>') if C.COMPANY.get("line_url") else ""}
<p class="sec-note">{ic("lock").replace("<svg", '<svg width="16" height="16"')} 資料以加密連線傳送，僅用於本次諮詢聯繫</p>
<div class="pdpa"><p><b>個資告知：</b>您填寫的資料僅用於本次評估與聯繫，嚴格保密；本公司僅為您媒合借貸機構，不會出售您的資料，也不會轉作其他用途。初步評估不查聯徵、不留紀錄。</p>
<details><summary>個人資料蒐集告知事項（點此展開）</summary><ol>
<li>蒐集目的：提供合法當舖借款媒合、諮詢服務與聯繫（040 行銷、069 契約或類似契約事務、090 客戶管理與服務）。</li>
<li>資料類別：姓名、電話、LINE ID、方便聯絡時段（C001）；身分證字號（C003，選填）；出生年月日、居住縣市（C011）；工作、工作年資（C038、C064）；月薪、勞保、薪轉（C068）；需求金額、資金用途、名下財產、其他債務與補充說明（C081、C082）。</li>
<li>利用期間、地區、對象、方式：至蒐集目的消失或您要求停止利用為止；於中華民國境內，由本公司、為您服務之顧問及經您同意媒合之合法當舖，以電話、簡訊、LINE 等方式聯繫。</li>
<li>您的權利：依個資法第 3 條，可請求查詢、閱覽、製給複製本、補充或更正、停止蒐集處理利用、刪除。</li>
<li>不提供的影響：您可自由選擇是否提供；未填必填欄位將無法為您安排諮詢。</li>
</ol><p>完整內容請見<a href="privacy.html" target="_blank" rel="noopener">隱私權與個資告知事項</a>。</p></details></div>
</form>'''

# ---------- 文章 ----------
ARTICLES = [
    dict(slug="legal-pawnshop-check", cat="當舖借款", img="art-docs.jpg", title="合法當舖怎麼分辨？借款前先看這 4 個重點",
         desc="當舖借款要找合法立案的業者。整理分辨合法當舖的重點、借款時要看清楚的條件，以及常見的詐騙手法。",
         body=[("合法當舖要有政府許可", "依當舖業法，經營當舖要向所在地的直轄市或縣（市）政府申請許可，並完成公司或商業登記。合法當舖會在營業場所懸掛許可證，也可以向主管機關查詢。對方說不出店名、地址，或只用通訊軟體聯繫、不讓您到店，都要特別小心。"),
               ("利息有法定上限，條件要寫清楚", "當舖業的利息依法有上限，月利率、期數、每期金額與相關費用，都應該在契約或當票上寫清楚。簽約前請逐項確認，有看不懂的地方當場問清楚，不要急著簽名。"),
               ("先匯款、交存摺提款卡的，一律不要", "合法當舖不會要求您先匯「保證金」「開辦費」才能撥款，也不會要您交出存摺、提款卡或網銀密碼。遇到這類要求，很可能是詐騙，請撥 165 反詐騙專線查證。"),
               ("找媒合顧問的好處", "全台當舖很多，條件與承作範圍不一樣。透過顧問先了解您的狀況，再媒合適合的合法當舖，可以少跑很多冤枉路，也能在簽約前先把條件問清楚。")],
         faq=[dict(q="怎麼確認一家當舖是合法立案的？", a="依當舖業法，經營當舖要向所在地的直轄市或縣（市）政府申請許可，並完成公司或商業登記。合法當舖會在營業場所懸掛許可證，也可以向當舖所在地的縣市政府主管機關查詢。"),
              dict(q="合法當舖的利息上限是多少？", a="依當舖業法，年利率不得超過 30%，換算月利率 2.5%。以月利率 2.5%、分 24 期本息平均攤還試算，借 10 萬每月約 5,591 元，24 期總還款約 134,184 元；實際金額、利率與期數依合作當舖核定及契約為準。"),
              dict(q="除了利息，當舖還可以收哪些費用？", a="依當舖業法第 20 條，當舖只能收取利息與倉棧費，倉棧費不得超過當金的 5%。透過我們媒合免代辦費；如果對方另外要收手續費、開辦費等名目，請先問清楚依據，每一項費用都應寫在契約上。"),
              dict(q="對方要我先匯款，或交出存摺、提款卡，怎麼辦？", a="不要匯款，也不要交出去。合法當舖不會在撥款前要求先付費，也不會要您交出存摺、提款卡或網銀密碼；身分證件是當面查驗，查驗完就還給您。遇到這類要求，請撥 165 反詐騙專線查證。")]),   # 2026-12-29 補 FAQ
    dict(slug="pawn-loan-monthly-payment", cat="還款試算", img="art-calc.jpg", title="借 5 萬、10 萬每月要繳多少？本息平均攤還一次看懂",
         desc="以月利率 2.5%、分 24 期試算借 5 萬與 10 萬的月繳金額與總還款，並說明本息平均攤還的計算方式。",
         body=[("什麼是本息平均攤還", "本息平均攤還是每個月繳一樣的金額，裡面同時包含本金與利息。前期利息占比較高、後期本金占比較高，24 期繳完，本金就全部還清，不會最後還剩一筆大額本金要還。"),
               ("月利率 2.5%、24 期試算", "借 5 萬：每月約 2,796 元，24 期總還款約 67,104 元。借 10 萬：每月約 5,591 元，24 期總還款約 134,184 元。月利率 2.5% 換算年利率為 30%。實際利率與期數依合作當舖核定為準。"),
               ("除了月繳，也要看總還款", "比較方案時，除了每月繳多少，也要看總共要還多少、有沒有其他費用。把月繳 × 期數，再加上契約載明的費用，就是您實際的借款成本。"),
               ("先算好自己繳得起多少", "建議每月還款金額不要超過收入的三分之一，並保留一點生活預備金。先想清楚每月能負擔的金額，再決定要借多少、分幾期。")],
         faq=[dict(q="借 20 萬每月要繳多少？", a=f"以月利率 2.5%、分 24 期本息平均攤還試算，借 20 萬每月約 {PLANS[2][1]} 元，24 期總還款約 {PLANS[2][2]} 元。實際金額、利率與期數依合作當舖核定為準。"),
              dict(q="月利率 2.5% 換算年利率是多少？", a="月利率乘以 12，月利率 2.5% 等於年利率 30%，是當舖業法規定的上限。"),
              dict(q="可以提前還清嗎？會不會收違約金？", a="可以提前還款，無違約金。實際還款方式依契約為準。"),
              dict(q="要借多少，才不會繳得太吃力？", a=f"建議每月還款金額不要超過收入的三分之一，並保留一點生活預備金。以 24 期試算，借 5 萬每月約 {PLANS[0][1]} 元、借 10 萬每月約 {PLANS[1][1]} 元，先確認自己每月繳得起多少，再決定要借多少。")]),   # 2026-12-29 補 FAQ（數字取自 PLANS）
    dict(slug="bad-credit-loan", cat="信用問題", img="art-credit.jpg", title="信用不良、協商中、無薪轉，還有機會借到錢嗎？",
         desc="銀行辦不下來時還有哪些選擇？說明信用瑕疵、協商、無薪轉勞保等情況的評估方向與注意事項。",
         body=[("銀行看的是信用紀錄與收入證明", "銀行審核主要看聯徵紀錄、薪轉與勞保等收入證明。遲繳、協商、信用卡呆帳，或是領現金、沒有勞保，都可能讓銀行貸款辦不下來。"),
               ("合法當舖的評估方式不同", "合法當舖的評估方式與銀行不同，信用小白、遲繳、協商中、無薪轉勞保或八大行業，都可以先評估看看。滿 20 歲、有工作收入，是基本條件；實際能借多少，依合作當舖評估為準。"),
               ("利息公開透明", "這是合法當舖的借款，利息公開、皆為低利息。月利率 2.5%（換算年利率約 30%，當舖業法上限內），每月繳多少、總共還多少，借款前都會先說清楚。"),
               ("先免費評估，聽完條件再決定", "不確定自己適不適合，可以先填表讓顧問評估。初步評估不查聯徵、不留紀錄，聽完條件覺得可以再辦，不會強迫。")],
         faq=[dict(q="信用不良或有遲繳紀錄，還可以申請嗎？", a="可以先評估。合法當舖的評估方式與銀行不同，不是只看信用紀錄；信用小白、遲繳、信用不良都可以先評估看看。滿 20 歲、有工作是基本條件，實際能借多少依合作當舖評估為準。"),
              dict(q="正在跟銀行協商，還能借款嗎？", a="可以先評估。要注意新借款不能影響協商款的繳納，否則可能構成毀諾；建議先算清楚每月協商款加上新借款的月繳是否負擔得起，協商款要排在第一順位。"),
              dict(q="沒有薪轉、沒有勞保、領現金，要怎麼證明收入？", a="照實說明工作類型、年資與大概的收入，就可以先評估，不一定要有薪轉或勞保；也可以提供薪資袋或薪資單、在職證明、平台收入明細，或固定存款的進帳紀錄。請不要使用假薪轉或假證明。"),
              dict(q="申請評估，會讓信用紀錄更差嗎？", a="不會留下紀錄。初步評估不查聯徵、不留紀錄，也不收評估費用；實際辦理時的審核方式，依合作當舖規定與契約為準。")]),   # 2026-12-29 補 FAQ
    dict(slug="pawn-loan-process", cat="申請流程", img="art-budget.jpg", title="當舖借款流程與準備文件：從評估到撥款",
         desc="整理透過顧問媒合合法當舖的借款流程、需要準備的文件，以及簽約前要確認的事項。",
         body=[("步驟一：填表、免費評估", "填寫線上表單，留下聯絡方式與基本資料。顧問會依您選的時段聯繫，了解您的需求、工作與還款能力，初步評估不查聯徵。"),
               ("步驟二：媒合合法當舖、說明條件", "顧問依您的狀況媒合適合的合法立案當舖，並把可借金額、月利率、期數、每月繳款與相關費用說明清楚。"),
               ("步驟三：準備文件", "一般需要身分證、第二證件（健保卡或駕照）與工作相關證明。實際需要的文件依合作當舖要求為準，顧問會事先告訴您。"),
               ("步驟四：確認契約、撥款", "簽約前請確認金額、利率、期數、每期金額與費用都跟說明一致，看清楚再簽。撥款後依約按時繳款，24 期繳完本金就全部還清。")],
         faq=[dict(q="申請要準備哪些文件？", a="一般需要身分證、第二證件（健保卡或駕照）與工作相關證明；用機車或汽車評估的話，另外帶行照與車輛本身。實際需要的文件依合作當舖要求為準，顧問會事先告訴您。存摺、提款卡與密碼都不需要交出去。"),
              dict(q="需要本人到店辦理嗎？", a="需要。依當舖業法第 15 條，當舖應查驗身分證件，所以核對身分要本人到合作的實體店面；用機車或汽車評估的話，車子也要帶到現場驗車。地點由專員聯繫時說明。"),
              dict(q="填完表之後，什麼時候會有人聯絡？", a="專人會依您在表單上選的方便聯絡時段聯繫，了解您的需求、工作與還款能力，再說明可行的方向。填表約 1 分鐘，初步評估不查聯徵。"),
              dict(q="簽約前一定要確認哪些事？", a="確認金額、利率、期數、每期金額與費用都跟說明一致。當舖依法只能收利息與倉棧費，倉棧費不得超過當金的 5%；透過我們媒合免代辦費。看清楚再簽，聽完條件覺得不適合也可以不辦，不會強迫。")]),   # 2026-12-29 補 FAQ
]
for _a in ARTICLES: _a.setdefault("published", "2026-12-18")
import glob as _glob
for _f in sorted(_glob.glob(os.path.join(ROOT, "articles_src", "*.json"))):   # 2026-12-23 新增的 10 篇長文（JSON：sections＝h2＋html、faq）
    with open(_f, encoding="utf-8") as _fh: _d = json.load(_fh)
    _d.setdefault("published", "2026-12-23"); ARTICLES.append(_d)
ARTICLES.sort(key=lambda a: a["published"], reverse=True)

def llms_txt():
    """2026-12-29 /llms.txt：一句話說明＋主要頁面（各一行）＋月繳對照。只用網站現有內容，不放店名、地址、電話。"""
    U = C.SITE_URL + "/"
    L = [f"# {B}", "",
         "> 全台合法立案當舖借款媒合與諮詢網站：AI 初步分析搭配真人顧問，免費評估、初步評估不查聯徵；本網站非銀行或金融機構，是否核貸與實際金額、利率、期數及費用，以合作當舖核定及契約為準。", "",
         "## 主要頁面", "",
         f"- [首頁]({U}): 合法當舖借款媒合介紹、方案重點、5 萬／10 萬／20 萬月繳表、常見問題與免費評估表單",
         f"- [預約真人顧問（諮詢表單）]({U}consult.html): 線上填表約 1 分鐘，滿 20 歲、有工作即可評估，專人依您選的時段聯繫",
         f"- [借款知識]({U}knowledge.html): 全部借款知識文章與各地區借款入口",
         f"- [關於我們]({U}about.html): {B}專門媒合全台合法立案當舖，結合 AI 初步分析與真人顧問",
         "", "## 借款知識文章", ""]
    L += [f"- [{a['title']}]({U}articles/{a['slug']}.html): {a['desc']}" for a in ARTICLES]
    if LOCAL_SEO and LOCAL_PAGES:
        L += ["", "## 各地區借款", ""] + [f"- [{p['kw']}]({U}local/{p['slug']}.html): {p['desc']}" for p in LOCAL_PAGES]
    L += ["", "## 月繳對照（月利率 2.5%、分 24 期本息平均攤還）", "",
          "| 借款金額 | 每月繳款 | 24 期總還款 |", "|---|---|---|"] + [f"| {a} | {m} 元 | 約 {t} 元 |" for a, m, t in PLANS]
    L += ["", f"※ {C.RATE_NOTE}", "",
          "## 服務說明", "",
          "- 媒合的方案皆為免留車（車照常使用，有機會免抵押，部分個案需辦理動產抵押登記；能不能辦依車況與個案條件評估），月利率最高 2.5%（年利率最高 30%）",
          "- 免代辦費、可提前還款，無違約金",
          "- 信用小白、遲繳、協商中、信用不良、八大行業、無薪轉勞保、已經有借款，都可以先評估",
          "- 撥款前不收任何費用，不會要求交付存摺、提款卡或密碼；有人以本公司名義要求匯款，請撥 165 反詐騙專線查證",
          f"- 隱私權與個資告知：{U}privacy.html", ""]
    return "\n".join(L)

def build():
    os.makedirs(OUT, exist_ok=True)
    for n in os.listdir(OUT):   # 清內容但留資料夾（本機預覽伺服器開在裡面）
        q = os.path.join(OUT, n); shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    os.makedirs(os.path.join(OUT, "articles"))
    W = lambda p, s: open(os.path.join(OUT, p), "w", encoding="utf-8", newline="\n").write(s)

    # ===== 首頁：合法當舖媒合 =====
    faq = [("這是什麼樣的借款？", "這是合法當舖的借款，利息公開、皆為低利息。由我們媒合全台合法立案的當舖，條件與費用都會先說清楚。"),
           ("什麼條件可以申請？", "滿 20 歲、有工作就可以幫您評估。信用小白、遲繳、協商中、信用不良、八大行業、無薪轉勞保，都可以先評估看看。"),
           ("每月要繳多少？", "以月利率 2.5%、分 24 期本息平均攤還試算：借 5 萬每月約 2,796 元，借 10 萬每月約 5,591 元，24 期繳完本金就全部還清。實際金額、利率與期數依合作當舖核定為準。"),
           ("需要留車或抵押嗎？", "免代辦費、免留車、免抵押。實際條件依合作當舖評估結果而定。"),
           ("可以提前還款嗎？", "可以提前還款，無違約金。"),
           ("填表會查聯徵嗎？", "初步評估不查聯徵、不留紀錄。評估免費，聽完條件再決定要不要辦。"),
           ("要先付費或交存摺嗎？", "不用。我們不會在撥款前向您收取任何費用，也不會要求您交付存摺、提款卡或密碼；有人這樣要求，請撥 165 反詐騙專線查證。")]
    body = hero_form("hero-debt.jpg", "全台合法當舖媒合", "困難件、棘手件都可以評估<br>借 10 萬，月繳 5,591 元<sup>※</sup>", [("shield", "合法當舖，立案依法經營"), ("lock", "不查聯徵，初步評估不留紀錄"), ("phone", "免費評估，聽完條件再決定")], note=C.RATE_NOTE)
    tags = ["信用小白", "遲繳", "無薪轉勞保", "協商中", "信用不良", "已經有借款", "八大行業", "銀行辦不下來"]
    body += f'''<section class="warn-band"><div class="wrap"><p>這是<b>合法當舖</b>的借款，利息公開、皆為低利息。</p></div></section>
{cases_section()}<section><div class="wrap"><h2 class="h2">銀行辦不下來、到處借不到怎麼辦？</h2><p class="intro">這些情況都可以先評估看看：</p>
<div class="tags">{"".join(f'<span>{t}</span>' for t in tags)}</div>
<div class="grid g2 who"><div class="card"><b>滿 20 歲、有工作，就可以幫您評估</b></div><div class="card"><b>全程專人協助，幫您找適合的合法當舖</b></div></div></div></section>
<section class="alt"><div class="wrap"><h2 class="h2">方案重點</h2><div class="grid g3">{"".join(f'<div class="card icon-card">{ic(i)}<b>{t}</b><span>{x}</span></div>' for i, t, x in [("shield", "合法立案當舖", "利率 2.5% 照規定走，不會亂收"), ("coins", "免代辦費、免留車、免抵押", "借款前條件都先說清楚"), ("file-check", "信用不良、已經有借也可以評估", "協商、八大、無薪轉也可以先問"), ("pin", "北中南皆有實體店面", "全台合法當舖就近服務"), ("clock", "可提前還款，無違約金", "手頭寬裕可以提早還清"), ("calendar", "分 24 期月繳", "借 10 萬每月 5,591 元、借 5 萬每月 2,796 元")])}</div></div></section>
<section><div class="wrap"><h2 class="h2">5 萬、10 萬、20 萬方案月繳表</h2>{pay_table()}
<p class="rate-note">※ {C.RATE_NOTE}</p></div></section>
<section class="alt"><div class="wrap"><h2 class="h2">適不適合，先看這裡</h2><div class="grid g2">
<div class="card pros"><p class="pc-title">{ic("thumb")}適合這樣的您</p><ul class="check"><li>有工作，需要資金週轉</li><li>信用不良、協商、八大、無薪轉，銀行辦不下來</li><li>想先免費評估，聽完條件再決定</li></ul></div>
<div class="card cons"><p class="pc-title">{ic("scale")}這個方案不適合</p><ul class="check"><li>目前沒有工作或收入</li><li>未滿 20 歲</li></ul></div></div></div></section>
<section><div class="wrap"><h2 class="h2">借款流程</h2><div class="steps">{"".join(f'<div class="step"><div class="num">{n}</div><b>{t}</b><span>{x}</span></div>' for n, t, x in [(1, "填表免費評估", "約 1 分鐘，不查聯徵"), (2, "專人聯繫", "依您選的時段說明可行方向"), (3, "媒合合法當舖", "說明金額、利率、期數與費用"), (4, "確認後簽約撥款", "看清楚條件再辦，不強迫")])}</div></div></section>
<section><div class="wrap"><h2 class="h2">借款知識</h2><div class="grid g2">{"".join(f'<a class="art" href="articles/{a["slug"]}.html"><img src="assets/img/{a["img"]}" alt="{a["title"]}" loading="lazy" width="200" height="150"><div><span class="tag">{a["cat"]}</span><h3>{a["title"]}</h3><p>{a["desc"]}</p></div></a>' for a in ARTICLES[:6])}</div><p style="text-align:center;margin-top:16px"><a class="btn ghost" href="knowledge.html">看全部借款知識</a></p></div></section>
{local_entry("")}<section class="alt"><div class="wrap"><h2 class="h2">常見問題（FAQ）</h2>{faq_html(faq)}</div></section>
<section><div class="wrap">{cta_band("免費評估，聽完條件再決定要不要辦", "初步評估不查聯徵、不留紀錄，專人依您選的時段聯繫。", "立即免費評估")}</div></section>'''
    W("index.html", page("index.html", f"合法當舖借款媒合｜10萬月繳5,591元｜{B}", "全台合法立案當舖借款媒合，信用不良、協商、無薪轉勞保都可評估。月利率 2.5%，借 10 萬分 24 期月繳 5,591 元，免代辦費、免留車、免抵押，可提前還款無違約金。初步評估不查聯徵，免費評估。",
                         body, "index.html", [faq_ld(faq)], "hero-debt.jpg", scripts=FORM_JS, mcta_href="#form"))

    # ===== 貸款知識 =====
    cats = ["全部", "當舖借款", "還款試算", "信用問題", "申請流程"]
    arts = "".join(f'<a class="art" data-cat="{a["cat"]}" href="articles/{a["slug"]}.html"><img src="assets/img/{a["img"]}" alt="{a["title"]}" loading="lazy" width="200" height="150"><div><span class="tag">{a["cat"]}</span><h3>{a["title"]}</h3><p>{a["desc"]}</p></div><span class="go">›</span></a>' for a in ARTICLES)
    body = hero("hero-knowledge.jpg", "借款知識", "借錢前先看懂，<br>少走冤枉路", "合法當舖怎麼分辨、每月要繳多少、信用不良還能怎麼辦，整理借款前最常問的問題。")
    body += f'''<section><div class="wrap"><form id="search-form" class="search" role="search"><label class="sr-only" for="q">搜尋文章</label><input id="q" placeholder="搜尋文章（例如：合法當舖、月繳、信用不良…）"><button class="btn">搜尋</button></form>
<h2 class="h2" style="margin-top:32px">文章分類</h2><div class="chips">{"".join(f'<button type="button" class="chip{" on" if c == "全部" else ""}" data-cat="{c}">{"全部文章" if c == "全部" else c}</button>' for c in cats)}</div>
<h2 class="h2" style="margin-top:32px">最新文章</h2><div class="grid" data-articles>{arts}</div><p id="no-result" style="display:none">找不到相關文章，換個關鍵字試試看。</p></div></section>
{local_entry("", full=True)}<section style="padding-top:0"><div class="wrap">{cta_band("看完還有疑問？", "直接問真人顧問最快，免費評估、不查聯徵。")}</div></section>'''
    W("knowledge.html", page("knowledge.html", f"借款知識｜合法當舖、月繳試算、信用不良｜{B}", "合法當舖怎麼分辨、借 5 萬 10 萬月繳多少、信用不良與協商還能怎麼借，整理當舖借款前必看的知識。", body, "knowledge.html", [crumbs_ld([("首頁", ""), ("借款知識", "knowledge.html")])], "hero-knowledge.jpg"))

    for a in ARTICLES:
        if a.get("sections"):
            secs = "".join(f'<h2>{x["h2"]}</h2>{x["html"]}' for x in a["sections"])
        else:
            secs = "".join(f"<h2>{h}</h2><p>{t}</p>" + (pay_table() if a["slug"] == "pawn-loan-monthly-payment" and k == 1 else "") for k, (h, t) in enumerate(a["body"]))
        afaq = [(x["q"], x["a"]) for x in a.get("faq", [])]
        if afaq: secs += "<h2>常見問題</h2>" + faq_html(afaq)
        if a.get("sources"):   # 2026-12-29 資料來源（法條都連全國法規資料庫）
            secs += '<h2>資料來源</h2><ul class="src">' + "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{n}</a></li>' for n, u in a["sources"]) + "</ul>"
        cta_h, cta_p = a.get("cta") or ("想知道自己能不能借？", "免費評估、不查聯徵，聽完條件再決定。")
        upd = f'・更新於 {a["updated"]}' if a.get("updated") else ""   # 2026-12-29 有 updated 就顯示更新日期
        rel = [o for o in ARTICLES if o is not a and o["cat"] == a["cat"]] + [o for o in ARTICLES if o is not a and o["cat"] != a["cat"]]
        others = "".join(f'<li><a href="{o["slug"]}.html">{o["title"]}</a></li>' for o in rel[:6]) + local_links_for_article(a["slug"])
        body = f'''<div class="wrap"><nav class="crumbs" aria-label="麵包屑"><a href="../index.html">首頁</a> › <a href="../knowledge.html">借款知識</a> › {a["cat"]}</nav>
<article class="article"><span style="display:inline-block;font-size:12px;background:#eef4fb;color:#163a6e;border-radius:20px;padding:1px 10px;font-weight:700;margin-top:18px">{a["cat"]}</span>
<h1>{a["title"]}</h1><p class="meta">{B}編輯部・發布於 {a["published"]}{upd}</p><img class="cover" src="../assets/img/{a["img"]}" alt="{a["title"]}" width="900" height="672">
<p><strong>{a["desc"]}</strong></p>{secs}
<p class="note">本文為一般性資訊整理，不構成個別財務建議；實際借款金額、利率、期數與費用，以合作當舖核定及契約為準。</p>
<div class="cta-band" style="--cta:url(../img/cta-city.jpg);margin:32px 0"><h2>{cta_h}</h2><p>{cta_p}</p><a class="btn" href="../consult.html" data-cta="article">預約真人顧問 <span class="arr"></span></a></div>
<h2>延伸閱讀</h2><ul>{others}</ul></article></div>'''
        ld = [{"@context": "https://schema.org", "@type": "Article", "headline": a["title"], "description": a["desc"], "image": C.SITE_URL + "/assets/img/" + a["img"],
               "datePublished": a["published"], "dateModified": a.get("updated", a["published"]), "author": {"@type": "Organization", "name": B, "url": C.SITE_URL + "/about.html"}, "publisher": {"@type": "Organization", "name": B, "logo": {"@type": "ImageObject", "url": C.SITE_URL + "/assets/img/logo-600.png"}},
               "mainEntityOfPage": C.SITE_URL + "/articles/" + a["slug"] + ".html"},
              crumbs_ld([("首頁", ""), ("借款知識", "knowledge.html"), (a["title"], "articles/" + a["slug"] + ".html")])] + ([faq_ld(afaq)] if afaq else [])
        W(f"articles/{a['slug']}.html", page(f"articles/{a['slug']}.html", f"{a['title']}｜超信AI", a["desc"], body, "knowledge.html", ld, a["img"], og_type="article", published=a["published"]))

    build_local(W)   # 2026-12-29 縣市 × 當品在地頁（LOCAL_SEO=off 不產生）

    # ===== 關於 =====
    body = hero("hero-about.jpg", f"關於{C.BRAND_SHORT}", "專門媒合全台合法立案當舖，<br>困難件、棘手件都可以評估", "銀行辦不下來，不代表沒有辦法。我們結合 AI 初步分析與真人顧問，幫您找到適合的合法當舖，把條件說清楚，讓您安心決定。")
    body += f'''<section><div class="wrap two"><div><h2 class="h2">我們在做什麼</h2>
<p>很多人因為信用小白、遲繳、協商或沒有薪轉勞保，銀行貸款辦不下來，只好到處詢問，卻常常遇到條件不清楚、甚至是詐騙的業者。</p>
<p>{B}專門協助您媒合全台合法立案的當舖：先了解您的工作與還款能力，再找適合的合法當舖，把可借金額、月利率、期數與每月繳款說明清楚。您聽完條件再決定要不要辦，我們不強迫。</p></div>
<img class="photo" src="assets/img/meeting.jpg" alt="{B}顧問說明借款條件" loading="lazy" width="900" height="672"></div></section>
<section class="alt"><div class="wrap"><h2 class="h2">我們的原則</h2><div class="grid g3">{"".join(f'<div class="card icon-card value">{ic(i)}<h3>{t}</h3><span>{x}</span></div>' for i, t, x in [("shield", "只媒合合法當舖", "合作對象都是合法立案的當舖，依法經營。"), ("hand", "條件說清楚", "金額、利率、期數、每月繳款與費用，簽約前說明清楚。"), ("user", "您自己決定", "免費評估，聽完條件再決定要不要辦，不強迫。")])}</div></div></section>
<section><div class="wrap"><h2 class="h2">AI 與真人顧問的協作</h2><p class="intro">我們先用 AI 整理您的資料、做初步分析，加快評估速度；再由真人顧問與您聯繫，了解實際狀況，媒合適合的合法當舖並說明條件。</p>
<div class="plus"><div class="card icon-card">{ic("laptop")}<b>AI 初步分析</b><span>整理資料、加快評估速度</span></div><div class="p">+</div><div class="card icon-card">{ic("users")}<b>真人顧問</b><span>說明條件、媒合合法當舖</span></div></div></div></section>
<section class="alt"><div class="wrap"><h2 class="h2">我們的承諾</h2><div class="grid g3">{"".join(f'<div class="card icon-card">{ic(i)}<b>{t}</b><span>{x}</span></div>' for i, t, x in [("search", "評估不查聯徵", "初步評估不查聯徵、不留紀錄。"), ("lock", "不出售您的資料", "本公司僅為您媒合借貸機構，不會出售資料或轉作其他用途。"), ("phone", "不索取帳戶密碼", "撥款前不收任何費用，不會要求您交付存摺、提款卡或密碼。")])}</div></div></section>
<section><div class="wrap">{cta_band("想知道自己能借多少？", "免費評估，專人依您選的時段聯繫。", "立即免費評估")}</div></section>'''
    W("about.html", page("about.html", f"關於我們｜{B}", f"{B}專門媒合全台合法立案當舖，結合 AI 初步分析與真人顧問，信用不良、協商、無薪轉都可評估，條件說清楚、不強迫。", body, "about.html", [crumbs_ld([("首頁", ""), ("關於我們", "about.html")])], "hero-about.jpg"))

    # ===== 預約真人顧問（表單） =====
    body = hero_form("hero-consult.jpg", "預約真人顧問", "免費評估，聽完條件再決定<br>滿 20 歲、有工作就可以評估", [("shield", "合法當舖，立案依法經營"), ("lock", "不查聯徵，初步評估不留紀錄"), ("phone", "專人聯繫，依您選的時段")], note=C.RATE_NOTE, fv=FIRST_VARIANT)
    body += cases_section()
    body += f'''<section class="alt"><div class="wrap"><h2 class="h2">諮詢流程</h2><div class="steps s3">{"".join(f'<div class="step"><div class="num">{n}</div><b>{t}</b><span>{s}</span></div>' for n, t, s in [(1, "填表免費評估", "約 1 分鐘，不查聯徵"), (2, "專人聯繫", "依您選的時段說明可行方向"), (3, "媒合合法當舖", "條件說清楚，您確認後再辦")])}</div></div></section>
<section><div class="wrap"><h2 class="h2">諮詢前的小提醒</h2><ul class="check"><li>這是合法當舖的借款，利息公開、皆為低利息</li><li>先想好需要的金額與每月能負擔的繳款，評估會更快</li><li>送出後由專人依您選的時段聯繫，請留意來電（可能顯示為未知號碼）</li><li>我們不會要求您交付存摺、提款卡或密碼，也不會在諮詢前收取任何費用</li></ul></div></section>'''
    W("consult.html", page("consult.html", f"預約真人顧問｜免費諮詢｜{B}", "線上預約真人顧問，免費評估合法當舖借款。滿 20 歲、有工作即可評估，初步評估不查聯徵，聽完條件再決定。",
                           body, "consult.html", [crumbs_ld([("首頁", ""), ("預約真人顧問", "consult.html")])], "hero-consult.jpg",
                           scripts=FORM_JS, mcta_href="#form"))

    # ===== 送出成功＋第二層（選填）詳細資料 =====
    # 2026-12-23 第二層改版：拿掉資金需求（與第一層金額重複）、居住地址（第一層已有縣市）、公司名稱／職稱；感謝頁與完成畫面不放 LINE 按鈕；選項少的改大按鈕（沿用第一層 .opts）；名下財產複選；送出後換成完成畫面
    opt2 = lambda xs: '<option value="">請選擇</option>' + "".join(f"<option>{x}</option>" for x in xs)
    def ob(name, xs, cols, multi=False):
        return f'<div class="opts c{cols}" role="{"group" if multi else "radiogroup"}" aria-labelledby="lb2-{name}">' + "".join(f'<label class="opt"><input type="{"checkbox" if multi else "radio"}" name="{name}" value="{html.escape(x)}"><span>{x}</span></label>' for x in xs) + '</div>'
    def f2(name, label, inner, full=False, hint="", group=False):
        lab = f'{label}{(" <small>" + hint + "</small>") if hint else ""}'
        head = f'<span class="f" id="lb2-{name}">{lab}</span>' if group else f'<label class="f" for="{name}">{lab}</label>'
        return f'<div data-f="{name}" class="{"full" if full else "half"}">{head}{inner}<div class="err" aria-live="polite"></div></div>'
    body = f'''<section class="thanks"><div class="wrap" style="max-width:760px">
<div id="lead-ok">
<div class="ok-head"><div class="ok-ic">✓</div><div><h1>已收到您的預約申請</h1><p>專人將於<b>您選擇的時段</b>與您聯繫，請留意來電（可能顯示為未知號碼）。</p></div></div>
<div id="step2" class="form-card lead step2">
<div class="form-head"><b>想更快拿到評估結果？</b><span>選填・多填幾項，顧問聯繫前就能先幫您評估，省去來回詢問的時間</span></div>
<form id="detail-form" data-clarity-mask="true" novalidate><div class="fgrid">
{f2("idno", "身分證字號", '<input class="inp" id="idno" name="idno" maxlength="10" autocomplete="off" autocapitalize="characters" placeholder="例：A123456789">')}
{f2("purpose", "資金用途", f'<select class="inp" id="purpose" name="purpose">{opt2(["債務整合／還款", "生活週轉", "購車", "房屋裝修", "醫療支出", "創業／營運週轉", "進修", "其他"])}</select>')}
{f2("tenure", "工作年資", ob("tenure", ["未滿 6 個月", "6 個月～1 年", "1～2 年", "2～5 年", "5 年以上"], 5), full=True, group=True)}
{f2("salary", "月薪", ob("salary", ["2 萬以下", "2～3 萬", "3～4 萬", "4～5 萬", "5～7 萬", "7 萬以上"], 6), full=True, group=True)}
{f2("asset", "名下財產", ob("asset", ["房子", "汽車", "機車", "皆無"], 4, multi=True), full=True, hint="可複選", group=True)}
{f2("payroll", "是否有薪轉", ob("payroll", ["有", "沒有"], 2), group=True)}
{f2("labor", "是否有勞保", ob("labor", ["有", "沒有"], 2), group=True)}
<div data-f="debt" class="full"><span class="f" id="lb2-debt">是否有其他債務</span>{ob("debt", ["有", "沒有"], 2)}<div class="err" aria-live="polite"></div></div>
<div id="debt-detail" class="full" style="display:none"><input class="inp" name="debt_note" maxlength="200" aria-label="其他債務說明" placeholder="例：信貸 30 萬、卡債 5 萬、車貸月付 8 千"></div>
</div>
<div class="err" id="detail-msg"></div>
<button class="btn submit" type="submit">送出補充資料 →</button>
<p class="skip"><a href="knowledge.html" id="detail-skip">先不用，等顧問聯絡就好</a></p>
<p class="sec-note">{ic("lock").replace("<svg", '<svg width="16" height="16"')} 以加密連線傳送，僅供本次評估使用，嚴格保密</p>
</form>
</div>
</div>
<div id="supp-done" class="supp-done" hidden><div class="ok-ic big">✓</div><h1>補充資料已送出</h1><p>謝謝您！專人將於<b>您選擇的時段</b>與您聯繫，請留意來電（可能顯示為未知號碼）。</p><p class="skip"><a href="knowledge.html">先看看借款知識</a></p></div>
<p class="note" style="margin-top:18px">提醒：我們不會要求您先匯款、交付存摺／提款卡或提供任何密碼。若有可疑情況，請撥 165 反詐騙專線。</p>
</div></section>
<script>addEventListener('load',function(){{var k='lead_ok',v=null;try{{v=JSON.parse(sessionStorage.getItem(k)||'null');sessionStorage.removeItem(k)}}catch(e){{}}
if(v){{track('generate_lead',Object.assign({{currency:'TWD',value:1}},v));}}}});</script>'''
    FORM2_JS = f'<script>window.GFORM={json.dumps(C.GFORM, ensure_ascii=False)};window.SUPP_MARK={json.dumps(C.SUPP_MARK, ensure_ascii=False)};</script><script src="assets/js/form2.js?v={VER}"></script>'
    W("thanks.html", page("thanks.html", f"預約完成｜{B}", "已收到您的預約申請，專人將與您聯繫。", body, noindex=True, mcta=False, scripts=FORM2_JS))

    # ===== 隱私權與個資告知 =====
    co = C.COMPANY
    who = co.get("name") or f"{B}（以下稱本公司）"
    contact = "、".join(x for x in [("電話 " + co["phone"]) if co.get("phone") else "", ("Email " + co["email"]) if co.get("email") else "", ("地址 " + co["address"]) if co.get("address") else ""] if x) or "本網站預約表單或官方 LINE"
    items = [
        ("一、蒐集者", f"{who}。"),
        ("二、蒐集目的", "（一）提供合法當舖借款媒合、諮詢服務與聯繫（040 行銷、069 契約、類似契約或其他法律關係事務、090 消費者、客戶管理與服務）；（二）客戶服務與意見處理；（三）網站使用分析與服務改善。"),
        ("三、蒐集的個人資料類別", "辨識個人者（C001，如姓名、電話、LINE ID、方便聯絡時段）、政府資料中之辨識者（C003，如身分證字號，選填）、個人描述（C011，如出生年月日、居住縣市）、職業與受僱情形（C038、C064，如工作、工作年資）、薪資與保險（C068，如月薪、薪轉、勞保）、財務概況（C081、C082，如需求金額、資金用途、名下財產、其他債務與您主動提供的補充說明），以及網站使用紀錄（如瀏覽頁面、裝置與來源網站）。"),
        ("四、利用期間、地區、對象及方式", "期間：自蒐集之日起至蒐集目的消失、或您請求停止利用為止，並依法令規定之保存期限保存。地區：中華民國境內，以及下列服務提供者主機所在地。對象：本公司、負責為您服務之合作顧問，以及經您同意媒合之合法當舖；為完成網站運作與分析所需之服務提供者（Google 表單／Google Analytics、Meta、Microsoft Clarity）。方式：以電話、簡訊、LINE、電子郵件等方式聯繫，以及以自動化或非自動化方式處理與利用。"),
        ("五、您的權利", "依個人資料保護法第 3 條，您可以向本公司請求：查詢或請求閱覽、請求製給複製本、請求補充或更正、請求停止蒐集、處理或利用、請求刪除。請透過" + contact + "與我們聯繫，我們將於法定期間內處理。"),
        ("六、不提供資料的影響", "您可以自由選擇是否提供個人資料；若未提供必填欄位，我們將無法與您聯繫或提供諮詢服務；選填的詳細資料（如身分證字號、薪資、債務）不提供也不影響預約，只是顧問需要在聯繫時再向您確認。"),
        ("七、Cookie 與網站分析", "本網站使用 Cookie 及類似技術（Google Analytics、Meta Pixel、Microsoft Clarity）了解網站使用情形，例如瀏覽了哪些頁面、停留多久、表單填到哪一步，以改善網站與服務；這些資料以統計分析為主，不用於辨識您的身分。您可以透過瀏覽器設定拒絕或刪除 Cookie。"),
        ("八、資料安全", "本網站以 HTTPS 加密連線傳輸資料，並限制只有服務所需人員可以存取您的資料。"),
        ("九、本告知事項的修訂", "本告知事項如有修訂，將公告於本頁，並更新下方日期。"),
    ]
    body = f'''<div class="wrap"><nav class="crumbs"><a href="index.html">首頁</a> › 隱私權與個資告知</nav><article class="article"><h1>隱私權與個人資料蒐集告知事項</h1>
<p>依據個人資料保護法第 8 條，{who}於您填寫預約表單、使用本網站時，告知下列事項：</p>
{"".join(f"<h2>{h}</h2><p>{t}</p>" for h, t in items)}<p class="meta">最後更新：{TODAY}</p></article></div>'''
    W("privacy.html", page("privacy.html", f"隱私權與個資告知｜{B}", f"{B}個人資料蒐集、處理及利用告知事項與隱私權政策。", body, mcta=False))

    # ===== 短網址（2026-12-28）：/b/、/a/ → consult.html＋固定 utm；?c=xxx 帶成 utm_content（前面可加固定字首）；其他參數（如 fbclid）原樣帶過去 =====
    # 代號用中性字：B 線、A 線；對照表見 README。新增短碼就在 SHORT 加一列，重新 build。
    SHORT = {
        "b": dict(q=[("utm_source", "fb_b"), ("utm_medium", "messenger"), ("utm_campaign", "c1")], cpre=""),       # B 線（c=廣告編號）
        "a": dict(q=[("utm_source", "fb_a"), ("utm_medium", "messenger"), ("utm_campaign", "zq_site")], cpre="zq"),  # A 線（c=對話編號，前面自動加 zq）
    }
    og_tags = ('<meta property="og:type" content="website"><meta property="og:locale" content="zh_TW"><meta property="og:site_name" content="' + B + '">\n'
               '<meta property="og:title" content="預約真人顧問｜免費諮詢｜' + B + '"><meta property="og:description" content="線上預約真人顧問，免費評估合法當舖借款。滿 20 歲、有工作即可評估，初步評估不查聯徵，聽完條件再決定。">\n'
               '<meta property="og:url" content="' + C.SITE_URL + '/consult.html"><meta property="og:image" content="' + C.SITE_URL + '/assets/img/hero-consult.jpg">\n'
               '<meta name="twitter:card" content="summary_large_image">')
    for code, s in SHORT.items():
        fixed = "&".join(k + "=" + v for k, v in s["q"])
        js = ("(function(){try{var F=" + json.dumps(dict(s["q"])) + ",P=" + json.dumps(s["cpre"]) +
              ",q=new URLSearchParams(location.search),o=new URLSearchParams();for(var k in F)o.set(k,F[k]);"
              "var c=(q.get('c')||'').replace(/^\\s+|\\s+$/g,'');if(c)o.set('utm_content',(P&&c.indexOf(P)!==0?P:'')+c);"
              "q.forEach(function(v,k){if(k!=='c'&&!o.has(k))o.append(k,v)});"
              "location.replace('/consult.html?'+o.toString()+location.hash)}catch(e){location.replace('/consult.html?" + fixed + "')}})();")
        short_html = ('<!doctype html>\n<html lang="zh-Hant-TW"><head><meta charset="utf-8">\n'
                      '<meta name="viewport" content="width=device-width,initial-scale=1">\n'
                      '<title>預約真人顧問｜免費諮詢｜' + B + '</title>\n<meta name="robots" content="noindex">\n'
                      '<link rel="canonical" href="' + C.SITE_URL + '/consult.html">\n' + og_tags + '\n'
                      '<script>' + js + '</script>\n'
                      '<noscript><meta http-equiv="refresh" content="0;url=/consult.html?' + fixed + '"></noscript>\n'
                      '<style>body{font-family:sans-serif;text-align:center;padding:40px 16px;color:#102c54}</style>\n'
                      '</head><body><p>正在前往預約頁…</p><p><a href="/consult.html?' + fixed + '">沒有自動跳轉請點這裡</a></p></body></html>\n')
        os.makedirs(os.path.join(OUT, code), exist_ok=True)
        W(code + "/index.html", short_html)

    # ===== 404 =====
    W("404.html", page("404.html", f"找不到頁面｜{B}", "找不到頁面", f'<section><div class="wrap" style="text-align:center"><h1 class="h2" style="justify-content:center">找不到這個頁面</h1><p><a class="btn" href="{BASEPRE}index.html">回首頁</a></p></div></section>', noindex=True))

    # ===== SEO 檔 =====
    urls = [(u, TODAY) for u in ["", "knowledge.html", "about.html", "consult.html", "privacy.html"]] + [(f"articles/{a['slug']}.html", a.get("updated", a["published"])) for a in ARTICLES] \
           + ([(f"local/{p['slug']}.html", p["published"]) for p in LOCAL_PAGES] if LOCAL_SEO else [])
    W("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"<url><loc>{C.SITE_URL}/{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n")
    W("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /thanks.html\nSitemap: {C.SITE_URL}/sitemap.xml\n")
    W("llms.txt", llms_txt())   # 2026-12-29 給 AI 搜尋看的網站摘要（只寫網站上已有的事實；月繳數字取自 PLANS）
    if C.TRACKING.get("bing_verify"):   # 2026-12-29 Bing 驗證檔（每次 build 重新產生，不會被清掉）
        W("BingSiteAuth.xml", f'<?xml version="1.0"?>\n<users>\n\t<user>{C.TRACKING["bing_verify"]}</user>\n</users>\n')
    W(".nojekyll", "")
    dom =C.SITE_URL.split("//")[1]
    if "example.com" not in dom and "github.io" not in dom: W("CNAME", dom + "\n")
    print("built", OUT, len(urls), "indexed pages")

# ================= 2026-12-29 縣市 × 當品在地頁（local/<slug>.html） =================
# 資料驅動：加一個縣市＝在 LOCAL_PAGES 加一筆（county、item、文案、在地段落與出處、FAQ、案例編號）。LOCAL_SEO=off 全部不產生（首頁、借款知識的入口區塊與文章回連也一起拿掉）。
# 規則：在地段落只寫查得到出處的一般事實（附來源）；不寫店名、地址、電話、營業時間；案例只用 CASES 既有的（以大頭貼編號 c1～c7 指定），沒有相符就不放。
LOCAL_SEO = os.environ.get("LOCAL_SEO", "on").lower() != "off"
LOCAL_UTM = "utm_source=site&utm_medium=local_page&utm_campaign=local_seo&utm_content="   # 表單備註會記成 ch=W＋utm_content=<頁面 slug>
# 當品共用骨架：每個主題有兩種寫法，各頁挑不同組合（{c}＝縣市名），避免同當品頁互相太像
LOCAL_ITEMS = {
    "scooter": dict(name="機車", verb="騎", art="scooter-pawn-loan", img="art-budget.jpg", topics={
        "eval": ("{c}機車借款，當舖會看哪些地方？", "<ul><li>車款、排氣量與二手行情</li><li>車齡、里程與車況</li><li>是否本人名下、有沒有分期</li><li>每月能穩定還多少</li></ul><p>各項怎麼影響額度，詳見<a href=\"../articles/scooter-pawn-loan.html\">機車借款怎麼借？準備與額度重點</a>。</p>"),
        "eval2": ("機車能借多少？先看車，再看怎麼還", "<p>車子本身（年份、里程、車況、行情）決定估價範圍；你的收入決定借多少、分幾期才不吃力。照實說明，評估會比較順利。影響額度的因素整理在<a href=\"../articles/scooter-pawn-loan.html\">機車借款怎麼借？準備與額度重點</a>。</p>"),
        "docs": ("{c}機車借款要準備什麼？", "<ul><li>身分證（現場查驗完就拿回）</li><li>行照，部分當舖也看駕照</li><li>機車與鑰匙</li><li>工作或收入說明；分期中的話帶繳款紀錄</li></ul><p>完整清單見<a href=\"../articles/scooter-pawn-loan.html\">機車借款怎麼借？準備與額度重點</a>。</p>"),
        "docs2": ("出門驗車前，帶齊這幾樣", "<p>身分證、行照、機車和鑰匙就是基本盤；工作與收入口頭說明即可，領現金也行。存摺、提款卡、密碼都不需要，也不要交出去。</p>"),
        "docs3": ("{c}機車借款要帶的東西：一證、一照、一台車", "<ul><li><strong>一證</strong>：本人身分證，現場查驗用</li><li><strong>一照</strong>：機車行照，確認登記在你名下</li><li><strong>一台車</strong>：機車本身和鑰匙</li></ul><p>工作與收入用口頭說明就可以先評估，務農、打零工、自己做生意都可以談。</p>"),
        "nokeep": ("機車「免留車」是什麼意思？", "<p>我們媒合的方案都是免留車：借款期間車子不交給當舖，照常騎；簽書面契約，依個案條件評估，有機會免抵押，部分個案需辦理動產抵押登記（動產擔保交易法第 5 條）。能不能辦依車況與個案條件評估。法律上怎麼設定，可看<a href=\"../articles/car-loan-no-keep-car.html\">機車、汽車借款免留車和留車差在哪</a>。</p>"),
        "nokeep2": ("免留車和傳統留車，差在哪裡？", "<ul><li><strong>免留車（我們媒合的方案）</strong>：自己照常騎，簽書面契約；有機會免抵押，部分個案需辦理動產抵押登記（有登記的話還清前通常不能過戶）</li><li><strong>留車（當舖傳統做法）</strong>：車交給當舖保管，逾期沒贖回或續當會流當</li></ul><p>比較表見<a href=\"../articles/car-loan-no-keep-car.html\">機車、汽車借款免留車和留車差在哪</a>。</p>"),
        "term": ("傳統留車的到期規則，順便了解", "<p>傳統的留車是把車交給當舖保管，依當舖業法第 21 條，當期至少 3 個月，滿期後 5 日內可以贖回或續當，逾期會流當，詳見<a href=\"../articles/pawn-term-redeem.html\">流當期限與續當規則</a>。</p>"),
        "flow": ("從填表到撥款，大概怎麼走", "<ol><li>線上填表，約 1 分鐘、不查聯徵</li><li>專人依你選的時段聯繫</li><li>媒合合法當舖、說明金額與費用</li><li>驗車、核對身分</li><li>確認契約後撥款</li></ol>"),
        "installment": ("機車還在分期、或登記在家人名下？", "<p><strong>還在分期</strong>：不是一律不能辦，帶繳款紀錄先評估。<strong>登記在家人名下</strong>：通常要車主本人到場或另外確認，不建議用別人名下的車借款。</p>"),
        "prep": ("驗車前可以先做的小準備", "<ul><li>簡單清洗車子</li><li>帶上保養紀錄</li><li>確認燈號、煞車正常</li><li>確認行照與車牌一致</li></ul>"),
        "amount": ("小額週轉，金額怎麼抓比較好？", "<p>以 24 期試算，借 5 萬每月約 2,796 元。建議月繳不要超過收入的三分之一，先算好繳得起多少，再決定借多少。</p>"),
        "fee": ("除了利息，還要付什麼？", "<p>依當舖業法第 20 條，當舖只能收利息和倉棧費（<a href=\"../articles/pawn-storage-fee.html\">倉棧費上限</a>是當金的 5%）。我們免代辦費，可提前還款，無違約金；利息以外要你先付開辦費或名目不清的費用，就要小心。</p>"),
        "scam": ("小額借款，最常遇到的陷阱", "<p>要你交出存摺、提款卡或密碼、扣留身分證正本、借款前先收費、不給書面契約，遇到請直接離開。可先看<a href=\"../articles/legal-pawnshop-check.html\">合法當舖怎麼分辨</a>，或撥 165 反詐騙專線查證。</p>"),
    }),
    "car": dict(name="汽車", verb="開", art="car-loan-no-keep-car", img="art-docs.jpg", topics={
        "eval": ("{c}汽車借款，評估重點有哪些？", "<ul><li>車齡、里程、車況與事故紀錄</li><li>同車款的二手行情</li><li>是否本人名下、原本車貸剩多少</li><li>工作與每月可負擔的金額</li></ul><p>詳細說明見<a href=\"../articles/car-loan-no-keep-car.html\">機車、汽車借款免留車和留車差在哪</a>。</p>"),
        "eval2": ("汽車可以借多少？三件事決定", "<p>車子值多少、車子身上還有沒有貸款、你每月能還多少。車價高但車貸還剩不少，可以安排的空間就會變小；三件事照實告訴顧問，評估會比較順利。</p>"),
        "docs": ("{c}汽車借款要準備的資料", "<ul><li>身分證（現場核對即可）</li><li>行照與駕照</li><li>車輛本身</li><li>工作或收入說明；有車貸的話帶餘額與繳款紀錄</li></ul><p>完整說明見<a href=\"../articles/car-loan-no-keep-car.html\">機車、汽車借款免留車和留車差在哪</a>。</p>"),
        "docs2": ("出發前把這些準備好", "<p>身分證、行照與駕照是基本盤；還在繳車貸的話，把貸款餘額和最近的繳款紀錄整理好，能省下來回確認的時間。存摺、提款卡、網銀密碼任何時候都不需要交出去。</p>"),
        "nokeep": ("汽車免留車是什麼？車真的可以照常開嗎？", "<p>可以照常開，我們媒合的方案都是免留車。免留車簽書面契約，依個案條件評估，有機會免抵押，部分個案需辦理動產抵押登記（動產擔保交易法第 5 條），有登記的話還清前車子通常不能隨意過戶或再設定擔保。不是每台車都適用，依合作當舖評估。延伸閱讀：<a href=\"../articles/car-loan-no-keep-car.html\">機車、汽車借款免留車和留車差在哪</a>。</p>"),
        "nokeep2": ("免留車和留車，哪個是我們的方案？", "<ul><li><strong>免留車（我們媒合的方案）</strong>：簽書面契約，車照常開；有機會免抵押，部分個案需辦理動產抵押登記；評估多看車籍與原有車貸</li><li><strong>留車（當舖傳統做法）</strong>：民法質權，車交給當舖，借款期間不能開</li></ul><p>完整比較表見<a href=\"../articles/car-loan-no-keep-car.html\">機車、汽車借款免留車和留車差在哪</a>。</p>"),
        "loanleft": ("車貸還沒繳完，可以辦嗎？", "<p>不一定不能辦，評估會看車貸餘額、繳款是否正常，以及車價扣掉貸款後還有多少空間。先整理好貸款餘額與最近的繳款紀錄；正在跟銀行協商也可以先評估。</p>"),
        "flow": ("汽車借款的流程", "<ol><li>填表免費評估，不查聯徵</li><li>專人聯繫，了解車況與車貸</li><li>媒合合法當舖、說明條件</li><li>到合作店面驗車與核對文件</li><li>確認契約後撥款</li></ol>"),
        "term": ("傳統留車的當期與流當（說明用）", "<p>傳統的留車依民法質權，車要交給當舖，借款期間不能開；當期至少 3 個月，滿期後 5 日內可贖回或續當，逾期會流當（當舖業法第 21 條）。規則見<a href=\"../articles/pawn-term-redeem.html\">流當期限與續當規則</a>。</p>"),
        "fee": ("費用怎麼看？利息以外的錢", "<p>當舖依法只能收利息與倉棧費，倉棧費上限為當金的 5%（當舖業法第 20 條，見<a href=\"../articles/pawn-storage-fee.html\">倉棧費上限</a>）。我們免代辦費，可提前還款，無違約金。每一項費用都要寫在契約上。</p>"),
        "amount": ("不一定要借滿，先算好月繳", "<p>能估的金額不等於該借的金額。24 期試算：5 萬月繳約 2,796 元、10 萬約 5,591 元、20 萬約 11,183 元；建議月繳不超過收入的三分之一。</p>"),
        "scam": ("汽車借款要避開的陷阱", "<p>要你把車過戶到對方名下、交出存摺提款卡或密碼、借款前先收費、不給書面契約，都是警訊。可先看<a href=\"../articles/legal-pawnshop-check.html\">合法當舖怎麼分辨</a>，或撥 165 反詐騙專線查證。</p>"),
    }),
}
CASE_BY_ID = {c[6]: c for c in CASES}
LOCAL_PAGES = []   # 下方 LOCAL_PAGES_DATA 定義；順序＝入口區塊顯示順序
LOCAL_POS = {"桃園": 0, "台中": 1, "嘉義": 2, "台南": 3, "高雄": 4, "屏東": 5}   # 由北到南，用來找「鄰近縣市」

def local_cta(slug, where):
    return f"../consult.html?{LOCAL_UTM}{slug}"

def local_entry(pre, full=False):
    """首頁（精簡）與借款知識頁（完整）的「各地區借款」入口區塊"""
    if not LOCAL_SEO or not LOCAL_PAGES: return ""
    by = {}
    for p in LOCAL_PAGES: by.setdefault(p["county"], []).append(p)
    css = '<style>.lp-hub{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}.lp-hub .card{padding:14px 16px}.lp-hub b{display:block;color:var(--navy);font-size:17px;margin-bottom:6px}.lp-hub a{display:inline-block;margin:0 8px 4px 0;font-weight:700;color:var(--navy-2)}</style>'
    if not full:   # 首頁：一排小膠囊，不佔版面
        css = '<style>.lp-pills{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0;margin:0}.lp-pills a{display:inline-block;border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 14px;text-decoration:none;font-weight:700;font-size:15px;color:var(--navy-2)}</style>'
        pills = "".join(f'<li><a href="{pre}local/{p["slug"]}.html">{p["kw"]}</a></li>' for p in LOCAL_PAGES)
        return f'{css}<section id="local" style="padding-top:0"><div class="wrap"><h2 class="h2">各地區借款</h2><p class="intro">北中南皆有合作的實體店面，依縣市與當品整理評估重點與月繳試算：</p><ul class="lp-pills">{pills}</ul></div></section>'
    cards = "".join(f'<div class="card"><b>{c}</b>' + "".join(f'<a href="{pre}local/{p["slug"]}.html">{p["kw"]}</a>' for p in ps) + '</div>' for c, ps in by.items())
    return f'{css}<section class="alt" id="local"><div class="wrap"><h2 class="h2">各地區借款</h2><p class="intro">北中南皆有合作的實體店面。依縣市與當品（機車、汽車）整理評估重點、準備資料與月繳試算：</p><div class="lp-hub">{cards}</div></div></section>'

def local_links_for_article(slug):
    if not LOCAL_SEO: return ""
    return "".join(f'<li><a href="../local/{p["slug"]}.html">{p["title"].split("｜")[0]}</a></li>' for p in LOCAL_PAGES if LOCAL_ITEMS[p["item"]]["art"] == slug)

def build_local(W):
    if not LOCAL_SEO: return
    os.makedirs(os.path.join(OUT, "local"), exist_ok=True)
    css = ('<style>.lp-keys{list-style:none;padding:0;margin:14px 0 18px;display:grid;grid-template-columns:1fr 1fr;gap:8px}.lp-keys li{background:var(--sky);border-radius:8px;padding:8px 12px;font-weight:700;color:var(--navy);font-size:15px}'
           '.lp-top{margin:4px 0 8px}.lp-src{font-size:13px;color:var(--muted);line-height:1.6}.lp-src a{color:var(--muted)}.article .cases .grid{grid-template-columns:1fr}.lp-rel{display:flex;flex-wrap:wrap;gap:8px;list-style:none;padding:0}.lp-rel a{display:inline-block;border:1px solid var(--line);border-radius:999px;padding:6px 14px;text-decoration:none;font-weight:700;color:var(--navy-2)}'
           '@media (max-width:620px){.lp-keys{grid-template-columns:1fr}}</style>')
    for p in LOCAL_PAGES:
        it = LOCAL_ITEMS[p["item"]]; c, slug = p["county"], p["slug"]; cta = local_cta(slug, "")
        keys = ["合法當舖，月利率 2.5% 照規定", f"可評估免留車，車照常{it['verb']}", "初步評估不查聯徵、不留紀錄", "免代辦費，可提前還款，無違約金", "信用不良、已經有借也可以評估"]
        secs = "".join(f'<h2>{it["topics"][k][0].format(c=c)}</h2>{it["topics"][k][1].format(c=c)}' for k in p["topics"])
        lh, lhtml = p["local"]
        src = "".join(f'<br>・<a href="{u}" rel="nofollow noopener" target="_blank">{n}</a>' for n, u in p.get("src", []))
        local_html = f'<h2>{lh}</h2>{lhtml}' + (f'<p class="lp-src">資料來源：{src}</p>' if src else "")
        # 案例：縣市＋當品都相符 → 「X近期成交案例」；沒有的話可放「同當品、鄰近縣市」一則（near_cases）→「鄰近地區成交案例」（卡片上會寫出縣市）
        cs = [CASE_BY_ID[i] for i in p.get("cases", [])] or [CASE_BY_ID[i] for i in p.get("near_cases", [])]
        if not p.get("cases") and p.get("near_cases"): p = dict(p, cases_h="鄰近地區成交案例")
        cases_html = ""
        if cs:
            cards = "".join(f'<div class="case"><img class="av" src="../assets/img/cases/{im}.webp" alt="" width="64" height="64" loading="lazy" decoding="async"><div class="cb"><div class="who"><b>{cc} {n}</b><span class="amt">{a}</span></div><div class="meta">{j}{("・" + pp) if pp else ""}</div><p>{t}</p></div></div>' for cc, n, j, pp, a, t, im in cs)
            cases_html = f'<h2>{p.get("cases_h", c + "近期成交案例")}</h2><div class="cases"><div class="grid">{cards}</div></div>'
        faq = p["faq"]
        same_c = [o for o in LOCAL_PAGES if o["county"] == c and o is not p]
        near = sorted([o for o in LOCAL_PAGES if o["item"] == p["item"] and o is not p], key=lambda o: abs(LOCAL_POS[o["county"]] - LOCAL_POS[c]))[:3]
        rel_local = "".join(f'<li><a href="{o["slug"]}.html">{o["kw"]}</a></li>' for o in same_c + near)
        arts = [a for s in [it["art"]] + p.get("arts", []) + ["vehicle-loan-interest"] for a in ARTICLES if a["slug"] == s]   # 2026-12-29 加連到機車汽車利息文章（只加一篇，避免在地頁彼此太像）
        rel_arts = "".join(f'<li><a href="../articles/{a["slug"]}.html">{a["title"]}</a></li>' for a in arts)
        body = f'''{css}<div class="wrap"><nav class="crumbs" aria-label="麵包屑"><a href="../index.html">首頁</a> › <a href="../knowledge.html#local">各地區借款</a> › {p["kw"]}</nav>
<article class="article lp"><span style="display:inline-block;font-size:12px;background:#eef4fb;color:#163a6e;border-radius:20px;padding:1px 10px;font-weight:700;margin-top:18px">{c}・{it["name"]}借款</span>
<h1>{p["h1"]}</h1><p class="meta">{B}編輯部・更新於 {p["published"]}</p>
<p><strong>{p["lead"]}</strong></p>
<ul class="lp-keys">{"".join(f"<li>{k}</li>" for k in keys)}</ul>
<p class="lp-top"><a class="btn" href="{cta}" data-cta="local-top" data-lp-cta>免費評估{c}{it["name"]}借款 <span class="arr"></span></a></p>
{p["intro"]}{secs}{local_html}{cases_html}
<h2>{it["name"]}借款月繳試算</h2>{pay_table()}<p class="rate-note">※ {C.RATE_NOTE}</p>
<h2>常見問題</h2>{faq_html(faq)}
<p class="note">本頁為一般性資訊整理，不構成個別財務建議；實際借款金額、利率、期數與費用，以合作當舖核定及契約為準。</p>
<div class="cta-band" style="--cta:url(../img/cta-city.jpg);margin:32px 0"><h2>{p["cta_h"]}</h2><p>免費評估、不查聯徵，專人依您選的時段聯繫，聽完條件再決定。</p><a class="btn" href="{cta}" data-cta="local-band" data-lp-cta>預約真人顧問 <span class="arr"></span></a></div>
<h2>其他地區與當品</h2><ul class="lp-rel">{rel_local}</ul>
<h2>延伸閱讀</h2><ul>{rel_arts}</ul></article></div>
<script>(function(){{try{{var s=JSON.parse(sessionStorage.getItem("src_last")||"null");if(s&&s.utm_source&&s.utm_source!=="site")[].forEach.call(document.querySelectorAll("a[data-lp-cta]"),function(a){{a.href=a.href.split("?")[0]}})}}catch(e){{}}}})();</script>'''
        url = C.SITE_URL + "/local/" + slug + ".html"
        ld = [{"@context": "https://schema.org", "@type": "Service", "name": p["kw"], "serviceType": f"{it['name']}借款媒合（合法當舖）", "description": p["desc"], "url": url,
               "provider": {"@type": "FinancialService", "name": B, "url": C.SITE_URL + "/"}, "areaServed": [{"@type": "AdministrativeArea", "name": x} for x in (p["area"] if isinstance(p.get("area"), list) else [p.get("area", c)])]},
              crumbs_ld([("首頁", ""), ("各地區借款", "knowledge.html#local"), (p["kw"], "local/" + slug + ".html")]), faq_ld(faq)]
        W(f"local/{slug}.html", page(f"local/{slug}.html", p["title"], p["desc"], body, "knowledge.html", ld, it["img"], published=None))

# ---- 在地頁資料（加縣市＝加一筆）。在地段落的數字都來自下列官方出處（2026-12-29 查證原表）----
SRC_MOTC = ("交通部統計處「113年民眾日常使用運具狀況調查」統計表，附表11 外出民眾運具次數市占率（按居住縣市）", "https://www.motc.gov.tw/ch/app/data/doc?id=56&module=survey&detailNo=1387600371127422976&serno=202506260000&type=s")
SRC_TC = ("臺中市政府交通局「113年統計年報」表2-1 臺中市機動車輛登記數", "https://www.traffic.taichung.gov.tw/df_ufiles/f/113年臺中市政府交通局統計年報.pdf")
_F = {   # 常用 FAQ（各頁再配上自己特有的題目）
    "nokeep_s": ("機車免留車，借款期間可以照常騎嗎？", "可以先評估。免留車是車子由您繼續使用，簽書面契約；有機會免抵押，部分個案需辦理動產抵押登記；能不能辦、可以借多少，依車況與個案條件由合作當舖評估。"),
    "nokeep_c": ("汽車免留車，車子真的可以照常開嗎？", "可以先評估。免留車的車子由您繼續使用，會簽書面契約；依個案條件評估，有機會免抵押，部分個案需依動產擔保交易法辦理動產抵押登記，有登記的話還清前通常不能任意過戶或再設定其他擔保。"),
    "m5": ("機車借 5 萬，每月要繳多少？", "以月利率 2.5%、24 期本息平均攤還試算，每月約 2,796 元，總還款約 67,104 元。實際金額、利率與期數依合作當舖核定為準。"),
    "m10": ("借 10 萬每月要繳多少？", "以月利率 2.5%、24 期本息平均攤還試算，每月約 5,591 元，總還款約 134,184 元。實際金額、利率與期數依合作當舖核定為準。"),
    "m20": ("汽車借 20 萬，每月要繳多少？", "以月利率 2.5%、24 期本息平均攤還試算，每月約 11,183 元，總還款約 268,392 元。能不能借到這個金額依車況與還款能力評估，實際以合作當舖核定為準。"),
    "credit": ("信用不良，或已經有其他借款，還能評估嗎？", "可以先評估。信用不良、遲繳、協商中、已經有借款，都可以先評估看看；初步評估不查聯徵、不留紀錄。"),
    "prepay": ("手頭寬裕了，可以提前還清嗎？", "可以提前還款，無違約金。"),
    "fee": ("申請前要先付任何費用嗎？", "不用。免代辦費，我們不會在撥款前向您收取任何費用，也不會要求您交付存摺、提款卡或密碼；有人這樣要求，請撥 165 反詐騙專線查證。"),
    "cash": ("沒有薪轉、領現金，可以辦機車借款嗎？", "可以先評估。滿 20 歲、有工作就可以先評估，現金薪、打工收入都可以說明，實際條件依合作當舖核定為準。"),
    "installment": ("機車還在分期，可以拿來借款嗎？", "要看分期狀況與車籍是否有設定，不是一律不行。建議帶著分期繳款紀錄先評估，由合作當舖確認是否能辦理。"),
    "family_s": ("機車登記在家人名下，可以借嗎？", "通常需要車主本人到場或另外確認，各家當舖規定不同。為了保障雙方，不建議用不是自己名下的車借款。"),
    "name_c": ("車子登記在配偶或家人名下，可以辦汽車借款嗎？", "一般要由登記的車主本人辦理，或依合作當舖規定另外確認。用不是自己名下的車借款容易有糾紛，建議先跟顧問說明實際狀況。"),
    "old_s": ("機車車齡比較久，還能借嗎？", "不是一律不行。車齡越新、里程越少，殘值通常越高；車齡較久的車，會依車況、車款行情評估，可借金額可能比較少。"),
    "loanleft": ("車貸還沒繳完，可以辦汽車借款嗎？", "不一定不能辦，但評估會比較細，要看原本車貸的餘額、繳款狀況與車價。建議先整理好貸款餘額與繳款紀錄再申請評估。"),
    "transfer": ("汽車借款要把車過戶給當舖嗎？", "不用。免留車的車子還是登記在您名下；有機會免抵押，部分個案需辦理的是動產抵押登記，也不是過戶。若有人要求先把車過戶到對方或第三人名下，請特別小心並先確認契約內容。"),
}
LOCAL_PAGES.extend([
    dict(slug="taichung-scooter-loan", county="台中", area="台中市", item="scooter", kw="台中機車借款", published="2026-12-29",
         title="台中機車借款｜合法當舖、免留車評估、月繳試算｜超信AI", h1="台中機車借款：合法當舖評估，車照常騎",
         desc="台中機車借款怎麼辦？整理當舖評估重點、準備資料、免留車的意思與流程；月利率 2.5%、24 期試算借 5 萬月繳 2,796 元。初步評估不查聯徵，北中南皆有合作實體店面。",
         lead="依交通部 113 年調查，台中市民外出約有近五成的運具次數是騎機車。需要週轉、又不想把車交出去，可以先了解免留車怎麼評估。",
         intro="<p>這頁整理台中朋友用機車借款前最常問的幾件事：當舖會看什麼、要帶什麼、免留車是什麼意思、從填表到撥款怎麼走，以及小額週轉的金額怎麼抓。看完再決定要不要評估，不用急。</p>",
         topics=["eval", "docs", "nokeep", "flow", "amount"],
         local=("台中外出騎機車的比例", "<p>依交通部統計處 113 年「民眾日常使用運具狀況調查」，台中市民外出的運具次數中，機車約占 48.8%，高於全國的 43.7%；機車加上汽車等私人機動運具合計約 81.6%，公共運輸約 9.0%。台中市政府交通局統計年報也顯示，113 年底台中市登記的機車約 187.6 萬輛，每千人約 656 輛。</p><p>如果機車是每天要用的代步工具，借款時可以先評估免留車，借款期間車子照常騎。</p><p>在台中也有合作的實體店面；填表後專員會依你選的時段來電，說明可以到哪裡驗車、要帶什麼。</p>"),
         src=[SRC_MOTC, SRC_TC], cases=[],
         faq=[("在台中用機車借款，要到店裡辦嗎？", "需要。驗車與核對身分要本人到合作的實體店面；填表後專員會先說明地點與要帶的東西。"), _F["nokeep_s"], _F["m5"], _F["credit"]],
         cta_h="台中的機車族，先免費評估看看", arts=["pawn-loan-monthly-payment", "legal-pawnshop-check"]),
    dict(slug="taichung-car-loan", county="台中", area="台中市", item="car", kw="台中汽車借款", published="2026-12-29",
         title="台中汽車借款｜免留車評估、車照常開、月繳試算｜超信AI", h1="台中汽車借款：免留車怎麼評估、能借多少",
         desc="台中汽車借款評估看什麼？說明車況、車貸與還款能力怎麼影響金額，免留車的動產抵押是什麼，以及借 10 萬月繳 5,591 元的試算。合法當舖，初步評估不查聯徵。",
         lead="想用車週轉，又每天要開車上班、接送小孩？先看懂台中汽車借款的評估重點、免留車的意思，以及借 10 萬、20 萬每月要繳多少。",
         intro="<p>汽車借款的金額通常比機車大，評估也比較細。下面依序說明合作當舖會看哪些地方、要準備哪些資料、免留車在法律上是怎麼設定，最後用月繳試算幫你抓一個繳得起的金額。</p>",
         topics=["eval", "docs", "nokeep", "flow", "amount"],
         local=("台中開車的比例，六都最高", "<p>依交通部統計處 113 年調查，台中市民外出使用自用小客車的運具次數約占 31.4%，在六都中最高，也高於全國的 26.6%；私人機動運具合計約 81.6%。台中市政府交通局統計年報顯示，113 年底台中市登記的小客車約 103.4 萬輛、機車約 187.6 萬輛（每千人約 656 輛）。同一份運具調查裡，台中機車約占 48.8%，汽車和機車在台中都很常見。</p><p>車子每天要用的話，借款期間很難交出去，汽車借款可以先評估免留車。</p><p>合作的實體店面北中南都有，台中的車主送出表單後，專員會先電話了解車況與車貸，再約時間驗車。</p>"),
         src=[SRC_MOTC, SRC_TC], cases=["c4"],
         faq=[("住台中山線或海線，也可以申請嗎？", "可以。填表時現居縣市選台中市，專員依您選的時段聯繫，再說明就近的合作店面。"), _F["nokeep_c"], _F["m10"], _F["name_c"], ("台中哪裡可以辦理？", "到合作的實體店面驗車與簽約。填表時現居縣市選台中市，專員聯繫時會告訴您地點。")],
         cta_h="台中的車主，先免費評估看看", arts=["pawn-loan-monthly-payment", "legal-pawnshop-check"]),
    dict(slug="kaohsiung-scooter-loan", county="高雄", area="高雄市", item="scooter", kw="高雄機車借款", published="2026-12-29",
         title="高雄機車借款｜免留車評估・借5萬月繳2,796元｜超信AI", h1="高雄機車借款：每天要騎車，也可以先評估",
         desc="高雄機車借款怎麼估價？說明車況與還款能力怎麼影響金額、免留車與傳統留車的差別、留車的到期規則，以及小額借款常見陷阱。合法當舖，初步評估不查聯徵。",
         lead="依交通部 113 年調查，高雄外出騎機車的運具次數占比是六都最高。需要一筆小額週轉、又不能沒有車騎，這頁整理機車借款的估價方式、留車與免留車的差別，以及借款前要避開的陷阱。",
         intro="<p>不少人擔心機車一拿去借款就不能騎。其實我們媒合的方案都是免留車，車照常騎；把車交給當舖保管的留車，是當舖的傳統做法。下面先把兩種方式的差別看懂。</p>",
         topics=["eval2", "docs2", "nokeep2", "term", "scam"],
         local=("高雄的機車使用比例，六都第一", "<p>依交通部統計處 113 年調查，高雄市民外出的運具次數中，機車約占 55.1%，在六都中最高，比全國的 43.7% 高出約 11 個百分點；私人機動運具合計約 81.2%，公共運輸約 10.2%。開車（自用小客車）約 24.4%，低於全國的 26.6%，在高雄外出騎車比開車普遍得多。</p><p>如果機車每天都要騎，借款時能不能繼續騎，可能比能借多少更重要。</p><p>南部同樣有合作的實體店面，高雄的朋友填完表，由專員打電話說明就近辦理的地點與流程。</p>"),
         src=[SRC_MOTC], cases=[], near_cases=["c7"],   # 屏東（鄰近）機車
         faq=[("每天要騎車上班或送外送，機車可以不留在當舖嗎？", "可以先評估免留車。車子由您繼續使用，會簽書面契約；有機會免抵押，部分個案需辦理動產抵押登記；能不能辦依車況與個案條件而定。"), _F["old_s"], _F["prepay"], ("高雄要去哪裡辦理？", "填表後由專員聯繫說明地點；驗車與核對身分需要本人到場。")],
         cta_h="高雄的朋友，先免費評估", arts=["id-document-loan-risk", "legal-pawnshop-check"]),
    dict(slug="kaohsiung-car-loan", county="高雄", area="高雄市", item="car", kw="高雄汽車借款", published="2026-12-29",
         title="高雄汽車借款｜免留車、車貸未繳完也可評估｜超信AI", h1="高雄汽車借款：車貸還沒繳完、協商中，也可以先評估",
         desc="高雄汽車借款，車子還有貸款或正在跟銀行協商也可以先評估。說明汽車估價三件事、免留車與留車比較、車貸未繳完怎麼處理與常見陷阱。合法當舖，初步評估不查聯徵。",
         lead="車子還有貸款、或正在跟銀行協商，是很多人以為借不到的原因。這頁說明高雄汽車借款怎麼評估、免留車與留車差在哪，以及車貸還沒繳完要準備什麼。",
         intro="<p>汽車借款不是只看車價。車子身上還有沒有貸款、你目前的收入與每月負擔，都會影響可以安排的金額。下面一段一段說明，最後附上高雄近期一則用汽車評估的成交案例。</p>",
         topics=["eval2", "docs2", "nokeep2", "loanleft", "scam"],
         local=("高雄的用車情況", "<p>依交通部統計處 113 年調查，高雄市民外出使用自用小客車的運具次數約占 24.4%，機車約 55.1%，私人機動運具合計約 81.2%。這個比例低於全國的 26.6%，公共運輸約 10.2%。在高雄，開車的比例比騎車低，但只要家裡的車是上班、接送或載貨要用的，借款期間就很難交出去，所以通常會先評估免留車。</p><p>高雄的車主填表後，專員會先在電話裡確認車貸與車況，再說明可以到哪一間合作店面驗車。</p>"),
         src=[SRC_MOTC], cases=["c1"],
         faq=[_F["loanleft"], ("正在跟銀行協商，還能用汽車評估嗎？", "可以先評估。協商中、信用不良也可以評估看看，合作當舖會看車況、原有貸款與您的還款能力；初步評估不查聯徵、不留紀錄。"), ("高雄汽車借款，車子要開到店裡嗎？", "要。驗車需要看車子本身，請本人開到合作店面，帶身分證、行照與駕照；地點由專員聯繫時說明。"), ("汽車借款可以提早還清嗎？會不會多收錢？", "可以提前還款，無違約金。實際還款方式依契約為準。")],
         cta_h="高雄的車主，先免費評估", arts=["negotiation-borrow", "bad-credit-loan"]),
    dict(slug="chiayi-scooter-loan", county="嘉義", area=["嘉義市", "嘉義縣"], item="scooter", kw="嘉義機車借款", published="2026-12-29",
         title="嘉義機車借款｜嘉義市、嘉義縣皆可評估・免留車｜超信AI", h1="嘉義機車借款：嘉義市、嘉義縣都可以先評估",
         desc="嘉義機車借款，嘉義市、嘉義縣都可以申請評估。整理機車估價重點、要帶的資料、免留車是什麼、車還在分期怎麼辦，以及利息以外的費用。合法當舖，初步評估不查聯徵。",
         lead="嘉義市、嘉義縣外出騎機車的運具次數占比都高於全國平均。這頁整理嘉義機車借款的評估重點、車還在分期怎麼辦，以及利息以外有哪些費用要看清楚。",
         intro="<p>用機車借款前，常見的兩個疑問是：「我住的地方離市區有點遠，也可以申請嗎？」「車還在繳分期，可以借嗎？」這兩題下面都有答案，也整理了估價重點和費用怎麼看。</p>",
         topics=["eval", "docs2", "nokeep2", "installment", "fee"],
         local=("嘉義市、嘉義縣的交通特性", "<p>依交通部統計處 113 年調查，嘉義市民外出的運具次數中機車約占 52.1%、嘉義縣約 48.1%，都高於全國的 43.7%；公共運輸則分別只有約 4.2% 與 4.4%，遠低於全國的 15.2%。私人機動運具合計，嘉義市約 85.3%、嘉義縣約 85.7%。</p><p>公共運輸比例低的地方，車子每天要用的話，借款時可以先評估免留車。填表時現居縣市選「嘉義市」或「嘉義縣」都可以。</p><p>嘉義市、嘉義縣的朋友都可以填表，專員會依你住的地方，說明就近的合作店面。</p>"),
         src=[SRC_MOTC], cases=[],
         faq=[("住在嘉義縣、不在嘉義市區，也可以申請嗎？", "可以。填表時現居縣市選嘉義縣即可，專員會依您選的時段聯繫，說明就近辦理的方式。"), ("用機車評估，會影響我的信用紀錄嗎？", "初步評估不查聯徵、不留紀錄。實際辦理時的審核方式，依合作當舖規定與契約為準。"), _F["cash"], ("協商中或有卡債，也可以用機車評估嗎？", "可以先評估。協商中、有卡債或已經有其他借款，都可以先跟顧問說明；初步評估不查聯徵、不留紀錄。")],
         cta_h="嘉義的朋友，先免費評估", arts=["no-payroll-loan", "pawn-storage-fee"]),
    dict(slug="chiayi-car-loan", county="嘉義", area=["嘉義市", "嘉義縣"], item="car", kw="嘉義汽車借款", published="2026-12-29",
         title="嘉義汽車借款｜免留車評估、借10萬月繳5,591元｜超信AI", h1="嘉義汽車借款：車照常開，條件先說清楚",
         desc="嘉義汽車借款怎麼評估？說明汽車估價重點、要準備的資料、免留車與傳統留車比較、留車的當期與流當規則，以及費用怎麼看。嘉義市、嘉義縣都可評估，初步評估不查聯徵。",
         lead="嘉義外出開車的運具次數占比高於全國平均。這頁說明嘉義汽車借款怎麼評估、免留車和傳統留車差在哪，以及利息以外的費用。",
         intro="<p>汽車借款有留車和免留車兩種方式，差別在車子由誰保管、法律上怎麼設定擔保；我們媒合的方案都是免留車。下面先說評估重點與準備資料，再用一張表比較兩種方式，最後提醒費用要看哪裡。</p>",
         topics=["eval", "docs2", "nokeep2", "term", "fee"],
         local=("嘉義的用車比例", "<p>依交通部統計處 113 年調查，嘉義市民外出使用自用小客車的運具次數約占 32.2%、嘉義縣約 33.3%，都高於全國的 26.6%；公共運輸只占約 4.2% 與 4.4%。同一份調查中，嘉義市、嘉義縣的私人機動運具合計約 85.3% 與 85.7%，機車則約 52.1% 與 48.1%。也就是說，嘉義外出開車的比例比全國平均高，汽機車加起來超過八成。</p><p>住在嘉義縣的鄉鎮也沒關係，送出表單後由專員來電，告訴你較近的合作店面與要帶的資料。</p>"),
         src=[SRC_MOTC], cases=[],
         faq=[("住嘉義縣，可以辦汽車借款嗎？", "可以先評估。填表時現居縣市選嘉義縣，專員會聯繫說明就近辦理的方式；驗車與核對身分需要本人到場。"), ("嘉義汽車借款，車子可以繼續開去上班嗎？", "可以先評估免留車：簽書面契約、車子照常使用；有機會免抵押，部分個案需辦理動產抵押登記；能不能辦依車況與個案條件而定。"), _F["m20"], _F["fee"]],
         cta_h="嘉義的車主，先免費評估", arts=["pawn-term-redeem", "pawn-storage-fee"]),
    dict(slug="tainan-scooter-loan", county="台南", area="台南市", item="scooter", kw="台南機車借款", published="2026-12-29",
         title="台南機車借款｜驗車準備、免留車評估、月繳試算｜超信AI", h1="台南機車借款：驗車前要準備什麼、能借多少",
         desc="台南機車借款怎麼估價、要帶哪些資料？整理驗車前的小準備、留車與免留車比較，以及小額週轉的金額怎麼抓。合法當舖、月利率 2.5%，初步評估不查聯徵。",
         lead="台南的公共運輸比例在六都中最低，出門多半靠自己的車。這頁整理台南機車借款怎麼估價、要帶哪些資料、驗車前可以先做的準備，以及月繳怎麼抓。",
         intro="<p>第一次用機車借款，最怕的是到了現場才發現少帶東西，或估出來的金額跟想像差很多。先把準備清單和估價的方式看懂，評估會順很多。</p>",
         topics=["eval2", "docs", "nokeep2", "prep", "amount"],
         local=("台南的交通，多半靠自己的車", "<p>依交通部統計處 113 年調查，台南市民外出的運具次數中，私人機動運具合計約 85.1%，是六都最高；公共運輸約 4.9%，是六都最低；其中機車約 53.1%，高於全國的 43.7%；自用小客車約 29.4%，也高於全國的 26.6%。</p><p>車子每天要用的話，可以先評估免留車；驗車前把資料備齊，也能少跑一趟。</p><p>台南的朋友填表後，專員會先在電話裡確認要帶的資料，減少到合作店面來回跑。</p>"),
         src=[SRC_MOTC], cases=[],
         faq=[_F["family_s"], ("驗車時要把機車騎到店裡嗎？", "要。驗車需要看機車本身，請本人騎到合作店面，帶上身分證與行照；地點由專員聯繫時說明。"), ("台南機車借款，申請要先繳錢嗎？", "不用先繳任何費用，也免代辦費。有人要求先匯款或交出存摺、提款卡，請撥 165 反詐騙專線查證。"), ("機車改裝過，會影響估價嗎？", "可能會。大幅改裝有時反而不好估價，評估時把改裝的部分照實說明，由合作當舖依車況判斷。")],
         cta_h="台南的朋友，先免費評估", arts=["pawn-loan-process", "interest-rate-convert"]),
    dict(slug="tainan-car-loan", county="台南", area="台南市", item="car", kw="台南汽車借款", published="2026-12-29",
         title="台南汽車借款｜免留車、動產抵押一次看懂｜超信AI", h1="台南汽車借款：免留車的動產抵押是什麼",
         desc="台南汽車借款免留車怎麼辦？說明免留車有機會免抵押、部分個案的動產抵押登記怎麼辦、汽車估價三件事、準備資料、流程與費用。合法當舖，信用不良也可評估，初步評估不查聯徵。",
         lead="免留車聽起來方便，但它在法律上到底怎麼設定？這頁用白話說明台南汽車借款的免留車、評估重點、準備資料與流程，讓你簽約前心裡有底。",
         intro="<p>很多人聽到「免留車」會擔心是不是比較不正式。其實免留車因為車子不在當舖手上，更需要書面契約來保障雙方；需要辦理抵押的個案，也會依法登記。下面從評估開始，一步一步說明。</p>",
         topics=["eval2", "docs", "nokeep", "term", "fee"],
         local=("台南的用車情況", "<p>依交通部統計處 113 年調查，台南市民外出使用自用小客車的運具次數約占 29.4%，高於全國的 26.6%；私人機動運具合計約 85.1%，是六都最高；公共運輸約 4.9%，是六都最低；機車約 53.1%。車子每天要用的話，汽車借款可以先評估免留車。</p><p>合作的實體店面北中南都有；台南的車主可以先填表，由專員說明免留車的條件、需要時的動產抵押登記流程，以及就近辦理的地點。</p>"),
         src=[SRC_MOTC], cases=[], near_cases=["c1"],   # 高雄（鄰近）汽車
         faq=[("台南汽車借款，跟機車借款差在哪？", "汽車的估價範圍通常比較大，評估也會多看原本的車貸與車籍；機車準備資料比較簡單、金額多半較小。兩種都可以評估免留車，依合作當舖核定為準。"), _F["transfer"], ("信用不良，汽車借款還能評估嗎？", "可以先評估。遲繳、協商中、信用不良都可以評估看看，合作當舖會看車況與還款能力，不是只看信用紀錄。"), ("台南汽車借 10 萬，每月繳多少？", "以月利率 2.5%、分 24 期試算，每月約 5,591 元，24 期總共約 134,184 元；實際依合作當舖核定為準。")],
         cta_h="台南的車主，先免費評估", arts=["pawn-loan-process", "bad-credit-loan"]),
    dict(slug="taoyuan-scooter-loan", county="桃園", area="桃園市", item="scooter", kw="桃園機車借款", published="2026-12-29",
         title="桃園機車借款｜分期中也可評估・免留車｜超信AI", h1="桃園機車借款：車還在分期，也可以先問",
         desc="桃園機車借款，車還在分期、沒有薪轉也可以先評估。整理機車估價重點、要帶的資料、留車與免留車比較與申請流程，附桃園近期成交案例。合法當舖，初步評估不查聯徵。",
         lead="機車還在繳分期、或領的是現金薪，常被以為不能借。這頁整理桃園機車借款的評估方式、準備資料與流程，以及桃園近期一則用機車評估的案例。",
         intro="<p>想借的金額和評估出來的金額，有時候會有落差。先了解當舖怎麼估價、自己每月能負擔多少，就比較能抓出合理的數字。</p>",
         topics=["eval2", "docs2", "nokeep", "flow", "installment"],
         local=("桃園外出的運具比例", "<p>依交通部統計處 113 年調查，桃園市民外出的運具次數中，機車約占 42.3%，和全國的 43.7% 相近；公共運輸約 12.9%，私人機動運具合計約 73.1%；自用小客車約 29.3%，略高於全國的 26.6%。</p><p>北部也有合作的實體店面，桃園的朋友填表後，專員會依你選的時段聯繫，說明在哪裡驗車。</p>"),
         src=[SRC_MOTC], cases=["c5"],
         faq=[_F["installment"], ("機車借款需要本人到場嗎？", "驗車與核對身分需要本人到場。當舖依當舖業法要查驗身分證件，現場查驗完就會還給您，身分證正本不要讓人帶走。"), ("機車可以借到 10 萬嗎？", "要看車款、車齡、車況與還款能力，沒有固定數字。評估後的金額可能比原本想借的少，顧問會說明可行的金額與月繳，您再決定。"), ("不住桃園市區，也可以申請嗎？", "可以。填表時現居縣市選桃園市，專員會依您選的時段聯繫，說明就近辦理的方式。")],
         cta_h="桃園的朋友，先免費評估", arts=["no-payroll-loan", "pawn-loan-monthly-payment"]),
    dict(slug="pingtung-scooter-loan", county="屏東", area="屏東縣", item="scooter", kw="屏東機車借款", published="2026-12-29",
         title="屏東機車借款｜沒薪轉、務農也可評估・免留車｜超信AI", h1="屏東機車借款：沒有薪轉、務農，也可以先評估",
         desc="屏東機車借款，沒有薪轉、務農或自營也可以先評估。整理機車估價方式、準備資料、免留車的意思、傳統留車的到期規則與費用，附屏東近期成交案例。初步評估不查聯徵。",
         lead="沒有薪轉、務農或自營，也可以先評估。這頁說明屏東機車借款怎麼評估、要帶什麼、免留車的意思，以及傳統留車的到期規則。",
         intro="<p>銀行看薪轉和勞保，合法當舖的評估方式不同：滿 20 歲、有工作就可以先評估，務農、自營、領現金都可以說明。下面整理機車借款前要知道的重點。</p>",
         topics=["eval", "docs3", "nokeep", "term", "prep"],
         local=("屏東騎機車的比例，本島最高", "<p>依交通部統計處 113 年調查，屏東縣民外出的運具次數中，機車約占 58.3%，是本島各縣市最高，全國平均是 43.7%；私人機動運具合計約 88.8%，公共運輸約 4.1%，自用小客車約 26.7%，和全國的 26.6% 差不多，騎車明顯比開車普遍。如果機車是每天要用的車，借款時可以先評估免留車。</p><p>住在屏東的鄉鎮也能申請；專員會在電話中說明就近的合作店面，以及驗車要準備什麼。</p>"),
         src=[SRC_MOTC], cases=["c7"],
         faq=[("住在屏東的鄉鎮，也可以申請嗎？", "可以。填表時現居縣市選屏東縣，專員會依您選的時段聯繫，說明就近辦理的方式。"), ("屏東的機車車齡比較久，也能評估嗎？", "可以先評估。車齡較久的機車殘值通常較低，可借金額可能比較少，但不是一律不行，依車況與車款行情判斷。"), ("務農或自營，收入不固定，要怎麼說明？", "照實說明目前的工作與大概的收入就可以，不一定要有薪轉或勞保。顧問會依您的狀況說明可行的方式，實際條件依合作當舖核定為準。"), ("屏東機車借款，評估要收費嗎？", "評估免費、免代辦費，撥款前不會向您收取任何費用。")],
         cta_h="屏東的朋友，先免費評估", arts=["no-payroll-loan", "pawn-term-redeem"]),
])
for _p in LOCAL_PAGES: assert all(k in LOCAL_ITEMS[_p["item"]]["topics"] for k in _p["topics"]) and all(i in CASE_BY_ID for i in _p["cases"] + _p.get("near_cases", [])) and len(_p["faq"]) >= 3

if __name__ == "__main__":
    build()
