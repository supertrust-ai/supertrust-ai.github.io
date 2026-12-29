# 改版紀錄（CHANGELOG）

每次改版在最上面加一條：日期、改了什麼、為什麼、commit、影響、怎麼還原。
還原通用做法：`git revert <commit>` → `python -X utf8 build.py` → commit → push main（約 1 分鐘上線）。不要 force push。
這是 public repo：不寫金鑰、帳號、個資、內部網址或營運細節。

---

## 2026-12-29 晚上　免留車「有機會免抵押」口徑＋Bing 驗證
- **改了什麼**：老闆裁定首頁與舊文的「免抵押」保留（「我們介紹的有機會免抵押」）。這兩輪寫的「依個案辦理動產抵押登記」全部對齊成「依個案條件評估，有機會免抵押，部分個案需辦理動產抵押登記」；「還清前不能過戶」只寫在有登記的前提下。範圍：car-loan-no-keep-car、vehicle-loan-interest、scooter-pawn-loan、interest-rate-convert、pawn-storage-fee（寫回「也可評估免留車，有機會免抵押」）、10 個在地頁（`LOCAL_ITEMS` 與 `_F` 的免留車說明、高雄機車與嘉義汽車問答、台南汽車描述）、llms.txt。腳本 `_review/patch_mortgage_20261229.py`（產生腳本重跑會套用）。
- **Bing**：`site_config.TRACKING["bing_verify"]`；首頁 `<head>` 加 `msvalidate.01` meta（只在首頁）；build 產生根目錄 `BingSiteAuth.xml`。
- **還原**：`git revert` 這個 commit。

## 2026-12-29 晚上　口徑：我們媒合的方案都是免留車（月利率最高 2.5%）
- **改了什麼**：老闆裁定「我們介紹的都是免留車，免留車月利率最高 2.5%」。利率文章共用結尾、interest-rate-convert、pawn-storage-fee、pawn-interest-*、vehicle-loan-interest 改成「我們媒合的方案都是免留車，月利率最高 2.5%（年利率最高 30%），實際利率、期數、費用依合作當舖核定與契約為準」，不寫免留車適用哪條法律上限；當舖業法只用在說明質當（留車）與當舖一般規定。car-loan-no-keep-car 補強成「機車、汽車借款免留車和留車差在哪？一張表看懂」（開頭答案、對比表、機車／汽車月繳例、問答 5 題、資料來源、更新日期）。scooter-pawn-loan、10 個在地頁（`LOCAL_ITEMS` 的 nokeep／nokeep2／term 與 3 頁的描述）把留車改成「當舖傳統做法（說明用）」，並連到對比文。llms.txt 服務說明加「媒合的方案皆為免留車」。「免抵押」未動（首頁與 4 篇舊文，待老闆決定）。
- **腳本**：`_review/patch_nokeep_20261229.py`（產生腳本重跑會自動套用）；`_review/test_rate_20261229.py` 擴充對比文與口徑檢查。
- **還原**：`git revert` 這個 commit。

