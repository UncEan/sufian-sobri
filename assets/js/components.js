/* Player card, journey path and skills map. Progressive enhancement: without this file all content is visible. */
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

  // ------------------------------------------------------------ player card
  var pc = $('[data-pcard]');
  if (pc) {
    var pTabs = $$('.pc-seg', pc), pPanels = $$('.pc-panel', pc);
    var pl = tablist(pTabs, function (i) { pPanels.forEach(function (p, j) { p.classList.toggle('on', j === i); }); }, true);
    if (finePointer) pTabs.forEach(function (t, i) {
      t.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') pl.select(i, false); });
    });
    if (finePointer && !reduce) {
      pc.addEventListener('pointermove', function (e) {
        var r = pc.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        pc.style.setProperty('--ry', (x * 6).toFixed(2) + 'deg');
        pc.style.setProperty('--rx', (-y * 6).toFixed(2) + 'deg');
      });
      pc.addEventListener('pointerleave', function () { pc.style.setProperty('--rx', '0deg'); pc.style.setProperty('--ry', '0deg'); });
    }
  }

  // ------------------------------------------------------------ journey
  var jn = $('[data-jny]');
  if (jn) {
    var nodes = $$('.jny-node', jn), panels = $$('.jny-panel', jn), track = $('.jny-track', jn);
    var prev = $('[data-prev]', jn), next = $('[data-next]', jn), count = $('[data-count]', jn);
    var last = nodes.length - 1, current = parseInt(jn.getAttribute('data-cur'), 10) || 0, touched = false, timer = null;
    var paint = function (i) {
      nodes.forEach(function (n, j) { n.classList.toggle('passed', j <= i && !n.classList.contains('next')); });
      panels.forEach(function (p, j) { p.classList.toggle('on', j === i); });
      track.style.setProperty('--p', (i / last).toFixed(4));
      count.textContent = nodes[i].getAttribute('data-no');
      prev.disabled = i === 0; next.disabled = i === last;
    };
    var jl = tablist(nodes, function (i, user) { if (user) { touched = true; clearInterval(timer); } paint(i); }, true);
    prev.addEventListener('click', function () { touched = true; clearInterval(timer); jl.select(jl.index() - 1); });
    next.addEventListener('click', function () { touched = true; clearInterval(timer); jl.select(jl.index() + 1); });
    paint(current);
    // The first time the path scrolls into view it plays through to the current level, unless you have touched it
    if ('IntersectionObserver' in window && !reduce) {
      var io = new IntersectionObserver(function (en) {
        if (!en[0].isIntersecting) return;
        io.disconnect();
        if (touched) return;
        var i = 0; jl.select(0);
        timer = setInterval(function () {
          if (touched) { clearInterval(timer); return; }
          i++; jl.select(i);
          if (i >= current) clearInterval(timer);
        }, 420);
      }, { threshold: .55 });
      io.observe(jn);
    }
  }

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
  var hero = $('[data-hero]');
  if (hero) {
    var hb = $('.h-portrait', hero);
    var focus = function (on) { hero.classList.toggle('is-focus', on); hb.setAttribute('aria-pressed', on ? 'true' : 'false'); };
    if (finePointer) {
      hb.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') focus(true); });
      hb.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') focus(false); });
    }
    hb.addEventListener('click', function () { focus(!hero.classList.contains('is-focus')); });
    hb.addEventListener('blur', function () { if (!finePointer || !hb.matches(':hover')) focus(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') focus(false); });
    document.addEventListener('click', function (e) { if (!e.target.closest('.h-portrait')) focus(false); });
    // Mouse parallax, and a scroll value that carries the scene into the next section
    var raf = 0, ticking = false;
    var scroll = function () {
      ticking = false;
      var r = hero.getBoundingClientRect(), s = Math.min(1, Math.max(0, -r.top / (r.height * .75)));
      hero.style.setProperty('--s', reduce ? '0' : s.toFixed(3));
      // On touch there is no hover: let the portrait take focus as the scene scrolls away
      if (!finePointer && !reduce) { if (s > .12 && s < .75) hero.classList.add('is-focus'); else if (!hb.matches(':focus')) hero.classList.remove('is-focus'); }
    };
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(scroll); } }, { passive: true });
    scroll();
    if (finePointer && !reduce) {
      hero.addEventListener('pointermove', function (e) {
        var r = hero.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
        cancelAnimationFrame(raf);
        raf = requestAnimationFrame(function () { hero.style.setProperty('--mx', (x * 2).toFixed(3)); hero.style.setProperty('--my', (y * 2).toFixed(3)); });
      });
      hero.addEventListener('pointerleave', function () { hero.style.setProperty('--mx', '0'); hero.style.setProperty('--my', '0'); });
    }
    // Touch: one short demonstration of the focus state so it is discoverable
    if (!finePointer && !reduce) {
      setTimeout(function () { if (window.scrollY < 40) { focus(true); setTimeout(function () { focus(false); }, 1500); } }, 1600);
    }
  }
})();
