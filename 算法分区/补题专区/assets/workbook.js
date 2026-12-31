/* 补题清单专用交互脚本：
   1. 同步改写模板 app.js 的章节进度文案（不改动模板引擎 app.js）。
   2. 每道题独立的「是否完成」勾选状态（localStorage 持久化，跨页面与跨标签页同步）。
   3. 目录页与章节页均支持按 CF 难度分（预设分段 + 自定义区间）和完成状态组合筛选，
      目录页同时支持按章节 / 按难度升序 / 按难度降序切换视图。 */
(function () {
  'use strict';

  var MOD = window.MODULE || {};
  var PREFIX = MOD.storePrefix || 'lg-cf-bands-revision-2026winter';
  var PROB_PREFIX = PREFIX + '.prob.';
  var MEM = {};

  function probKey(key) { return PROB_PREFIX + key; }

  function isProbDone(key) {
    try {
      var v = localStorage.getItem(probKey(key));
      if (v !== null) return v === '1';
    } catch (e) { /* file:// fallback */ }
    return MEM[probKey(key)] === '1';
  }

  function setProbDone(key, done) {
    var val = done ? '1' : '0';
    MEM[probKey(key)] = val;
    try { localStorage.setItem(probKey(key), val); } catch (e) { /* ignore */ }
  }

  // ---------------------------------------------------------------- 改写模板章节进度文案
  function tidy(id, label) {
    var el = document.getElementById(id);
    if (!el) return;
    var m = /已学\s*<b>(\d+)<\/b>\s*\/\s*(\d+)/.exec(el.innerHTML);
    if (!m) return;
    var next = label + ' <b>' + m[1] + '</b> / ' + m[2] + ' 章';
    if (el.innerHTML !== next) el.innerHTML = next;
  }
  function fixTemplateProgress() {
    tidy('sbLearn', '已补完');
    tidy('idxProg', '已补完');
  }

  // ---------------------------------------------------------------- 状态同步与进度计算
  var state = {
    status: 'all',      // 'all' | 'todo' | 'done'
    band: 'all',        // 'all' | 'min-max'
    minCf: null,
    maxCf: null,
    sort: 'chapter'     // 'chapter' | 'cf-asc' | 'cf-desc' (index only)
  };

  function syncProblemUI(key) {
    var done = isProbDone(key);
    var cbs = document.querySelectorAll('input.prob-done[data-key="' + key + '"]');
    Array.prototype.forEach.call(cbs, function (cb) {
      cb.checked = done;
      var label = cb.closest ? cb.closest('.done-toggle') : null;
      if (label) {
        var txt = label.querySelector('.done-txt');
        if (txt) txt.textContent = done ? '已完成' : '未完成';
      }
    });
    var cards = document.querySelectorAll('.problem-card[data-key="' + key + '"]');
    Array.prototype.forEach.call(cards, function (c) { c.classList.toggle('is-done', done); });
    var rows = document.querySelectorAll('.idx-row[data-key="' + key + '"]');
    Array.prototype.forEach.call(rows, function (r) { r.classList.toggle('is-done', done); });
    var jumps = document.querySelectorAll('.chapter-index a[data-key="' + key + '"]');
    Array.prototype.forEach.call(jumps, function (a) { a.classList.toggle('is-done', done); });
  }

  function syncAllProblemsUI() {
    var seen = {};
    var els = document.querySelectorAll('[data-key]');
    Array.prototype.forEach.call(els, function (el) {
      var k = el.getAttribute('data-key');
      if (k && !seen[k]) {
        seen[k] = true;
        syncProblemUI(k);
      }
    });
    updateProgress();
  }

  function updateProgress() {
    // 1. 章节页统计
    var cards = document.querySelectorAll('.problem-card[data-key]');
    if (cards.length) {
      var chDone = 0;
      Array.prototype.forEach.call(cards, function (c) {
        if (isProbDone(c.getAttribute('data-key'))) chDone++;
      });
      var chDoneEl = document.getElementById('chDone');
      if (chDoneEl) chDoneEl.textContent = String(chDone);
    }

    // 2. 目录页总进度与每章完成数
    var rows = document.querySelectorAll('#allProblemsWrap .idx-row[data-key]');
    if (rows.length) {
      var total = rows.length;
      var doneCount = 0;
      var byCh = {};
      Array.prototype.forEach.call(rows, function (r) {
        var k = r.getAttribute('data-key');
        var ch = r.getAttribute('data-ch');
        if (!byCh[ch]) byCh[ch] = { done: 0, total: 0 };
        byCh[ch].total++;
        if (isProbDone(k)) {
          doneCount++;
          byCh[ch].done++;
        }
      });
      var probProg = document.getElementById('probProg');
      if (probProg) {
        var pct = total ? (100 * doneCount / total).toFixed(1) : '0.0';
        probProg.innerHTML = '已完成 <b>' + doneCount + '</b> / ' + total + ' 题（' + pct + '%）';
      }
      var probBar = document.getElementById('probBar');
      if (probBar) {
        probBar.style.width = (total ? (100 * doneCount / total).toFixed(1) : '0') + '%';
      }
      Object.keys(byCh).forEach(function (ch) {
        var el = document.querySelector('.idx-ch-done[data-ch="' + ch + '"]');
        if (el) el.textContent = '已完成 ' + byCh[ch].done + ' / ' + byCh[ch].total;
      });
    }
  }

  // ---------------------------------------------------------------- 筛选与排序
  function getRange() {
    if (state.minCf !== null || state.maxCf !== null) {
      return [
        state.minCf !== null ? state.minCf : 0,
        state.maxCf !== null ? state.maxCf : 99999
      ];
    }
    if (state.band && state.band !== 'all') {
      var parts = state.band.split('-');
      return [parseInt(parts[0], 10) || 0, parseInt(parts[1], 10) || 99999];
    }
    return [0, 99999];
  }

  function matches(key, cf) {
    var done = isProbDone(key);
    if (state.status === 'done' && !done) return false;
    if (state.status === 'todo' && done) return false;
    var range = getRange();
    if (cf < range[0] || cf > range[1]) return false;
    return true;
  }

  function applyFilter() {
    var countEl = document.getElementById('filterCount');
    var emptyEl = document.getElementById('filterEmpty');

    // A. 章节页筛选
    var cards = document.querySelectorAll('.problem-card[data-key]');
    if (cards.length) {
      var shown = 0;
      Array.prototype.forEach.call(cards, function (card) {
        var k = card.getAttribute('data-key');
        var cf = parseInt(card.getAttribute('data-cf'), 10) || 0;
        var ok = matches(k, cf);
        card.hidden = !ok;
        if (ok) shown++;
        var jump = document.querySelector('.chapter-index a[data-key="' + k + '"]');
        if (jump) jump.classList.toggle('is-filtered-out', !ok);
      });
      if (countEl) countEl.innerHTML = '当前显示 <b>' + shown + '</b> / ' + cards.length + ' 题';
      if (emptyEl) emptyEl.hidden = shown > 0;
      return;
    }

    // B. 目录页筛选 + 排序视图
    var wrap = document.getElementById('allProblemsWrap');
    if (!wrap) return;
    var flatWrap = document.getElementById('flatProblemsWrap');
    var allRows = Array.prototype.slice.call(wrap.querySelectorAll('.idx-row[data-key]'));
    var shownRows = [];
    var chShown = {};

    allRows.forEach(function (row) {
      var k = row.getAttribute('data-key');
      var cf = parseInt(row.getAttribute('data-cf'), 10) || 0;
      var ch = row.getAttribute('data-ch');
      var ok = matches(k, cf);
      row.hidden = !ok;
      if (ok) {
        shownRows.push(row);
        chShown[ch] = (chShown[ch] || 0) + 1;
      }
    });

    var chapters = wrap.querySelectorAll('.idx-chapter');
    if (state.sort === 'chapter') {
      wrap.hidden = false;
      if (flatWrap) { flatWrap.hidden = true; flatWrap.innerHTML = ''; }
      Array.prototype.forEach.call(chapters, function (blk) {
        var ch = blk.getAttribute('data-ch');
        blk.hidden = !(chShown[ch] > 0);
      });
    } else {
      wrap.hidden = true;
      if (flatWrap) {
        flatWrap.hidden = shownRows.length === 0;
        var sorted = shownRows.slice().sort(function (a, b) {
          var ca = parseInt(a.getAttribute('data-cf'), 10) || 0;
          var cb = parseInt(b.getAttribute('data-cf'), 10) || 0;
          if (ca !== cb) return state.sort === 'cf-asc' ? (ca - cb) : (cb - ca);
          var oa = parseInt(a.getAttribute('data-order'), 10) || 0;
          var ob = parseInt(b.getAttribute('data-order'), 10) || 0;
          return oa - ob;
        });
        var frag = document.createDocumentFragment();
        sorted.forEach(function (row) {
          var clone = row.cloneNode(true);
          clone.hidden = false;
          var cb = clone.querySelector('input.prob-done');
          if (cb) cb.checked = isProbDone(row.getAttribute('data-key'));
          frag.appendChild(clone);
        });
        flatWrap.innerHTML = '';
        flatWrap.appendChild(frag);
      }
    }

    if (countEl) countEl.innerHTML = '当前显示 <b>' + shownRows.length + '</b> / ' + allRows.length + ' 题';
    if (emptyEl) emptyEl.hidden = shownRows.length > 0;
  }

  function initFilterBar() {
    var bar = document.getElementById('filterBar');
    if (!bar) return;

    var minInput = document.getElementById('cfMin');
    var maxInput = document.getElementById('cfMax');

    function syncActiveButtons() {
      var sBtns = bar.querySelectorAll('.fbtn[data-status]');
      Array.prototype.forEach.call(sBtns, function (b) {
        b.classList.toggle('active', b.getAttribute('data-status') === state.status);
      });
      var bBtns = bar.querySelectorAll('.fbtn[data-band]');
      var hasCustom = state.minCf !== null || state.maxCf !== null;
      Array.prototype.forEach.call(bBtns, function (b) {
        b.classList.toggle('active', !hasCustom && b.getAttribute('data-band') === state.band);
      });
      var oBtns = bar.querySelectorAll('.fbtn[data-sort]');
      Array.prototype.forEach.call(oBtns, function (b) {
        b.classList.toggle('active', b.getAttribute('data-sort') === state.sort);
      });
    }

    bar.addEventListener('click', function (ev) {
      var btn = ev.target.closest ? ev.target.closest('button') : null;
      if (!btn) return;
      if (btn.hasAttribute('data-status')) {
        state.status = btn.getAttribute('data-status');
        syncActiveButtons();
        applyFilter();
      } else if (btn.hasAttribute('data-band')) {
        state.band = btn.getAttribute('data-band');
        state.minCf = null;
        state.maxCf = null;
        if (minInput) minInput.value = '';
        if (maxInput) maxInput.value = '';
        syncActiveButtons();
        applyFilter();
      } else if (btn.hasAttribute('data-sort')) {
        state.sort = btn.getAttribute('data-sort');
        syncActiveButtons();
        applyFilter();
      } else if (btn.id === 'filterReset') {
        state.status = 'all';
        state.band = 'all';
        state.minCf = null;
        state.maxCf = null;
        state.sort = 'chapter';
        if (minInput) minInput.value = '';
        if (maxInput) maxInput.value = '';
        syncActiveButtons();
        applyFilter();
      }
    });

    function onRangeInput() {
      var mn = minInput && minInput.value.trim() !== '' ? parseInt(minInput.value, 10) : null;
      var mx = maxInput && maxInput.value.trim() !== '' ? parseInt(maxInput.value, 10) : null;
      state.minCf = (mn !== null && !isNaN(mn)) ? mn : null;
      state.maxCf = (mx !== null && !isNaN(mx)) ? mx : null;
      if (state.minCf === null && state.maxCf === null) state.band = 'all';
      syncActiveButtons();
      applyFilter();
    }
    if (minInput) minInput.addEventListener('input', onRangeInput);
    if (maxInput) maxInput.addEventListener('input', onRangeInput);

    syncActiveButtons();
    applyFilter();
  }

  function initDelegatedCheckbox() {
    document.addEventListener('change', function (ev) {
      var t = ev.target;
      if (!t || !t.classList || !t.classList.contains('prob-done')) return;
      var key = t.getAttribute('data-key');
      if (!key) return;
      setProbDone(key, t.checked);
      syncProblemUI(key);
      updateProgress();
      applyFilter();
    });

    window.addEventListener('storage', function (ev) {
      if (!ev.key || ev.key.indexOf(PROB_PREFIX) !== 0) return;
      var key = ev.key.slice(PROB_PREFIX.length);
      syncProblemUI(key);
      updateProgress();
      applyFilter();
    });
  }

  function boot() {
    fixTemplateProgress();
    syncAllProblemsUI();
    initDelegatedCheckbox();
    initFilterBar();
  }

  var mo = new MutationObserver(fixTemplateProgress);
  mo.observe(document.documentElement, { childList: true, subtree: true, characterData: true });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
  setTimeout(fixTemplateProgress, 50);
})();
