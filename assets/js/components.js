/* Skills map and hero scene (the story scene is in story.js). Progressive enhancement: without this file all content is visible. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  // Tablist with roving tabindex. `horizontal` picks the arrow keys. Returns select(i, focus).
  function tablist(tabs, onSelect, horizontal) {
    var cur = Math.max(0, tabs.findIndex(function (t) { return t.getAttribute('aria-selected') === 'true'; }));
    function select(i, focus, user) {
      i = Math.max(0, Math.min(tabs.length - 1, i));
      cur = i;
      tabs.forEach(function (t, j) { t.setAttribute('aria-selected', j === i ? 'true' : 'false'); t.tabIndex = j === i ? 0 : -1; });
      onSelect(i, !!user);
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i, false, true); });
      t.addEventListener('keydown', function (e) {
        var next = horizontal ? 'ArrowRight' : 'ArrowDown', prev = horizontal ? 'ArrowLeft' : 'ArrowUp', to = null;
        if (e.key === next) to = (i + 1) % tabs.length;
        else if (e.key === prev) to = (i - 1 + tabs.length) % tabs.length;
        else if (e.key === 'Home') to = 0;
        else if (e.key === 'End') to = tabs.length - 1;
        if (to !== null) { e.preventDefault(); select(to, true, true); }
      });
    });
    return { select: select, index: function () { return cur; } };
  }

  window.ssTablist = tablist;

  // ------------------------------------------------------------ skills
  var sk = $('[data-skl]');
  if (sk) {
    var gTabs = $$('.skl-g', sk), sPanels = $$('.skl-panel', sk);
    var show = function (i) { sPanels.forEach(function (p, j) { p.classList.toggle('on', j === i); }); };
    var gl = tablist(gTabs, show, false);
    if (finePointer) gTabs.forEach(function (t, i) {
      t.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') gl.select(i, false); });
    });
    sPanels.forEach(function (p) {
      var chips = $$('.skl-chip', p);
      chips.forEach(function (c) {
        c.addEventListener('click', function () {
          chips.forEach(function (o) {
            var on = o === c;
            o.setAttribute('aria-pressed', on ? 'true' : 'false');
            var ev = document.getElementById(o.getAttribute('aria-controls'));
            if (ev) ev.hidden = !on;
          });
        });
      });
    });
  }

  // ------------------------------------------------------------ hero scene
  // The character (.cast) is one element shared by hero, profile and journey; story.js moves it. Here: focus, parallax, scroll blur.
  var hero = $('[data-hero]');
  var cast = $('[data-cast]');
  if (hero && cast) {
    var focus = function (on) { hero.classList.toggle('is-focus', on); cast.classList.toggle('is-focus', on); cast.setAttribute('aria-pressed', on ? 'true' : 'false'); };
    window.ssFocus = focus;
    if (finePointer) {
      cast.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') focus(true); });
      cast.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') focus(false); });
    }
    cast.addEventListener('click', function () { var t = document.getElementById('profile'); if (t) t.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); });
    cast.addEventListener('blur', function () { if (!finePointer || !cast.matches(':hover')) focus(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') focus(false); });
    document.addEventListener('click', function (e) { if (!e.target.closest('.cast')) focus(false); });
    var raf = 0, ticking = false;
    var scroll = function () {
      ticking = false;
      var r = hero.getBoundingClientRect(), s = Math.min(1, Math.max(0, -r.top / (r.height * .75)));
      hero.style.setProperty('--s', reduce ? '0' : s.toFixed(3));
      // Touch has no hover: let the character take focus while the hero scrolls away (static layout only)
      if (!finePointer && !reduce && !document.documentElement.classList.contains('cast-travel')) { if (s > .12 && s < .75) focus(true); else if (!cast.matches(':focus')) focus(false); }
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(scroll); } }, { passive: true });
    scroll();
    if (finePointer && !reduce) {
      hero.addEventListener('pointermove', function (e) {
        var r = hero.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        cancelAnimationFrame(raf);
        raf = requestAnimationFrame(function () {
          if (window.scrollY > 40) return;
          hero.style.setProperty('--mx', (x * 2).toFixed(3)); hero.style.setProperty('--my', (y * 2).toFixed(3));
          cast.style.setProperty('--mx', (x * 2).toFixed(3)); cast.style.setProperty('--my', (y * 2).toFixed(3));
        });
      });
      hero.addEventListener('pointerleave', function () { [hero, cast].forEach(function (n) { n.style.setProperty('--mx', '0'); n.style.setProperty('--my', '0'); }); });
    }
    // Touch: one short demonstration of the focus state so it is discoverable
    if (!finePointer && !reduce) {
      setTimeout(function () { if (window.scrollY < 40) { focus(true); setTimeout(function () { focus(false); }, 1500); } }, 1600);
    }
  }
})();

// Work: the preview leans toward the cursor and lights up with the call to action
(function () {
  var prev = document.querySelector('[data-wk-prev]'), cta = document.querySelector('[data-wk-cta]');
  if (!prev || !cta) return;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches, reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var on = function (v) { prev.classList.toggle('hot', v); };
  cta.addEventListener('pointerenter', function () { on(true); }); cta.addEventListener('pointerleave', function () { on(false); });
  cta.addEventListener('focus', function () { on(true); }); cta.addEventListener('blur', function () { on(false); });
  prev.addEventListener('pointerenter', function () { on(true); });
  prev.addEventListener('pointerleave', function () { on(false); prev.style.setProperty('--px', 0); prev.style.setProperty('--py', 0); });
  if (fine && !reduce) prev.addEventListener('pointermove', function (e) {
    var r = prev.getBoundingClientRect();
    prev.style.setProperty('--px', ((e.clientX - r.left) / r.width - .5).toFixed(3)); prev.style.setProperty('--py', ((e.clientY - r.top) / r.height - .5).toFixed(3));
  });
})();
