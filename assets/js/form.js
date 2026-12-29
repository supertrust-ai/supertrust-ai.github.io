/* 預約表單：驗證 → 送到 Google 表單（formResponse，no-cors）→ 跳 thanks.html
   追蹤：form_start（第一次填）、form_field_done（每個欄位填完，看卡在哪一格）、form_error、form_submit
   2026-12-23：金額／時段改大按鈕（radio，value 與 Google 表單選項完全相同）、手機底部「送出」浮動鈕、來源段加來源代碼 ch=B／A／W */
(function () {
  var f = document.getElementById('lead-form'); if (!f) return;
  var G = window.GFORM, started = false, t0 = Date.now(), done = {}, sending = false, blocked = 0;
  // 2026-12-29：Clarity 自訂標籤（篩錄影用：被擋第幾次、哪幾格錯、有沒有送出）；只放欄位代號，不放客人填的內容
  var ctag = function (tags, ev) { try { if (window.clarity) { Object.keys(tags).forEach(function (k) { clarity('set', k, tags[k]); }); if (ev) clarity('event', ev); } } catch (e) {} };
  var $ = function (n) { return f.elements[n]; };
  var isGroup = function (el) { return el && el.length !== undefined && !el.tagName; };   // RadioNodeList（大按鈕單選）
  var val = function (n) { var el = $(n); if (!el) return ''; if (isGroup(el)) { for (var i = 0; i < el.length; i++) if (el[i].checked) return el[i].value; return ''; } return el.type === 'checkbox' ? el.checked : el.value; };

  // 生日下拉：西元年（附民國）、月、日
  var y = $('by'), m = $('bm'), d = $('bd'), now = new Date().getFullYear();
  for (var i = now - 20; i >= now - 80; i--) y.add(new Option('西元' + i + '年 / 民國' + (i - 1911) + '年', i));   // 值仍是西元年
  for (i = 1; i <= 12; i++) m.add(new Option(i + '月', i));
  for (i = 1; i <= 31; i++) d.add(new Option(i + '日', i));

  var rules = {
    name: function (v) { return v.trim().length >= 2 || '請輸入姓名'; },
    phone: function (v) { return /^09\d{8}$/.test(v.replace(/[\s-]/g, '')) || '請輸入 09 開頭的 10 碼手機號碼'; },
    amount: function (v) { return !!v || '請選擇需求金額'; },
    county: function (v) { return !!v || (cIn && cIn.value.trim() ? '請從清單選擇縣市' : '請選擇現居縣市'); },
    time: function (v) { return !!v || '請選擇方便聯絡的時段'; },
    job: function (v) { return v.trim().length >= 2 || '請填寫目前工作（例：上班族、自營）'; },
    by: function () { return (y.value && m.value && d.value) ? true : '請選擇出生年月日'; },
    agree: function () { return $('agree').checked || '請勾選同意個資告知事項'; }
  };
  var cIn = document.getElementById('county-input'), cHid = $('county'), cList = document.getElementById('county-list');
  var boxOf = function (n) { var el = $(n); return (isGroup(el) ? el[0] : el).closest('[data-f]'); };
  function check(n, show) {
    var el = $(n), ok = rules[n](val(n)), box = boxOf(n), msg = box && box.querySelector('.err');
    if (show !== false) {
      var targets = n === 'by' ? [y, m, d] : n === 'county' ? [cIn] : isGroup(el) ? [box.querySelector('.opts')] : [el];
      targets.forEach(function (x) { if (x) x.classList.toggle('bad', ok !== true); });
      if (msg) { msg.textContent = ok === true ? '' : ok; msg.classList.toggle('show', ok !== true); }
    }
    return ok === true;
  }
  // 2026-12-29：送出按鈕上方的錯誤摘要（「還有 N 格要修正：姓名、手機號碼…」），點欄位名直接跳過去；改對了自動更新／消失
  var sum = null, sumOn = false;
  var labelOf = function (n) { if (n === 'agree') return '勾選同意個資告知'; var bx = boxOf(n), l = bx && bx.querySelector('label.f, .f'); return l ? l.textContent.replace(/[＊*]|（.*?）|\(.*?\)/g, '').trim() : n; };
  function showSum(bad) {
    if (!sum) { sum = document.createElement('div'); sum.className = 'err-sum'; sum.setAttribute('role', 'alert'); var sb = f.querySelector('.submit'); sb.parentNode.insertBefore(sum, sb); }
    sumOn = bad.length > 0; sum.hidden = !sumOn; if (!sumOn) { sum.innerHTML = ''; return; }
    sum.innerHTML = '還有 <b>' + bad.length + '</b> 格要修正：' + bad.map(function (n) { return '<a href="#" data-go="' + n + '">' + labelOf(n) + '</a>'; }).join('、');
  }
  // 捲到某一格並聚焦：先讓目前欄位失焦、等工作建議／縣市清單收起來（版面會縮）再算位置，不然會捲過頭
  function goField(n) {
    var bx = boxOf(n); if (!bx) return;
    var go = function () {
      var fc = n === 'county' ? cIn : bx.querySelector('input:not([type=radio]):not([type=hidden]),select,textarea') || bx.querySelector('input[type=radio]');
      try { window.scrollTo({ top: scrollY + bx.getBoundingClientRect().top - Math.round(innerHeight * 0.22), behavior: 'smooth' }); } catch (x) { bx.scrollIntoView(); }
      if (fc) try { fc.focus({ preventScroll: true }); } catch (x) {}
    };
    var a = document.activeElement; if (a && a !== document.body && f.contains(a)) { try { a.blur(); } catch (x) {} setTimeout(go, 230); } else go();
  }
  f.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-go]'); if (!a) return; e.preventDefault(); goField(a.getAttribute('data-go'));
  });
  var reSum = function () { if (sumOn) setTimeout(function () { showSum(Object.keys(rules).filter(function (n) { return rules[n](val(n)) !== true; })); }, 0); };
  f.addEventListener('change', reSum); f.addEventListener('input', reSum);
  f.addEventListener('focusin', function () { if (!started) { started = true; track('form_start', { page: location.pathname }); } });
  f.addEventListener('change', function (e) {
    var n = e.target.name; if (n === 'bm' || n === 'bd') n = 'by';
    if (rules[n] && check(n) && !done[n]) { done[n] = 1; track('form_field_done', { field: n, step: Object.keys(done).length }); }
  });
  // 打字中改對了就馬上清掉錯誤（不要等離開欄位才清：離開時版面往上縮，手指會點偏到別格）；離開欄位時只「顯示」錯誤
  f.addEventListener('input', function (e) { var n = e.target.name; if (rules[n] && e.target.type !== 'radio' && rules[n](val(n)) === true) check(n); });
  f.addEventListener('blur', function (e) { var n = e.target.name; if (rules[n] && e.target.type !== 'radio' && e.target.value && rules[n](val(n)) !== true) check(n); }, true);

  // ---- 現居縣市：可打可選（自製清單，不用原生 datalist）。送出值一定是 22 縣市全名之一（存在隱藏欄位 name=county） ----
  var fire = function (el, type) { var ev; try { ev = new Event(type, { bubbles: true }); } catch (x) { ev = document.createEvent('Event'); ev.initEvent(type, true, true); } el.dispatchEvent(ev); };
  var combo = null;
  var lift = function (el) { if (innerWidth > 620) return; setTimeout(function () { try { window.scrollTo({ top: scrollY + el.getBoundingClientRect().top - 110, behavior: 'smooth' }); } catch (x) {} }, 250); };   // 手機：欄位捲到上方，清單／建議才不會被鍵盤蓋住
  if (cIn && cHid && cList) {
    var items = [].slice.call(cList.querySelectorAll('li')), active = -1;
    var norm = function (s) { return String(s || '').replace(/臺/g, '台').replace(/\s/g, ''); };
    var matches = function (q) { q = norm(q); return items.filter(function (li) { return !q || norm(li.getAttribute('data-v')).indexOf(q) >= 0; }); };
    var shown = function () { return items.filter(function (li) { return !li.hidden; }); };
    var setActive = function (i) {
      var s = shown(); active = Math.max(-1, Math.min(i, s.length - 1));
      items.forEach(function (li) { li.classList.remove('active'); li.setAttribute('aria-selected', 'false'); });
      if (active >= 0) { s[active].classList.add('active'); s[active].setAttribute('aria-selected', 'true'); cIn.setAttribute('aria-activedescendant', s[active].id); try { s[active].scrollIntoView({ block: 'nearest' }); } catch (x) {} }
      else cIn.removeAttribute('aria-activedescendant');
    };
    var open = function () { var ms = matches(cHid.value && norm(cIn.value) === norm(cHid.value) ? '' : cIn.value);   // 已選定的縣市再點一次：顯示全部 22 個，方便改選
      items.forEach(function (li) { li.hidden = ms.indexOf(li) < 0; }); cList.hidden = !ms.length; cIn.setAttribute('aria-expanded', String(!cList.hidden)); setActive(ms.length === 1 ? 0 : -1); };
    var close = function () { cList.hidden = true; cIn.setAttribute('aria-expanded', 'false'); setActive(-1); };
    var choose = function (v) { cIn.value = v; if (cHid.value !== v) { cHid.value = v; fire(cHid, 'change'); } else check('county'); close(); };
    var resolve = function () {   // 離開欄位或送出前：剛好對到一個就補全；對不到就留空（顯示「請從清單選擇縣市」）
      if (cHid.value && norm(cIn.value) === norm(cHid.value)) return;
      var q = cIn.value.trim(); if (!q) { cHid.value = ''; return; }
      var ms = matches(q), exact = ms.filter(function (li) { return norm(li.getAttribute('data-v')) === norm(q); });
      if (exact.length === 1 || ms.length === 1) choose((exact[0] || ms[0]).getAttribute('data-v')); else { cHid.value = ''; check('county'); }
    };
    cIn.addEventListener('focus', function () { open(); lift(cIn); });
    cIn.addEventListener('click', open);
    cIn.addEventListener('input', function (e) {
      if (e.isComposing) return;   // 中文輸入法選字中先不處理，選完字（compositionend 後的 input）再篩
      var ex = items.filter(function (li) { return norm(li.getAttribute('data-v')) === norm(cIn.value); })[0], nv = ex ? ex.getAttribute('data-v') : '';
      var changed = cHid.value !== nv; cHid.value = nv; open();
      if (changed && nv) fire(cHid, 'change'); else if (nv) check('county');   // 直接打出全名也算填好（form_field_done）
    });
    cIn.addEventListener('compositionend', function () { setTimeout(function () { fire(cIn, 'input'); }, 0); });
    cIn.addEventListener('keydown', function (e) {
      if (e.isComposing || e.keyCode === 229) return;   // 輸入法選字的 Enter 不算
      if (e.key === 'ArrowDown') { e.preventDefault(); if (cList.hidden) open(); setActive(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); setActive(active - 1); }
      else if (e.key === 'Enter') { e.preventDefault(); var s = shown(); if (!cList.hidden && active >= 0 && s[active]) choose(s[active].getAttribute('data-v')); else resolve(); }
      else if (e.key === 'Escape') close();
    });
    cIn.addEventListener('blur', function () { setTimeout(function () { if (document.activeElement !== cIn) { resolve(); close(); } }, 180); });   // 延遲：讓清單上的點擊先完成
    cList.addEventListener('mousedown', function (e) { e.preventDefault(); });   // 點清單時不讓輸入框先失焦
    cList.addEventListener('click', function (e) { var li = e.target.closest && e.target.closest('li'); if (li) { choose(li.getAttribute('data-v')); cIn.blur(); } });   // 點選後收鍵盤
    combo = { resolve: resolve };
  }

  // ---- 目前工作：可打字，點欄位出現常見工作按鈕，點一下填入 ----
  var jIn = $('job'), jSug = document.getElementById('job-sug');
  if (jIn && jSug) {
    jIn.addEventListener('focus', function () { jSug.hidden = false; lift(jIn); });
    jIn.addEventListener('blur', function () { setTimeout(function () { var a = document.activeElement; if (a !== jIn && !jSug.contains(a)) jSug.hidden = true; }, 180); });
    jSug.addEventListener('mousedown', function (e) { e.preventDefault(); });
    jSug.addEventListener('click', function (e) {
      var b = e.target.closest && e.target.closest('.sug-btn'); if (!b) return;
      jIn.value = b.getAttribute('data-v'); fire(jIn, 'input'); fire(jIn, 'change'); jSug.hidden = true; jIn.blur();
    });
  }

  // ---- 來源段：「來源：網站<頁面>｜ch=B／A／W｜utm_source=…｜utm_medium=…｜utm_campaign=…｜utm_content=…｜…｜landing=…」 ----
  // 「來源：網站」開頭不可改（後端靠它認網站單）；utm 有值才寫（沒值不寫，後端才會往 fbclid／ref／直接進站判斷）
  var CH = { fb_b: 'B', fb_a: 'A' };   // utm_source → 來源代碼；其他或沒有 → W
  var ORDER = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'fbclid', 'ref', 'landing'];
  function sourceText() {
    var s = window.siteSource ? siteSource() : {}, src = s.last || s.first || {};
    // 保險：sessionStorage 被擋（部分內建瀏覽器）時，直接看目前網址
    if (!src.utm_source) {
      var q = new URLSearchParams(location.search), cur = {};
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) { if (q.get(k)) cur[k] = q.get(k).slice(0, 120); });
      if (cur.utm_source) { cur.landing = location.pathname; src = cur; }
    }
    var parts = ['來源：網站' + location.pathname, 'ch=' + (CH[src.utm_source] || 'W')];
    ORDER.forEach(function (k) { if (src[k]) parts.push(k + '=' + String(src[k]).replace(/[｜\n\r]/g, ' ')); });
    return parts.join('｜');
  }
  window.leadSourceText = sourceText;   // 給測試／除錯看

  // ---- 2026-12-29 半填訊號：從 /a/?c=<編號>（utm_source=fb_a、utm_campaign=zq_site、utm_content=zq<數字>）進來，第一次在任何欄位輸入時送一次 c；不送任何欄位內容，失敗不影響填表 ----
  var FS = window.GFORM_START, fsDone = false;
  function startC() {
    var s = window.siteSource ? siteSource() : {}, src = s.last || s.first || {};
    if (!src.utm_source) { var q = new URLSearchParams(location.search); src = { utm_source: q.get('utm_source'), utm_campaign: q.get('utm_campaign'), utm_content: q.get('utm_content') }; }
    var m = src.utm_source === 'fb_a' && src.utm_campaign === 'zq_site' && /^zq(\d{1,12})$/.exec(String(src.utm_content || ''));
    return m ? m[1] : '';
  }
  function sendStart() {
    if (fsDone) return; fsDone = true;
    try {
      var c = startC(); if (!c || !FS || !FS.action) return;
      var k = 'fs_sent_' + c; try { if (sessionStorage.getItem(k)) return; sessionStorage.setItem(k, '1'); } catch (x) {}
      var p = new URLSearchParams(); p.append(FS.c, c);
      fetch(FS.action, { method: 'POST', mode: 'no-cors', body: p, keepalive: true }).catch(function () {});
    } catch (x) {}
  }
  f.addEventListener('input', sendStart); f.addEventListener('change', sendStart);

  // ---- 手機底部浮動「送出」：表單在畫面上、但真正的送出鈕還沒出現時顯示；輸入文字（鍵盤開著）時藏起來 ----
  var btn = f.querySelector('.submit'), bar = null, upd = null;
  if ('IntersectionObserver' in window) {
    bar = document.createElement('div'); bar.className = 'f-sticky hide';
    bar.innerHTML = '<button type="button" class="btn">送出預約申請 →</button>';
    document.body.appendChild(bar);
    var vis = { form: false, btn: false }, typing = false;
    upd = function () { bar.classList.toggle('hide', !vis.form || vis.btn || typing || sending); };
    new IntersectionObserver(function (es) { es.forEach(function (e) { vis[e.target === f ? 'form' : 'btn'] = e.isIntersecting; }); upd(); }).observe(f);
    new IntersectionObserver(function (es) { vis.btn = es[0].isIntersecting; upd(); }).observe(btn);
    f.addEventListener('focusin', function (e) { if (/^(text|tel|search)$/.test(e.target.type) || e.target.tagName === 'TEXTAREA') { typing = true; upd(); } });
    f.addEventListener('focusout', function () { typing = false; setTimeout(upd, 150); });
    bar.querySelector('button').addEventListener('click', function () { track('cta_click', { cta: 'sticky-submit', page: location.pathname }); if (f.requestSubmit) f.requestSubmit(); else btn.click(); });
  }
  function setSending(on) {
    sending = on; btn.disabled = on; btn.classList.toggle('sending', on); btn.textContent = on ? '送出中，請稍候…' : '送出預約申請 →';
    if (bar) { bar.querySelector('button').disabled = on; if (on) bar.classList.add('hide'); else if (upd) upd(); }
  }
  // iOS Safari「上一頁」從快取還原時，按鈕不要卡在「送出中」
  addEventListener('pageshow', function (e) { if (e.persisted && sending) setSending(false); });

  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (sending) return;   // 防連點
    if (combo) combo.resolve();
    var bad = Object.keys(rules).filter(function (n) { return !check(n); });
    showSum(bad);
    if (bad.length) {
      blocked++;
      track('form_error', { fields: bad.join(','), attempt: blocked, n_bad: bad.length });   // 2026-12-29：只送欄位代號與次數，不送客人填的內容
      ctag({ form_result: 'blocked', form_blocked: String(blocked), form_error_fields: bad.join(','), form_first_error: bad[0] }, 'form_blocked_' + Math.min(blocked, 3));
      // 2026-12-29：捲到第一個有問題的欄位並聚焦（單選大按鈕也聚焦到第一個選項；手機扣掉頂部固定頁首）
      goField(bad[0]);
      return;
    }
    if ($('website').value || Date.now() - t0 < 4000) { location.href = 'thanks.html'; return; }   // 自動灌單：蜜罐有填或 4 秒內送出 → 假裝成功、不送
    setSending(true);
    var note = [$('memo').value.trim() ? '補充：' + $('memo').value.trim() : '', sourceText()].filter(Boolean).join('\n');   // 2026-12-23 拿掉諮詢主題（Google 表單原本就沒有這題）
    var p = new URLSearchParams();
    p.append(G.name, $('name').value.trim());
    p.append(G.phone, $('phone').value.replace(/[\s-]/g, ''));
    p.append(G.amount, val('amount'));
    p.append(G.birthday, y.value + '/' + ('0' + m.value).slice(-2) + '/' + ('0' + d.value).slice(-2));
    p.append(G.job, $('job').value.trim());
    p.append(G.county, $('county').value);
    p.append(G.line, $('line').value.trim() || '未提供');
    p.append(G.time, val('time'));
    p.append(G.note, note);
    var go = function () {
      try { sessionStorage.setItem('lead_ok', JSON.stringify({ amount: val('amount'), county: $('county').value })); } catch (e) {}
      try { var kv = {}; p.forEach(function (v, k) { kv[k] = v; }); sessionStorage.setItem('lead_ctx', JSON.stringify({ name: $('name').value.trim(), phone: $('phone').value.replace(/[\s-]/g, ''), fields: kv })); } catch (e) {}   // 第二層：同一份表單再送一次（必填題沿用第一層），備註欄放補充資料，後端接回原本那筆
      location.href = 'thanks.html';
    };
    track('form_submit', { county: $('county').value, attempt: blocked + 1 });
    ctag({ form_result: 'submitted', form_blocked: String(blocked) }, 'form_submit_ok');
    fetch(G.action, { method: 'POST', mode: 'no-cors', body: p }).then(go, function () {
      setSending(false);
      var m2 = document.getElementById('send-err'); m2.classList.add('show');
      track('form_send_fail', {});
    });
  });
})();