## 2026-12-29 晚上　當舖利率／費用文章 6 篇＋補強 2 篇
- **新增**（`articles_src/`）：pawn-interest-rate-limit（當舖利息多少／法定上限）、pawn-interest-by-amount（金額別速查）、pawn-interest-over-limit（超過 30% 與超收處理）、pawn-vs-bank-finance（當舖／銀行信貸／融資公司比較）、pawn-interest-days（第 19 條計息天數）、vehicle-loan-interest（機車、汽車借款利息）。每篇第一段直接給數字、表格、算式、4～5 題問答（FAQPage）、資料來源（全國法規資料庫）、更新日期，文末 CTA 導 consult.html。
- **補強**：interest-rate-convert 改題為「當舖利率 2.5 分是什麼意思？」並加開頭答案段與 1 萬～20 萬每月利息表、補 1 題問答；民法第 205 條寫法更正為現行條文（超過週年 16% 者，超過部分之約定無效）。pawn-storage-fee 改題為「當舖除了利息還會收什麼？」並加費用總整理表、1 萬列、第 19 條不得預扣、補 1 題問答。
- **`build.py`**：文章支援 `sources`（資料來源清單）、`cta`（文末 CTA 文案）、有 `updated` 時顯示「更新於」；在地頁延伸閱讀加連兩篇利率文章。sitemap、借款知識列表、llms.txt 自動涵蓋（29 → 35 筆）。首頁「借款知識」區塊顯示最新 6 篇，會變成這 6 篇。
- **數字口徑**：只用月利率上限 2.5%、年利率上限 30%、倉棧費上限 5%；月繳用 `PLANS` 同一公式（1 萬 559 元、3 萬 1,677 元為新增金額，同公式計算）。產生腳本 `_review/gen_rate_articles_20261229.py`。
- **測試**：`_review/test_rate_20261229.py`（JSON-LD、題數、字數、數字程式重算、表格逐格核對、禁用詞、內部連結、手機 390、截圖）。
- **查核後修正**（`_review/patch_review_20261229.py`，產生腳本重跑會自動套用）：這批文章文末 CTA 標題改「想借當舖，先請當舖顧問協助評估」；拿掉「免抵押」改「免留車方案（依個案辦理動產抵押登記）」；機車汽車那篇只以留車（質當）月利率 2.5% 上限試算，免留車利率與費用依契約約定；刑法第 344 條改寫成「認定重利時一併計入（第 2 項）」；pawn-storage-fee 第 4 條改「申請籌設、取得許可」並加進資料來源、防詐句改引第 20 條；「規則最明確」改「有專法規範」；摘要的月繳加註「攤還（含本金）」；8 篇自稱統一用「我們」。`_review/test_20261229.py` 首頁重量門檻 60 → 150KB（首頁改顯示最新 6 篇）。
- **還原**：`git revert` 這個 commit。

## 2026-12-29 晚上　llms.txt＋4 篇文章補問答
- **改了什麼**：
  - `build.py` 加 `llms_txt()`，build 時產生 `docs/llms.txt`：一句話說明、主要頁面（首頁、預約真人顧問、借款知識、關於我們）、全部文章與 10 個在地頁（各附一行說明，取自頁面既有描述）、月繳對照（取自 `PLANS`：5 萬 2,796／10 萬 5,591／20 萬 11,183 元）、服務說明。
  - 4 篇文章（legal-pawnshop-check、pawn-loan-monthly-payment、bad-credit-loan、pawn-loan-process）各補 4 題問答，頁面問答與 FAQPage 結構化資料同步產生；答案只用網站其他頁面既有的事實與數字（月繳數字直接引用 `PLANS`）。
  - `articles_src/no-payroll-loan.json` 一處「高利貸」改為「利息過高的非法借貸」（全站禁用詞清零）。
- **查證（未改）**：文章頁、在地頁 CTA 背景圖 `--cta:url(../img/cta-city.jpg)` 寫在 CSS 變數裡，瀏覽器以使用它的 `assets/css/site.css` 為基準解析，實際網址是 `/assets/img/cta-city.jpg`（線上 200）；不是壞圖，不需要改。
- **測試**：`_review/test_geo_20261229.py`（llms.txt 網址對檔、FAQPage 題數＝頁面題數、全站禁用詞、CTA 背景圖載入、手機截圖）。
- **還原**：`git revert` 這個 commit。

## 2026-12-29 下午　送出被擋時記錄是哪幾格（Clarity 標籤＋GA 參數）
- **改了什麼**：`assets/js/form.js` 送出被擋時，GA `form_error` 多帶 `attempt`（第幾次被擋）、`n_bad`（幾格錯），`fields` 照舊（欄位代號，例如 phone,by,agree）；Clarity 設標籤 `form_result=blocked`、`form_blocked=<次數>`、`form_error_fields`、`form_first_error`，並記事件 `form_blocked_1／2／3`。送出成功時 GA `form_submit` 多帶 `attempt`，Clarity 設 `form_result=submitted` 並記事件 `form_submit_ok`。只送欄位代號與次數，**不送客人填的內容**。
- **為什麼**：有客人在填表頁連按 3 次送出都被擋下，事後查不出是哪一格；之後可以在 Clarity 用標籤篩錄影、在 GA 看哪一格最常錯（GA 要先註冊自訂維度才看得到 fields／attempt）。
- **測試**：本機 8 項（被擋兩次的標籤與事件、GA 參數、改對後送出的標籤、標籤與參數都不含姓名電話工作）全過；既有 60 項＋半填訊號 8 項照過。送出請求一律攔下。
- **還原**：`git revert` 這個 commit。

