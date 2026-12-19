/* The story: player profile (chapter 01) and journey (chapter 02) as one scene.
   Wide screens: a sticky stage. Scroll lowers the floor line into the career path, shrinks the character and walks it
   onto the selected stage. Everything else (phones, tablets, reduced motion, no JS) gets the same content stacked.
   Nothing here blocks scrolling: the page scrolls natively, the script only reads the position and sets CSS variables. */
(function () {
  var st = document.querySelector('[data-story]');
  if (!st) return;
  var $ = function (s, r) { return (r || st).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || st).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var wide = window.matchMedia('(min-width: 960px) and (min-height: 700px)');
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var lerp = function (a, b, t) { return a + (b - a) * t; };
  var smooth = function (t) { return t * t * (3 - 2 * t); };

  var stage = $('.st-stage'), P = $('.st-p'), J = $('.st-j'), ch = $('.st-char'), line = $('.st-line'), track = $('.st-track'),
      pw = $('.st-pw'), jh = $('.st-jh'), anchor = $('.st-anchor'), conn = $('.st-conn'), prog = $('.st-prog');
  var nodes = $$('.nd'), panels = $$('.st-panel'), prev = $('[data-prev]'), next = $('[data-next]'), count = $('[data-count]');
  var N = nodes.length, last = N - 1, sel = parseInt(st.getAttribute('data-cur'), 10) || 0;

  // ------------------------------------------------------------ profile attributes: one open at a time
  var attrs = $$('.st-attr');
  var openAttr = function (li, on) {
    attrs.forEach(function (x) { x.classList.remove('on'); $('.st-ab', x).setAttribute('aria-expanded', 'false'); });
    if (on) { li.classList.add('on'); $('.st-ab', li).setAttribute('aria-expanded', 'true'); }
  };
  attrs.forEach(function (li) {
    var b = $('.st-ab', li);
    b.addEventListener('click', function () { openAttr(li, !li.classList.contains('on')); });
    if (fine) b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && !li.classList.contains('on')) openAttr(li, true); });
  });

  // ------------------------------------------------------------ journey: stage selection
  var tgtX = 0, curX = null, raf = 0, pending = null;
  function paint(i) {
    sel = i;
    nodes.forEach(function (n, j) { n.classList.toggle('passed', j <= i && !n.classList.contains('next')); });
    panels.forEach(function (p, j) { p.classList.toggle('on', j === i); });
    st.style.setProperty('--sel', i);
    count.textContent = nodes[i].getAttribute('data-no');
    prev.disabled = i === 0; next.disabled = i === last;
    if (pw) pw.scrollTop = 0;
    if (pinned) { tgtX = nodeX(i); kick(); }
  }
  var tl = window.ssTablist(nodes, function (i) { paint(i); }, true);
  prev.addEventListener('click', function () { tl.select(tl.index() - 1); });
  next.addEventListener('click', function () { tl.select(tl.index() + 1); });

  // ------------------------------------------------------------ geometry (pinned layout)
  var pinned = false, SH = 0, D = 0, HOLD = 0, W = 0, cl = 0, wc = 0, chH = 0, chW = 0, pt = 0, cj = 150, x0 = 0, lastT = -1, top0 = 0;
  var nodeX = function (i) { return cl + wc * (i + .5) / N; };

  function layout() {
    var want = wide.matches && !reduce.matches;
    if (want !== pinned) {
      pinned = want;
      st.classList.toggle('is-pinned', pinned);
      if (!pinned) {
        ['height', '--sh', '--cl', '--wc', '--ch', '--pt', '--pw', '--po', '--jo', '--n', '--t'].forEach(function (k) { k.charAt(0) === '-' ? st.style.removeProperty(k) : st.style.removeProperty(k); });
        ch.style.transform = ''; line.style.transform = ''; P.inert = false; J.inert = false; ch.classList.remove('walking');
      }
    }
    if (pinned) {
      SH = window.innerHeight; W = stage.clientWidth || window.innerWidth;
      D = Math.round(SH * 1.0); HOLD = Math.round(SH * .4);
      var px = clamp(W * .05, 20, 72); wc = Math.min(1240, W - 2 * px); cl = (W - wc) / 2;
      chH = Math.min(SH * .8, 760, wc * .72); cj = 132;
      st.style.height = (SH + D + HOLD) + 'px';
      st.style.setProperty('--sh', SH + 'px'); st.style.setProperty('--cl', cl + 'px'); st.style.setProperty('--wc', wc + 'px'); st.style.setProperty('--ch', chH + 'px');
      chW = ch.offsetWidth;
      var sTop = stage.getBoundingClientRect().top;
      pt = Math.round(jh.getBoundingClientRect().bottom - sTop + cj + 30);
      st.style.setProperty('--pt', (pt - 21) + 'px');
      st.style.setProperty('--pw', (pt + 52) + 'px');
      x0 = cl + wc * .2;
      anchor.style.top = D + 'px';
      if (curX === null) curX = tgtX = nodeX(sel); else tgtX = nodeX(sel);
      curX = tgtX;
    } else {
      st.style.removeProperty('height');
      anchor.style.top = Math.max(0, J.getBoundingClientRect().top - st.getBoundingClientRect().top - 24) + 'px';
    }
    lastT = -1; render();
  }

  // ------------------------------------------------------------ render: everything is a function of scroll position t (0..1) and the selected stage
  function tNow() { return clamp(-st.getBoundingClientRect().top / D, 0, 1); }
  function render() {
    if (!pinned) { flat(); return; }
    var t = tNow(), e = smooth(clamp(t / .75, 0, 1));
    st.style.setProperty('--po', clamp(t / .26, 0, 1).toFixed(3));
    st.style.setProperty('--jo', smooth(clamp((t - .46) / .3, 0, 1)).toFixed(3));
    st.style.setProperty('--n', clamp((t - .28) / .42, 0, 1).toFixed(3));
    st.style.setProperty('--t', t.toFixed(3));
    var fy = lerp(SH - 56, pt, e), feet = lerp(SH - 56, pt - 17, e), s = lerp(1, cj / chH, e), cx = lerp(x0, curX, e);
    ch.style.transform = 'translate3d(' + (cx - chW / 2).toFixed(1) + 'px,' + (-(SH - feet)).toFixed(1) + 'px,0) scale(' + s.toFixed(4) + ')';
    line.style.transform = 'translate3d(0,' + fy.toFixed(1) + 'px,0)';
    var pOff = t > .3, jOff = t < .5;
    if (P.inert !== pOff) P.inert = pOff;
    if (J.inert !== jOff) J.inert = jOff;
    prog.querySelectorAll('button').forEach(function (b, i) { b.setAttribute('aria-current', (i === 0) === (t < .5) ? 'true' : 'false'); });
    if (pending && ((pending.to === 1 && t > .97) || (pending.to === 0 && t < .03))) {
      var el = pending.to === 1 ? nodes[sel] : $('.st-attr.on .st-ab') || $('.st-ab');
      pending = null; if (el) el.focus({ preventScroll: true });
    }
  }
  // stacked layout: the connector line draws as it scrolls into view
  function flat() {
    var r = conn.getBoundingClientRect(), c = clamp((window.innerHeight * .85 - r.top) / (r.height + window.innerHeight * .25), 0, 1);
    conn.style.setProperty('--c', c.toFixed(3));
  }

  // the character glides to the selected stage (eased, only while it is moving)
  function kick() { if (!raf) raf = requestAnimationFrame(tick); }
  function tick() {
    raf = 0;
    var d = tgtX - curX;
    if (Math.abs(d) < .4) { curX = tgtX; ch.classList.remove('walking'); render(); return; }
    curX += d * (reduce.matches ? 1 : .14);
    ch.classList.add('walking'); render(); raf = requestAnimationFrame(tick);
  }

  // ------------------------------------------------------------ navigation between the chapters
  function pageTop() { return st.getBoundingClientRect().top + window.scrollY; }
  function goTo(n) {
    var behavior = reduce.matches ? 'auto' : 'smooth';
    if (pinned) { pending = { to: n }; window.scrollTo({ top: pageTop() + (n ? D : 0), behavior: behavior }); }
    else {
      var target = n ? J : P;
      var y = target.getBoundingClientRect().top + window.scrollY - 80;
      window.scrollTo({ top: n ? y : pageTop(), behavior: behavior });
      setTimeout(function () { var el = n ? nodes[sel] : $('.st-ab'); if (el) el.focus({ preventScroll: true }); }, reduce.matches ? 0 : 500);
    }
  }
  $$('[data-to]').forEach(function (b) { b.addEventListener('click', function () { goTo(parseInt(b.getAttribute('data-to'), 10)); }); });

  var tick2 = false;
  window.addEventListener('scroll', function () { if (!tick2) { tick2 = true; requestAnimationFrame(function () { tick2 = false; render(); }); } }, { passive: true });
  var rs; window.addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(layout, 120); });
  wide.addEventListener && wide.addEventListener('change', layout);
  reduce.addEventListener && reduce.addEventListener('change', layout);

  // mouse: the orb and the character drift a little in opposite directions (profile chapter only)
  if (fine) {
    var mraf = 0;
    st.addEventListener('pointermove', function (e) {
      if (reduce.matches || !pinned) return;
      var r = stage.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      cancelAnimationFrame(mraf);
      mraf = requestAnimationFrame(function () {
        var k = 1 - clamp(tNow() / .5, 0, 1);
        ch.style.setProperty('--ox', (-x * 26 * k).toFixed(1) + 'px'); ch.style.setProperty('--oy', (-y * 14 * k).toFixed(1) + 'px');
      });
    });
  }

  layout();
  window.addEventListener('load', function () { layout(); if (location.hash === '#journey' || location.hash === '#profile') { var a = document.getElementById(location.hash.slice(1)); a && a.scrollIntoView(); } });
  document.addEventListener('DOMContentLoaded', layout);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);
  paint(sel);
})();
