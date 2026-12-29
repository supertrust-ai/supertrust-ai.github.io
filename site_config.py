# 網站設定：改這裡再跑 python build.py
SITE_URL = "https://supertrust-ai.github.io"      # GitHub Pages 組織網站（根路徑）；買好網域後改成正式網址（結尾不要 /），會自動產 CNAME
BRAND = "超信AI金融顧問"
BRAND_SHORT = "超信"
TAGLINE = "合法當舖媒合，10萬月繳 5,591 元"
# 月繳試算的揭露（10萬、24期、月利率 2.5%＝年利率 30% → 每月 5,591、總還款 134,184），跟月繳數字一起出現
RATE_NOTE = "試算條件：借款 10 萬元、分 24 期、月利率 2.5%（年利率 30%，當舖業法上限），每月約 5,591 元，總還款約 134,184 元。實際金額、利率、期數與倉棧費等費用依合作當舖核定及契約為準。"

# 公司資訊（頁尾＋隱私權政策用；空字串＝不顯示那一項）
COMPANY = {
    "name": "",          # 公司登記名稱，例：○○有限公司
    "tax_id": "",        # 統一編號
    "address": "",
    "phone": "",         # 例：02-1234-5678
    "hours": "週一至週六 09:00–21:00",
    "email": "",
    "line_url": "https://lin.ee/ON48cNE",      # LINE 官方帳號加好友連結
}

# 追蹤碼（空字串＝不載入）
TRACKING = {
    "ga4": "G-HFVHRYNE1L",           # GA4 評估 ID（資源「超信官網」）
    "meta_pixel": "1231239952734120",    # Meta 資料集「超信官網」
    "clarity": "zxco1w3hmq",       # Microsoft Clarity 專案 ID（熱點圖、錄影）；金融類：已設「嚴格遮罩」，感謝頁不載入、表單加 data-clarity-mask
    "gsc_verify": "",    # Google Search Console 驗證碼（meta 標籤 content）
    "bing_verify": "6C12A294549DB339EBAE21818EC43F95",   # 2026-12-29 Bing 網站管理員工具驗證碼：首頁 meta msvalidate.01＋根目錄 BingSiteAuth.xml（build 產生）
}

# 表單送到既有的 Google 表單（formResponse，no-cors）→ 後端流程，網站這邊不用管
# 2026-12-29 半填訊號：從 /a/?c=<編號> 進來的客人第一次輸入時，送一次「c」到這份只有一題的表單（不送任何欄位內容）
GFORM_START = {"action": "https://docs.google.com/forms/d/e/1FAIpQLSc6UNZNkcblXp5XxapS9Od_KAvMNser95ez3q8CvtJKhPOJ4A/formResponse", "c": "entry.810443520"}
GFORM = {
    "action": "https://docs.google.com/forms/d/e/1FAIpQLScWXZp5qnVWxq0D8J97pDF2JmQGv00IOATHtXW6XEmrkwiyWQ/formResponse",
    "name": "entry.187080875",
    "phone": "entry.1510502253",
    "amount": "entry.722613544",
    "birthday": "entry.184325274",
    "job": "entry.1142763110",
    "county": "entry.347894486",
    "line": "entry.766684984",
    "time": "entry.1608517349",
    "note": "entry.1527552300",   # 補充說明＋來源（管道、utm）一起放這格
}

# 第二層（選填）詳細資料：用同一份 Google 表單再送一次，備註欄開頭是 SUPP_MARK，後端看到就接回同電話的原本那筆（不當新名單）
SUPP_MARK = "【第二層補充】"
