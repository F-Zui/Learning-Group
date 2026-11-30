/* 深入学习 · 小修：本课程没有「挑战 2」，把进度里的 0/0 收起来。
   只做显示层清理，不改 assets/app.js。 */
(function () {
  function cleanEl(el, needle) {
    if (!el) return;
    if (el.innerHTML.indexOf(needle) >= 0) {
      el.innerHTML = el.innerHTML.replace(needle, '');
    }
  }
  function clean() {
    cleanEl(document.getElementById('sbLearn'), '　·　挑战2 <b>0</b> / 0');
    cleanEl(document.getElementById('idxProg'), '　·　完成挑战2 <b>0</b> / 0');
  }
  function schedule() { setTimeout(clean, 0); }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', schedule);
  } else {
    schedule();
  }
  window.addEventListener('load', function () {
    clean();
    var targets = [document.getElementById('sbLearn'), document.getElementById('idxProg')];
    if (window.MutationObserver) {
      var mo = new MutationObserver(clean);
      for (var i = 0; i < targets.length; i++) {
        if (targets[i]) mo.observe(targets[i], { childList: true, subtree: true });
      }
    }
  });
})();
