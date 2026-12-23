/* 第二層（選填）詳細資料：第一層送出後在 thanks.html 出現，填越多評估越快
   追蹤：detail_view、detail_start、detail_field_done、detail_submit（填了幾格）、detail_skip
   2026-12-23：拿掉資金需求、居住地址、公司名稱／職稱；年資／月薪／名下財產（複選）／薪轉／勞保／其他債務改大按鈕；送出後換成完成畫面 */
(function () {
  var f = document.getElementById('detail-form'); if (!f) return;
  var G = window.GFORM || {}, ctx = null, started = false, done = {};
  var box = document.getElementById('step2'), okBox = document.getElementById('lead-ok'), doneBox = document.getElementById('supp-done');
  function showDone() {   // 完成畫面：表單整塊收起來（避免重送），只留大勾勾＋說明
    if (okBox) okBox.hidden = true; if (doneBox) doneBox.hidden = false;
    try { window.scrollTo(0, 0); var h = doneBox && doneBox.querySelector('h1'); if (h) { h.tabIndex = -1; h.focus({ preventScroll: true }); } } catch (e) {}
  }
  try { ctx = JSON.parse(sessionStorage.getItem('lead_ctx') || 'null'); } catch (e) {}
  if (!ctx || !ctx.phone) {   // 沒有第一層資料：送過第二層（上一頁回來）→ 顯示完成畫面；直接打開這頁 → 不顯示第二層
    var sent = false; try { sent = sessionStorage.getItem('supp_done') === '1'; } catch (e) {}
    if (sent) showDone(); else if (box) box.style.display = 'none';
    return;
  }
  try { sessionStorage.removeItem('supp_done'); } catch (e) {}
  track('detail_view', {});
  var $ = function (n) { return f.elements[n]; };
  var FIELDS = ['idno', 'purpose', 'tenure', 'salary', 'asset', 'payroll', 'labor', 'debt'];
  var isGroup = function (el) { return el && el.length !== undefined && !el.tagName; };
  var val = function (n) {
    var el = $(n); if (!el) return '';
    if (isGroup(el) || (el.type === 'checkbox' || el.type === 'radio')) {
      var list = isGroup(el) ? el : [el], out = [];
      for (var i = 0; i < list.length; i++) if (list[i].checked) out.push(list[i].value);
      return out.join('、');
    }
    return String(el.value || '').trim();
  };

  // 身分證／居留證字號檢查（選填，有填才檢查）
  function idOk(v) {
    v = v.toUpperCase();
    if (!/^[A-Z][1289ABCD]\d{8}$/.test(v)) return false;
    var L = 'ABCDEFGHJKLMNPQRSTUVXYWZIO', n = L.indexOf(v[0]) + 10, s = Math.floor(n / 10) + (n % 10) * 9;
    var c1 = /[A-D]/.test(v[1]) ? (L.indexOf(v[1]) + 10) % 10 : +v[1];
    s += c1 * 8; for (var i = 2; i < 9; i++) s += +v[i] * (9 - i); s += +v[9];
    return s % 10 === 0;
  }
  var idEl = $('idno'), idErr = idEl.closest('[data-f]').querySelector('.err');
  function checkId() {
    var v = idEl.value.trim(), ok = !v || idOk(v);
    idEl.classList.toggle('bad', !ok); idErr.textContent = ok ? '' : '字號格式不對，請再確認（例：A123456789）'; idErr.classList.toggle('show', !ok);
    return ok;
  }
  idEl.addEventListener('input', function () { var p = idEl.selectionStart; idEl.value = idEl.value.toUpperCase().replace(/\s/g, ''); try { idEl.setSelectionRange(p, p); } catch (e) {} if (idOk(idEl.value)) checkId(); });
  idEl.addEventListener('blur', checkId);

  var dd = document.getElementById('debt-detail');
  f.addEventListener('change', function (e) {
    var n = e.target.name;
    if (n === 'debt' && dd) dd.style.display = e.target.value === '有' ? '' : 'none';
    if (n === 'asset') {   // 名下財產複選：「皆無」與其他互斥
      var list = $('asset');
      for (var i = 0; i < list.length; i++) {
        if (e.target.value === '皆無' && e.target.checked && list[i] !== e.target) list[i].checked = false;
        if (e.target.value !== '皆無' && e.target.checked && list[i].value === '皆無') list[i].checked = false;
      }
    }
    if (FIELDS.indexOf(n) >= 0 && val(n) && !done[n]) { done[n] = 1; track('detail_field_done', { field: n, step: Object.keys(done).length }); }
  });
  f.addEventListener('focusin', function () { if (!started) { started = true; track('detail_start', {}); } });

  var skip = document.getElementById('detail-skip');
  if (skip) skip.addEventListener('click', function () { track('detail_skip', { filled: Object.keys(done).length }); });

  var sending = false;
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (sending) return;
    if (!checkId()) { idEl.focus(); return; }
    var filled = FIELDS.filter(function (n) { return val(n); });
    var msg = document.getElementById('detail-msg');
    if (!filled.length) { msg.textContent = '請至少填寫一項，或直接按「先不用」'; msg.classList.add('show'); return; }
    msg.classList.remove('show');
    var btn = f.querySelector('.submit'); sending = true; btn.disabled = true; btn.classList.add('sending'); btn.textContent = '送出中，請稍候…';
    var debt = val('debt') === '有' && val('debt_note') ? '有：' + val('debt_note') : val('debt');
    // 後端依「身分證字號：」這行抓號碼並遮罩，其他行整段存；沒填的題目不出現
    var L = [['身分證字號', val('idno').toUpperCase()], ['資金用途', val('purpose')],
      ['工作年資', val('tenure')], ['月薪', val('salary')], ['名下財產', val('asset')], ['薪轉', val('payroll')], ['勞保', val('labor')], ['其他債務', debt]];
    var note = [window.SUPP_MARK || '【第二層補充】'].concat(L.filter(function (x) { return x[1]; }).map(function (x) { return x[0] + '：' + x[1]; })).join('\n');
    var fin = function () {
      track('detail_submit', { filled: filled.length });
      try { sessionStorage.removeItem('lead_ctx'); sessionStorage.setItem('supp_done', '1'); } catch (e) {}
      showDone();
    };
    if (!G.action || !ctx.fields) { console.log('[第二層] 沒有表單設定或第一層資料，預覽模式不送出'); fin(); return; }
    var p = new URLSearchParams();
    Object.keys(ctx.fields).forEach(function (k) { p.append(k, k === G.note ? note : ctx.fields[k]); });
    fetch(G.action, { method: 'POST', mode: 'no-cors', body: p }).then(fin, function () {
      sending = false; btn.disabled = false; btn.classList.remove('sending'); btn.textContent = '送出補充資料 →';
      msg.textContent = '網路不穩，送出失敗，請再按一次'; msg.classList.add('show');
      track('detail_send_fail', {});
    });
  });
})();
