/* 共用：選單、來源記錄、追蹤事件（GA4／Meta Pixel／Clarity 有設才送） */
(function () {
  var C = window.SITE_CFG || {};
  // ---- 來源（utm／fbclid／gclid）：第一次進站記在 localStorage，最近一次記在 sessionStorage ----
  function safe(fn, d) { try { return fn(); } catch (e) { return d; } }
  var qs = new URLSearchParams(location.search), src = {};
  ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'fbclid', 'gclid'].forEach(function (k) { if (qs.get(k)) src[k] = qs.get(k).slice(0, 120); });
  if (Object.keys(src).length) {
    src.landing = location.pathname; src.at = new Date().toISOString();
    // 2026-12-23：網址只有 fbclid／gclid、沒有 utm（App 內建瀏覽器自己加的、或之後點到沒帶 utm 的連結）→ 保留同一工作階段先前的 utm，不蓋掉
    if (!src.utm_source) {
      var prev = safe(function () { return JSON.parse(sessionStorage.getItem('src_last') || 'null'); }, null);
      if (prev && prev.utm_source) { Object.keys(prev).forEach(function (k) { if (/^utm_/.test(k) || k === 'landing') src[k] = prev[k]; }); }
    }
    safe(function () { sessionStorage.setItem('src_last', JSON.stringify(src)); });
    safe(function () { if (!localStorage.getItem('src_first')) localStorage.setItem('src_first', JSON.stringify(src)); });
  } else if (document.referrer && document.referrer.indexOf(location.host) < 0) {
    var r = { ref: document.referrer.slice(0, 120), landing: location.pathname, at: new Date().toISOString() };
    safe(function () { if (!sessionStorage.getItem('src_last')) sessionStorage.setItem('src_last', JSON.stringify(r)); });
    safe(function () { if (!localStorage.getItem('src_first')) localStorage.setItem('src_first', JSON.stringify(r)); });
  }
  window.siteSource = function () {
    var last = safe(function () { return JSON.parse(sessionStorage.getItem('src_last') || 'null'); }, null);
    var first = safe(function () { return JSON.parse(localStorage.getItem('src_first') || 'null'); }, null);
    return { last: last, first: first };
  };

  // ---- 追蹤事件：一個 track() 同時送 GA4、Meta、Clarity ----
  window.track = function (name, params) {
    params = params || {};
    try { if (window.gtag) gtag('event', name, params); } catch (e) {}
    try { if (window.clarity) clarity('event', name); } catch (e) {}
    try {
      if (window.fbq) {
        var std = { generate_lead: 'Lead', form_start: 'InitiateCheckout', cta_click: null };
        if (std[name]) fbq('track', std[name]); else fbq('trackCustom', name);   // 金融類：不把表單內容（縣市…）傳給 Meta
      }
    } catch (e) {}
  };

  // ---- 選單 ----
  var btn = document.querySelector('.menu-btn'), nav = document.querySelector('.nav');
  if (btn && nav) btn.addEventListener('click', function () { var o = nav.classList.toggle('open'); btn.setAttribute('aria-expanded', o); });

  // ---- CTA 點擊（哪個頁面、哪顆按鈕帶去預約） ----
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-cta]');
    if (a) track('cta_click', { cta: a.getAttribute('data-cta'), page: location.pathname });
    var l = e.target.closest && e.target.closest('a[href^="tel:"],a[href*="line.me"],a[href*="lin.ee"]');
    if (l) track(l.href.indexOf('tel:') === 0 ? 'click_phone' : 'click_line', { page: location.pathname });
  });

  // ---- 捲動深度（看客人讀到哪裡離開） ----
  var marks = [25, 50, 75, 100], sent = {};
  window.addEventListener('scroll', function () {
    var h = document.documentElement, p = (h.scrollTop + innerHeight) / h.scrollHeight * 100;
    marks.forEach(function (m) { if (p >= m - 1 && !sent[m]) { sent[m] = 1; track('scroll_depth', { percent: m, page: location.pathname }); } });
  }, { passive: true });

  // ---- 手機底部按鈕：表單在畫面上時藏起來（不要擋住送出鈕） ----
  var bar = document.querySelector('.m-cta'), fm = document.getElementById('lead-form');
  if (bar && fm && 'IntersectionObserver' in window) new IntersectionObserver(function (es) { bar.classList.toggle('hide', es[0].isIntersecting); }).observe(fm);

  // ---- FAQ 展開 ----
  document.querySelectorAll('.faq details').forEach(function (d) {
    d.addEventListener('toggle', function () { if (d.open) track('faq_open', { q: (d.querySelector('summary') || {}).textContent }); });
  });

  // ---- 貸款知識：分類＋搜尋（純前端） ----
  var list = document.querySelector('[data-articles]');
  if (list) {
    var items = list.querySelectorAll('.art'), chips = document.querySelectorAll('.chip'), q = document.querySelector('#q'), cat = '全部';
    var apply = function () {
      var t = (q && q.value || '').trim();
      var n = 0;
      items.forEach(function (it) {
        var ok = (cat === '全部' || it.dataset.cat === cat) && (!t || it.textContent.indexOf(t) >= 0);
        it.style.display = ok ? '' : 'none'; if (ok) n++;
      });
      var empty = document.querySelector('#no-result'); if (empty) empty.style.display = n ? 'none' : '';
    };
    chips.forEach(function (c) { c.addEventListener('click', function () { chips.forEach(function (x) { x.classList.remove('on'); }); c.classList.add('on'); cat = c.dataset.cat; apply(); track('article_filter', { cat: cat }); }); });
    var f = document.querySelector('#search-form');
    if (f) f.addEventListener('submit', function (e) { e.preventDefault(); apply(); track('search', { search_term: q.value }); });
  }
})();
