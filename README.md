# 超信AI金融顧問 官網

靜態網站：`build.py` 產生 `docs/`，GitHub Pages 從 main 分支的 `/docs` 發布。

> 這是 **public repo**：不寫入金鑰、群組或帳號資訊、個資、內部網址或營運細節。
> **每次改版都要在 `CHANGELOG.md` 最上面加一條**（日期、改了什麼、為什麼、commit、影響、怎麼還原）。

## 建置與部署
1. 改內容改 `build.py`／`articles_src/`，改設定改 `site_config.py`，改樣式與行為改 `assets/`。
2. `python -X utf8 build.py` → 產出到 `docs/`。
3. 本機驗證（見「測試」）。
4. `git add <指定檔案>`（不要 `git add -A`）→ commit → push main。Pages 設定為「從分支部署：main /docs」，約 1 分鐘上線（不使用 Actions）。
5. 更新 `CHANGELOG.md`。

正式網址：https://supertrust-ai.github.io/ （有正式網域時改 `site_config.SITE_URL`，會自動產 CNAME）

## 檔案結構
- `build.py`：全部頁面（共用頁首頁尾、SEO、JSON-LD、sitemap、robots）。css／js 的 `?v=` 是檔案內容雜湊，內容改了版本號就變，不會新頁面配到舊快取。
- `site_config.py`：網址、品牌、公司資訊、追蹤碼 ID、Google 表單欄位對應、第二層標記。
- `assets/css/site.css`；`assets/js/site.js`（選單、來源記錄、追蹤事件）、`form.js`（第一層表單）、`form2.js`（感謝頁第二層）；`assets/img/`。
- `articles_src/<slug>.json`：文章（title、desc、cat、img、sections[h2,html]、faq[q,a]、published）；較早的 4 篇在 `build.py` 的 `ARTICLES`。
- `test_form.py`、`test_form2.py`、`shots.py`：測試與截圖。
- `docs/`：產出，就是發布的內容。

## 表單送出機制（第一層：consult.html、首頁）
送到 Google 表單 `formResponse`（POST、no-cors，瀏覽器看不到成功或失敗）。Google 表單不能關、不能改題、不能加必填，否則送出會默默失敗。

| Google 表單題目 | 網站欄位 | 送出格式 |
|---|---|---|
| 姓名 | 姓名 | 文字 |
| 電話 | 手機號碼 | 去掉空白與「-」，09 開頭 10 碼 |
| 金額 | 需求金額（大按鈕） | `5 萬以下`／`5～10 萬`／`10～30 萬`／`30 萬以上`／`還不確定` |
| 生日 | 出生年月日（下拉，年份顯示「西元1998年 / 民國87年」） | `YYYY/MM/DD`（西元） |
| 工作 | 目前工作（可打字，點欄位出現常見工作按鈕） | 欄位最後的文字 |
| 現居縣市 | 現居縣市（可打可選：打字篩選 22 縣市、點選或 Enter；對不到不能送） | 22 縣市全名之一（隱藏欄位 `county`） |
| LINE ID | LINE ID（選填） | 沒填送 `未提供`（表單那題必填） |
| 方便聯絡時間 | 方便聯絡的時段（大按鈕） | `都可以`／`上午 9:00–12:00`／`中午 12:00–14:00`／`下午 14:00–18:00`／`晚上 18:00–21:00` |
| 備註 | 補充說明（選填，收合）＋來源 | 見下 |

大按鈕的 value 必須和 Google 表單選項文字一字不差（`build.py` 的 `amounts`／`times`）；要改選項，兩邊一起改並跑 `test_form.py`。

備註格式（有補充說明才有第一行）：
```
補充：<補充說明>
來源：網站<頁面路徑>｜ch=<B|A|W>｜utm_source=…｜utm_medium=…｜utm_campaign=…｜utm_content=…｜utm_term=…｜gclid=…｜fbclid=…｜ref=…｜landing=<第一次帶參數進站的頁面>
```
- 開頭「來源：網站」固定不變，後端靠它辨認網站送的單。
- `ch` 是來源代碼：`utm_source=fb_b` → `B`、`utm_source=fb_a` → `A`、其他或沒有 → `W`（`form.js` 的 `CH`）。
- 其他參數有值才寫，順序固定；值裡的「｜」和換行換成空白。

防灌單：蜜罐欄位 `website` 有填、或進頁 4 秒內送出 → 直接跳感謝頁、不送。