## 2026-12-29 下午　Search Console：sitemap 再提交＋在地頁要求建立索引（未改網站程式）
- **先檢查**：sitemap 29 個網址（含 10 個 /local/ 在地頁），10 個在地頁都 200、canonical 指向自己、沒有 noindex、都在 sitemap 裡。
- **sitemap**：12/28 提交的仍是「無法擷取」（明細寫「無法讀取 Sitemap」、已探索網頁 0）；今天重新提交一次，顯示「已成功提交 Sitemap」，狀態欄仍是「無法擷取」。
- **要求建立索引（今天配額只剩 2 次）**：已送 local/taichung-scooter-loan、local/taichung-car-loan；送到第 3 個就出現「超過配額」。
- **沒送到（明天補）**：local 的 kaohsiung-scooter-loan、kaohsiung-car-loan、chiayi-scooter-loan、chiayi-car-loan、tainan-scooter-loan、tainan-car-loan、taoyuan-scooter-loan、pingtung-scooter-loan（8 頁）；articles 的 no-payroll-loan、pawn-loan-monthly-payment、pawn-loan-process、pawn-storage-fee、pawn-term-redeem、scooter-pawn-loan（6 篇）。
- **收錄狀態（網址審查抽查）**：首頁、consult、knowledge、bad-credit-loan、car-loan-no-keep-car、local/taichung-scooter-loan 都是「網址在 Google 服務中」（有送過要求的都收了）；沒送過的 no-payroll-loan 是「Google 無法辨識的網址」。「網頁」報表仍顯示已建立索引 1 頁（報表有延遲）。
- **還原**：不需要。

## 2026-12-29　縣市 × 當品在地頁 10 頁
- **改了什麼**：`build.py` 加 `LOCAL_ITEMS`（機車／汽車共用主題，每個主題兩三種寫法，重點條列＋連到既有文章）與 `LOCAL_PAGES`（每頁一筆：縣市、當品、標題、在地段落與出處、FAQ、案例編號），產生 `local/<slug>.html` 10 頁：台中、高雄、嘉義、台南 × 機車／汽車，加桃園、屏東機車。每頁有評估重點、準備資料、免留車說明、在地段落（交通部 113 年運具調查等官方數字，附出處；店面說明每頁一句、寫法各不同）、成交案例（只用 `CASES` 既有的：縣市＋當品相符放「X近期成交案例」；沒有的話可放同當品、鄰近縣市一則，標「鄰近地區成交案例」；案例區不放匿名說明小字）、月繳表、4～5 題 FAQ（FAQPage，各頁題目不重複）、Service＋BreadcrumbList schema。首頁加「各地區借款」一排連結、借款知識頁加入口區塊（`#local`）、機車／汽車兩篇文章的延伸閱讀加回連；sitemap 自動涵蓋（19 → 29 筆）。
- **測試檔**：`test_form.py`、`test_form2.py` 的金額選項改成現行的（10～20 萬）。
- **CTA 來源**：在地頁的按鈕帶 `utm_source=site&utm_medium=local_page&utm_campaign=local_seo&utm_content=<slug>`（表單備註記成 ch=W）；這次造訪已經有其他 utm（例如從 /b/ 進來）時，按鈕自動拿掉 utm，不蓋掉原本來源。
- **新增縣市**：在 `LOCAL_PAGES` 加一筆，`LOCAL_POS` 加位置 → build。
- **關掉**：build 時設 `LOCAL_SEO=off`，產出與改版前逐位元組相同。
- **測試**：`_review/test_local_seo_20261229.py` 77 項全過（RWD、meta 唯一、JSON-LD、站內連結、相似度、禁用詞、追蹤碼、CTA 來源）。
- **commit**：`db9964c`。正式站唯讀驗證 29 項全過（10 頁 200、手機 390 不破版、sitemap 29 筆、入口可點、追蹤碼、CTA 來源；未送任何名單）。
- **還原**：`git revert db9964c`；或 `LOCAL_SEO=off` 重建。

