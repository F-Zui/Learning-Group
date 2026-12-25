/* 补题清单只按“章”记进度，不显示模板的「挑战 2」计数。
   不改模板 app.js：等它写入进度后，把同一份进度改写成单一口径。 */
(function () {
  'use strict';
  function tidy(id, label) {
    var el = document.getElementById(id);
    if (!el) return;
    var m = /已学\s*<b>(\d+)<\/b>\s*\/\s*(\d+)/.exec(el.innerHTML);
    if (!m) return;
    var next = label + ' <b>' + m[1] + '</b> / ' + m[2];
    if (el.innerHTML !== next) el.innerHTML = next;
  }
  function fix() {
    tidy('sbLearn', '已补完');
    tidy('idxProg', '已补完');
  }
  var mo = new MutationObserver(fix);
  mo.observe(document.documentElement, { childList: true, subtree: true, characterData: true });
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', fix);
  else fix();
  setTimeout(fix, 50);
})();