## 來源記錄（site.js）
- 進站網址有 `utm_*`／`fbclid`／`gclid` → 記在 sessionStorage（這次造訪，跨頁保留）；第一次進站的來源另記在 localStorage。
- 送出時用這次造訪的來源；沒有就沿用這台瀏覽器第一次進站的來源。
- 網址只多了 `fbclid`／`gclid`（App 內建瀏覽器常自動加）時，不會蓋掉這次造訪先前的 utm，只補上 fbclid。
- 連結格式：`consult.html?utm_source=<來源>&utm_medium=<媒介>&utm_campaign=<活動>(&utm_content=<素材 ID>)`

## 感謝頁第二層（選填，thanks.html）
第一層送出後出現。用同一份 Google 表單再送一次：必填題沿用第一層的值，備註以 `【第二層補充】` 開頭（`site_config.SUPP_MARK`），後端用電話接回原單。直接打開 thanks.html 不會出現第二層。

題目（都選填，至少填一項才送）：身分證字號（有填才檢查格式）、資金用途（下拉）、工作年資、月薪、名下財產（複選，「皆無」與其他互斥）、是否有薪轉、是否有勞保、是否有其他債務（選「有」可補說明）。除身分證與資金用途外都是大按鈕。

備註格式（沒填的題目不出現那一行；身分證那行格式固定，後端靠它遮罩）：
```
【第二層補充】
身分證字號：A123456789
資金用途：生活週轉
工作年資：1～2 年
月薪：3～4 萬
名下財產：房子、機車
薪轉：有
勞保：有
其他債務：有：卡債 5 萬
```
送出後整塊換成完成畫面（「補充資料已送出」）並捲到頂端；同一工作階段再打開 thanks.html 會顯示已送出、不能重送。

## 手機版設計原則
- 手機（≤620px）第一屏就是表單：標題＋一句說明＋重點一行 → 表單；介紹、月繳表與試算揭露放表單下面（揭露在手機也要看得到）。
- 單欄、輸入框高 ≥ 50px、字 ≥ 16px（iOS 不會自動放大）、錯誤訊息貼在欄位下方、打字改對就清掉錯誤。
- 選項少用大按鈕（金額、時段）；縣市用可打可選的清單（送出值固定是縣市全名）；工作可打字也可點常見選項；生日用下拉。
- ≤820px：表單在畫面上、但送出鈕還沒出現時，底部固定「送出預約申請」；打字時藏起來；送出中轉圈、不能連點。
- 桌機（>820px）左欄文字＋月繳表、右欄表單。

## 測試
本機先起伺服器（只綁本機）：`cd docs && python -m http.server 5410 --bind 127.0.0.1`
- `python -X utf8 test_form.py`：攔截送往 Google 的請求（不會真的送），驗 8 題欄位與備註來源段；4 種情境（來源 B、A、W，以及 B 進站後逛別頁再從只帶 fbclid 的網址回來）。要看到 `ALL PASS`。
- `python -X utf8 test_form_fields.py`：縣市與工作的輸入情境（打「台中」點選、打「臺北」自動補全、Enter、亂打擋下）與生日格式。
- `python -X utf8 test_form2.py`：第一層＋第二層（同樣攔截）：全填、只填兩題、名下財產互斥、空送提示、錯的身分證、完成畫面、重開不重送、Clarity 遮罩。
- `python -X utf8 shots.py`：截圖到 `_shots/`。RWD 比對截圖放 `_review/`。`_shots/`、`_review/`、`*.png` 都在 `.gitignore`，不進版控。
- 真的送出表單會進正式流程，要先取得同意，姓名用 `test` 開頭。

## 追蹤與隱私
- GA4、Meta Pixel、Microsoft Clarity，ID 在 `site_config.TRACKING`（空字串＝不載入）。
- 自訂事件：`cta_click`、`form_start`、`form_field_done`、`form_error`、`form_submit`、`generate_lead`（thanks.html）、`scroll_depth`、`faq_open`、`article_filter`、`search`、`click_phone`／`click_line`、`detail_*`（第二層）。
- 金融類：表單加 `data-clarity-mask`、thanks.html 不載入 Clarity、Clarity 專案設嚴格遮罩；Meta 事件不帶參數。

## 文案紅線
- 不寫：保證核貸、百分百、免審核、包裝、最低利率、秒撥、零費用、2.5% 起。有數字就附「依合作當舖核定及契約為準」。
- 可寫「免留車」與「這是合法當舖的借款，利息公開、皆為低利息。」
- 新文章上線前先逐篇審事實與法條。

## 設定待填（site_config.py）
- `SITE_URL`（正式網域）、`COMPANY`（公司名稱、統編、地址、電話；頁尾、隱私權頁、JSON-LD 自動帶）、`TRACKING.gsc_verify`。