## 2026-12-29　填表頁第一屏＋需求金額月付參考＋月繳表加 20 萬
- **改了什麼**：
  - 填表頁第一屏改成短標「填 1 分鐘、不查聯徵、專人回電」＋一行月付「借 5 萬月繳 2,796 元｜借 10 萬月繳 5,591 元※」（`FIRST_VARIANT` 預設 2；首頁不變）。
  - 需求金額選項改成「5 萬以下／5～10 萬／10～20 萬／20 萬以上／還不確定」，每顆按鈕第二行小字月付參考（2,796 內／5,591 內／11,183 內／11,183 起／專員說明），下方一行「※ 月利率 2.5%・24 期試算，依合作當舖核定」（`AMOUNT_HINT` 預設 C）。
  - 月繳表（首頁、填表頁桌機左欄、月繳文章）加 20 萬：月繳 11,183 元、總還款約 268,392 元。`PLANS` 改成用公式算（月利率 2.5%、24 期本息平均攤還，月繳四捨五入、總還款＝月繳×24），並檢查 5 萬、10 萬跟原本手寫數字一致。
- **相容性**：Google 表單「金額」那題是簡答題（任何文字都收），新選項照字送出；轉發、LINE 通知、追蹤表、重複進件（只比電話）、補資料、成效後台都沒有依賴舊選項字串。實送兩筆測試名單（10～20 萬、20 萬以上）回應表金額正確、沒發群。
- **還原**：`git revert` 這個 commit；或 build 時設 `FIRST_VARIANT=off`、`AMOUNT_HINT=off`。

## 2026-12-29　半填訊號（只在 /a/?c= 進來時）
- **改了什麼**：`assets/js/form.js` 加 `sendStart`：從 `/a/?c=<編號>` 進來（utm_source=fb_a、utm_campaign=zq_site、utm_content=zq＋數字），第一次在任何欄位輸入時，送一次編號到另一份只有一題的 Google 表單（`site_config.py` 的 `GFORM_START`）；只送編號、不送任何欄位內容；同一次瀏覽只送一次；失敗不影響填表。`/b/` 與一般進站不送。另外 `build.py` 加了需求金額月付參考的候選開關 `AMOUNT_HINT`（只做本機預覽，預設不出現）。
- **為什麼**：讓專人知道哪些客人填到一半沒送出，可以主動關心。
- **影響**：不改表單欄位與送出資料；名單表單照舊。
- **測試**：本機實測 10 項全過（只送一次、重新整理不重送、/b/ 與一般進站不送、送出後後台判斷為已送出）。
- **還原**：`git revert` 這個 commit，或刪掉 `site_config.py` 的 `GFORM_START` 再 build。

## 2026-12-29　送出錯誤提示加強＋客戶案例（輪播＋卡片＋插畫大頭貼）
- **改了什麼**：
  - `assets/js/form.js`：送出有錯時，送出鈕上方出現錯誤摘要（「還有 N 格要修正：…」，點欄位名直接跳過去，改對自動更新／消失）；捲到第一個有問題的欄位並聚焦（大按鈕單選也聚焦到第一個選項）；先讓目前欄位失焦、等常見工作／縣市清單收起來再捲，修正桌機捲過頭。欄位、必填規則、送出資料都沒改。
  - `build.py`＋`assets/css/site.css`：首頁與填表頁第一屏三個小標下方加「近期成交」單行輪播（7 則、小圓形大頭貼），表單區下方加 7 張案例卡片。`CASES_VARIANT=off` 可整個關掉；`FIRST_VARIANT=1/2/3` 是第一屏候選，只做本機預覽、預設不出現。
  - `assets/img/cases/`：7 張插畫大頭貼（扁平風、非真人照片、無文字），卡片 128px、輪播 52px，webp 每張 1～4KB。
- **為什麼**：真人手機客人約一半看完第一屏就走、真實客人曾被表單錯誤擋兩次才送出；用成交案例補信任感。
- **影響**：案例內容皆匿名（姓＋先生/小姐、縣市、職業大類、金額到萬），對照在本機、不進 repo。填表頁首次載入約 +41KB（主要是大頭貼）。
- **測試**：手機＋桌機 61 項自動測試全過（空白送出、電話格式錯、單格錯、輪播／卡片／大頭貼載入、追蹤碼仍在、頁面重量），本機實送一次測試名單確認不發群。
- **還原**：`git revert` 這個 commit；或只關案例：build 時設 `CASES_VARIANT=off`。

## 2026-12-28　Search Console：重新提交 sitemap＋要求建立索引（未改網站程式）
- **先檢查**：sitemap 內 19 個網址全部 200、robots.txt 只擋 thanks.html、19 頁 canonical 都指向自己、都沒有 noindex、sitemap XML 格式正確（19 筆）。舊專案網址已 404，沒有重複內容。
- **做了什麼**：重新提交 `sitemap.xml`（顯示「已成功提交」，但狀態欄仍是「無法擷取」，新提交常見，隔天再看）；網址審查「要求建立索引」11 頁：首頁、consult、knowledge、articles 的 car-loan-no-keep-car、debt-relief-renewal-liquidation、eight-industries-loan、bad-credit-loan、id-document-loan-risk、interest-rate-convert、legal-pawnshop-check、negotiation-borrow。
- **沒送到（當日配額用完，明天補）**：articles 的 no-payroll-loan、pawn-loan-monthly-payment、pawn-loan-process、pawn-storage-fee、pawn-term-redeem、scooter-pawn-loan（共 6 篇）。
- **還原**：不需要（只是請 Google 來抓）。

## 2026-12-28　短網址 /b/、/a/
- **改了什麼**：新增兩個短網址頁（`build.py` 的 `SHORT` 表產生 `docs/b/index.html`、`docs/a/index.html`），點了立刻轉到 `consult.html` 並帶上固定 utm；`?c=` 的值帶成 `utm_content`，其他參數（例如 fbclid）原樣帶過去。預覽卡（og 標籤）跟 `consult.html` 相同；頁面 noindex、不進 sitemap。

  | 短網址 | 用途代號 | 轉到 |
  |---|---|---|
  | `/b/` | B 線 | `consult.html?utm_source=fb_b&utm_medium=messenger&utm_campaign=c1` |
  | `/b/?c=<編號>` | B 線＋編號 | 同上＋`&utm_content=<編號>` |
  | `/a/` | A 線 | `consult.html?utm_source=fb_a&utm_medium=messenger&utm_campaign=zq_site` |
  | `/a/?c=<編號>` | A 線＋編號 | 同上＋`&utm_content=zq<編號>`（已經是 zq 開頭就不重複加） |
- **為什麼**：原本的連結太長。
- **影響**：落地後的網址與表單備註裡的來源段跟長連結完全一樣（本機與線上實測）。新增短碼：在 `SHORT` 加一列 → build → commit → push。
- **還原**：`git revert` 這個 commit（短網址頁消失，長連結照常可用）。

## 2026-12-28　首頁「方案重點」文案
- **改了什麼**：方案重點改為 6 點（合法立案當舖、利率 2.5% 照規定／免代辦費、免留車、免抵押／信用不良、已經有借也可以評估／北中南皆有實體店面／可提前還款，無違約金／分 24 期月繳）；常見問題的留車題改寫、新增「可以提前還款嗎？」；適用狀況加「已經有借款」；首頁描述同步。commit `30d8df5`。
- **還原**：`git revert 30d8df5`。
## 2026-12-23　網址改為 https://supertrust-ai.github.io/
- **改了什麼**：網站搬到組織網站，網址改成根路徑 `https://supertrust-ai.github.io/`（canonical、og:url、sitemap、robots、JSON-LD 都跟著換）；產出資料夾由 `site/` 改為 `docs/`，Pages 改為「從分支部署：main /docs」，不再使用 Actions workflow。版本庫從單一初始 commit 重新開始，以下各條附的 commit 編號屬於搬遷前的版本庫。
- **為什麼**：網址更短、不帶多餘路徑。
- **影響**：舊網址不再提供；表單送出內容與來源代碼不變，備註裡的頁面路徑改為 `/consult.html` 這類根路徑。
- **還原**：把 `SITE_URL` 與輸出資料夾改回後重新部署。
## 2026-12-23　生日年份顯示西元／民國、工作與縣市可打可選
- **改了什麼**
  - 出生年份選項顯示「西元1998年 / 民國87年」（送出值仍是 `YYYY/MM/DD` 西元）；範圍維持滿 20 歲到 80 歲、由年輕到年長；手機上年份獨佔一列、月日並排。
  - 「目前工作」可直接打字，點欄位會出現常見工作按鈕（上班族、作業員、服務業、餐飲業、司機／外送、工程／營造、業務、自營商／老闆、軍公教、自由業／接案、家管、退休、待業中、其他），點一下填入；送出值＝欄位最後的文字。不用原生 datalist。
  - 「現居縣市」改成可打可選：點欄位展開 22 縣市按鈕清單，打字即時篩選（「臺」「台」視為相同），點選或 Enter 選定；離開欄位時只有一個候選就自動補全，對不到就顯示「請從清單選擇縣市」並擋下送出。送出值一定是 22 縣市全名之一。
  - 縣市與工作在電腦版改為整列；`test_form_fields.py` 測縣市與工作的各種輸入情境。
- **為什麼**：好填、少打字，同時確保縣市一定是固定的全名寫法。
- **影響**：Google 表單 8 題對應與值格式不變。
- **還原**：revert 本次 commit。
## 2026-12-23　勞保改有／沒有、隱私權資料類別對齊實際蒐集欄位（`5a32f39`）
- **改了什麼**：第二層「是否有勞保」改成 有／沒有（備註「勞保：有」或「勞保：沒有」）。隱私權頁第三點與表單內個資告知的資料類別，拿掉已不蒐集的居住地址、公司名稱（C061），「名下汽機車」改「名下財產」，補上「方便聯絡時段」。
- **為什麼**：簡化選項；告知內容要與實際蒐集的欄位一致。
- **影響**：送出欄位對應不變；第二層只有勞保那行的值變。
- **還原**：revert 本次 commit。
## 2026-12-23　金額選項精簡、第二層改版、感謝頁不放 LINE 按鈕（`911cbf6`）
- **改了什麼**
  - 第一層「需求金額」由 7 個改成 5 個：`5 萬以下`、`5～10 萬`、`10～30 萬`、`30 萬以上`、`還不確定`（手機 3＋2 排列）。
  - 第二層拿掉「資金需求」（與第一層金額重複）、「居住地址」（第一層已有縣市）、「公司名稱／職稱」；工作年資、月薪、薪轉、勞保（有（公司）／有（工會）／沒有）、其他債務改大按鈕；「名下汽機車」改為「名下財產」複選（房子、汽車、機車、皆無；皆無與其他互斥）；資金用途維持下拉（8 個選項）。手機單欄、電腦兩欄。
  - 第二層送出後整塊換成完成畫面並捲到頂；同一工作階段再開 thanks.html 顯示已送出、不能重送。
  - 感謝頁與完成畫面拿掉 LINE 按鈕（其他頁維持）。
- **為什麼**：選項少、按鈕好點；不重複問第一層已經填過的資料；送出後要一眼看到已完成。
- **影響**：Google 表單 8 題對應不變（金額題是簡答，任何文字都收）。第二層備註仍以【第二層補充】開頭、身分證那行格式不變；舊的「名下汽機車／資金需求／居住地址／公司名稱」行不再出現，改為「名下財產」。GA4 `generate_lead` 的 amount 參數之後是新區間。
- **還原**：revert 本次 commit。
## 2026-12-23　版本歷史整併
- repo 歷史整併為單一 `Initial commit`，內容與整併前最後一版相同。之後每次改版照常一個 commit 並在這裡記錄 commit 編號；以下較早的條目不再附 commit 編號。

## 2026-12-23　拿掉「諮詢主題」、來源改中性代碼、文件整理
- **改了什麼**
  - 第一層表單（consult.html、首頁）移除「諮詢主題」欄位與必填驗證；備註不再有「諮詢主題：…」一行。`form_submit`、`generate_lead` 事件不再帶主題參數。桌機排列：姓名｜手機、金額、縣市｜工作、時段、LINE ID、生日、補充。
  - 備註來源段的標籤改成中性代碼 `ch=B／A／W`（`utm_source=fb_b` → B、`fb_a` → A、其他或沒有 → W）。
  - README 改寫為開發者文件；新增本檔；公開檔案的註解改成中性說法；`gen_images.py` 不再寫死本機路徑（改讀環境變數 `GEN_PORTRAIT_DIR`）。
- **為什麼**：Google 表單本來就沒有主題這題，少一題、少一分放棄；來源標籤與文件不需要帶內部用語。
- **影響**：Google 表單 8 題對應不變（`test_form.py` 驗過）。備註第一行可能直接是「來源：網站…」，以「來源：網站」與「【第二層補充】」開頭判斷的邏輯都不受影響。手機表單少一題，送出鈕上移約 100px。之前發出、帶舊 utm_source 的連結會記成 `ch=W`（utm_source 原值仍會寫進備註）。
- **還原**：從本機備份取回前一版檔案。

## 2026-12-23　手機版表單優先＋來源標籤
- **改了什麼**：手機／平板第一屏就是表單（月繳表與試算揭露移到表單下，手機也顯示）；單欄、輸入框 ≥ 50px、字 16–17px；金額與時段改大按鈕（value 與 Google 表單選項原字串相同）；補充說明收合；生日下拉縮短標籤、自訂下拉箭頭；≤820px 底部固定送出鈕；送出中轉圈防連點、上一頁還原時解除；打字改對就清錯誤。備註來源段加來源標籤；只帶 fbclid 的網址不再蓋掉同一次造訪的 utm。css／js 版本號改內容雜湊。`test_form.py` 改測 4 種來源；`_review/` 加入 `.gitignore`。
- **為什麼**：多數訪客用手機，要一打開就能填；並且要能從名單分出是哪個連結帶來的。
- **影響**：送出的 8 題值不變；舊快取不會配到新版 js。
- **還原**：從本機備份取回前一版檔案。

## 2026-12-23　README 補齊、移除誤提交截圖

## 2026-12-23　10 篇借款長文＋SEO 修正
- 新增 `articles_src/*.json` 10 篇（sections＋FAQ）；404 絕對路徑、文章 og:type、sitemap lastmod、FAQPage；拿掉「2.5% 起」；依審稿修正措辭。

## 2026-12-23　追蹤碼與官方 LINE 連結
- 接上 GA4、Meta Pixel、Clarity（嚴格遮罩、感謝頁不載入、表單遮罩；Meta 事件不帶參數）；官方 LINE 連結放頁尾、表單下方、手機底部、感謝頁。

## 2026-12-23　填寫提醒文案統一
- 統一為「這是合法當舖的借款，利息公開、皆為低利息」。

## 2026-12-23　上線 GitHub Pages
- push main 自動把 `site/` 上線；暫用 github.io 網址。

## 2026-12-18　感謝頁第二層選填資料
- 感謝頁出現選填詳細資料表單（身分證驗證、債務展開、detail_* 事件）；改成送同一份 Google 表單、備註以【第二層補充】開頭，由後端接回原單。

## 2026-12-18　品牌與當舖媒合改版
- 品牌名、LOGO、favicon、og 圖、品牌色；主打合法當舖媒合、10 萬月繳 5,591 元＋試算條件揭露；月繳表放首頁與預約頁；拿掉 emoji。

## 2026-12-18　初版
- 4 頁＋文章＋隱私權頁、表單接 Google 表單、追蹤、SEO；首屏直接填表、表單下加個資告知。
