/* Work portfolio interactions. Progressive enhancement only: every level reads and navigates without this file. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = document.documentElement;
  var body = document.body;
  var store = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ICON = {
    plus: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>',
    minus: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14"/></svg>',
    reset: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12a8 8 0 1 0 2.6-5.9M4 4v4.5h4.5"/></svg>',
    close: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    prev: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H5M11 6l-6 6 6 6"/></svg>',
    next: '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
  };

  // ---- Remember the last project, and point Level 2-4 links on Level 1 at it
  var pid = body.getAttribute('data-project');
  if (pid) store.set('ss-last-project', pid);
  else if (body.getAttribute('data-page') === 'work') {
    var last = store.get('ss-last-project');
    if (last && /^project-\d+$/.test(last)) {
      var suffix = { 2: '.html', 3: '-case.html', 4: '-details.html' };
      $$('[data-lvl]').forEach(function (a) { var n = a.getAttribute('data-lvl'); if (suffix[n]) a.setAttribute('href', last + suffix[n]); });
      $$('.ldock .ld[data-level]').forEach(function (a) { var n = a.getAttribute('data-level'); if (suffix[n]) a.setAttribute('href', last + suffix[n]); });
      var nx = $('.ldock .ld-arrow[data-level="2"]'); if (nx) nx.setAttribute('href', last + '.html');
    }
  }

  // ---- Level 1: featured preview, filter
  $$('.wf-th').forEach(function (b) {
    var show = function () {
      var view = $('.wf-view'), im = $('.wf-img', view), cap = $('.wf-cap', view);
      $$('.wf-th').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      im.src = b.getAttribute('data-src'); im.alt = b.getAttribute('data-alt'); cap.textContent = b.getAttribute('data-caption');
      var h = b.getAttribute('data-href'), pj = store.get('ss-last-project');
      view.setAttribute('href', h);
    };
    b.addEventListener('click', show);
    b.addEventListener('mouseenter', function (e) { if (window.matchMedia('(hover: hover)').matches) show(); });
  });
  var filt = $('.wk-filter');
  if (filt) {
    var cnt = $('#wk-count'), msg = cnt ? cnt.textContent : '';
    $$('button', filt).forEach(function (b) {
      b.addEventListener('click', function () {
        var f = b.getAttribute('data-f'), n = 0;
        $$('button', filt).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        $$('.wk-card').forEach(function (c) { var on = f === 'all' || c.getAttribute('data-status') === f; c.hidden = !on; if (on) n++; });
        if (cnt) cnt.textContent = f === 'all' ? msg : n + (n === 1 ? ' project' : ' projects') + ' shown.';
      });
    });
  }

  // ---- Level 3: process track
  $$('[data-track]').forEach(function (trk) {
    var sec = trk.closest('section');
    var btns = $$('[data-trk]', sec);
    var step = function () { var c = $('li', trk); return c ? c.getBoundingClientRect().width + 16 : 300; };
    var sync = function () {
      var max = trk.scrollWidth - trk.clientWidth - 2;
      btns.forEach(function (b) { b.disabled = b.getAttribute('data-trk') === '-1' ? trk.scrollLeft < 2 : trk.scrollLeft > max; });
      var ctl = $('.wk-trk-ctl', sec); if (ctl) ctl.style.visibility = max > 2 ? 'visible' : 'hidden';
    };
    btns.forEach(function (b) { b.addEventListener('click', function () { trk.scrollBy({ left: step() * +b.getAttribute('data-trk'), behavior: reduce ? 'auto' : 'smooth' }); }); });
    trk.addEventListener('scroll', function () { window.requestAnimationFrame(sync); }, { passive: true });
    trk.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { trk.scrollBy({ left: step(), behavior: reduce ? 'auto' : 'smooth' }); e.preventDefault(); }
      if (e.key === 'ArrowLeft') { trk.scrollBy({ left: -step(), behavior: reduce ? 'auto' : 'smooth' }); e.preventDefault(); }
    });
    window.addEventListener('resize', sync); sync();
  });

  // ---- Level 3: flow steps preview their screen
  $$('.flow').forEach(function (fl) {
    var fx = fl.closest('.wk-feature'), im = $('.fx-img', fx), a = $('.fx-a', fx), cap = $('.fx-cap', fx);
    $$('button.fs', fl).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('button.fs', fl).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        var s = b.getAttribute('data-src');
        im.src = s; im.alt = b.getAttribute('data-alt'); a.setAttribute('href', s); a.setAttribute('data-caption', b.getAttribute('data-caption')); cap.textContent = b.getAttribute('data-caption');
      });
    });
  });

  // ---- Level 4: tabs (ARIA), linked from other pages by hash
  $$('[data-tabs]').forEach(function (box) {
    var tabs = $$('[role="tab"]', box), panels = tabs.map(function (t) { return document.getElementById(t.getAttribute('aria-controls')); });
    var select = function (i, focus, push) {
      tabs.forEach(function (t, j) { var on = i === j; t.setAttribute('aria-selected', on ? 'true' : 'false'); t.tabIndex = on ? 0 : -1; panels[j].hidden = !on; });
      if (focus) tabs[i].focus();
      if (push && history.replaceState) history.replaceState(null, '', '#' + tabs[i].getAttribute('data-tab'));
      closePop();
    };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i, false, true); });
      t.addEventListener('keydown', function (e) {
        var k = e.key, n = tabs.length, j = -1;
        if (k === 'ArrowRight') j = (i + 1) % n; else if (k === 'ArrowLeft') j = (i - 1 + n) % n; else if (k === 'Home') j = 0; else if (k === 'End') j = n - 1;
        if (j > -1) { e.preventDefault(); select(j, true, true); }
      });
    });
    var fromHash = function (scroll) {
      var h = location.hash.slice(1), i = tabs.map(function (t) { return t.getAttribute('data-tab'); }).indexOf(h);
      if (i > -1) { select(i, false, false); if (scroll) { var s = box.closest('section'); if (s) s.scrollIntoView({ behavior: 'auto', block: 'start' }); } }
    };
    select(0, false, false); fromHash(true);
    window.addEventListener('hashchange', function () { fromHash(true); });
    $$('[data-open-tab]').forEach(function (a) { a.addEventListener('click', function (e) {
      var i = tabs.map(function (t) { return t.getAttribute('data-tab'); }).indexOf(a.getAttribute('data-open-tab'));
      if (i > -1) { e.preventDefault(); select(i, false, true); var s = box.closest('section'); if (s) s.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' }); }
    }); });
  });

  // ---- Level 4: annotation switch and pins
  var pop = null, popPin = null;
  function closePop() { if (pop) { pop.remove(); pop = null; } if (popPin) { popPin.setAttribute('aria-expanded', 'false'); popPin = null; } $$('.shot-notes li.hit').forEach(function (l) { l.classList.remove('hit'); }); }
  var gal = $('.wk-gal'), sw = $('[data-annot]');
  if (gal && sw) {
    var saved = store.get('ss-annot');
    if (saved === '0') { gal.classList.remove('annot'); sw.setAttribute('aria-pressed', 'false'); }
    sw.addEventListener('click', function () {
      var on = sw.getAttribute('aria-pressed') !== 'true';
      sw.setAttribute('aria-pressed', on ? 'true' : 'false'); gal.classList.toggle('annot', on); store.set('ss-annot', on ? '1' : '0'); closePop();
    });
  }
  $$('.pin').forEach(function (pin) {
    pin.setAttribute('aria-expanded', 'false');
    pin.addEventListener('click', function (e) {
      e.stopPropagation();
      var same = popPin === pin; closePop(); if (same) return;
      var fig = pin.closest('.shot-fig');
      pop = document.createElement('div'); pop.className = 'pin-pop'; pop.setAttribute('role', 'status'); pop.textContent = pin.getAttribute('data-note');
      fig.appendChild(pop); popPin = pin; pin.setAttribute('aria-expanded', 'true');
      var x = parseFloat(pin.style.left), y = parseFloat(pin.style.top), fw = fig.clientWidth, fh = fig.clientHeight;
      var pw = pop.offsetWidth, ph = pop.offsetHeight, px = x / 100 * fw, py = y / 100 * fh;
      var left = Math.max(8, Math.min(fw - pw - 8, px - pw / 2));
      var top = py + 18 + ph > fh - 6 ? py - 18 - ph : py + 18;
      pop.style.left = left + 'px'; pop.style.top = Math.max(6, top) + 'px';
      var idx = $$('.pin', fig).indexOf(pin), li = $$('.shot-notes li', fig.closest('.shot'))[idx]; if (li) li.classList.add('hit');
    });
  });
  document.addEventListener('click', function (e) { if (pop && !e.target.closest('.pin')) closePop(); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closePop(); });

  // ---- Image viewer: zoom, pan, pinch, keyboard, previous / next within a group
  var lb = null, items = [], cur = 0, S = 1, TX = 0, TY = 0, opener = null;
  var pts = {}, pinch0 = 0, scale0 = 1;
  function build() {
    lb = document.createElement('div'); lb.className = 'lbx'; lb.hidden = true;
    lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true'); lb.setAttribute('aria-label', 'Image viewer');
    lb.innerHTML = '<div class="lbx-top"><p class="lbx-cap" aria-live="polite"></p><div class="lbx-tools">' +
      '<button type="button" data-z="out" aria-label="Zoom out">' + ICON.minus + '</button><button type="button" data-z="in" aria-label="Zoom in">' + ICON.plus + '</button>' +
      '<button type="button" data-z="reset" aria-label="Reset zoom">' + ICON.reset + '</button><button type="button" data-z="close" aria-label="Close viewer">' + ICON.close + '</button></div></div>' +
      '<div class="lbx-stage"><button type="button" class="lbx-prev" aria-label="Previous image">' + ICON.prev + '</button><img class="lbx-img" alt="" draggable="false">' +
      '<button type="button" class="lbx-next" aria-label="Next image">' + ICON.next + '</button><p class="lbx-hint">Scroll or pinch to zoom, drag to move</p></div>';
    document.body.appendChild(lb);
    var stage = $('.lbx-stage', lb), im = $('.lbx-img', lb);
    $('[data-z="close"]', lb).addEventListener('click', close);
    $('[data-z="in"]', lb).addEventListener('click', function () { zoomBy(1.5); });
    $('[data-z="out"]', lb).addEventListener('click', function () { zoomBy(1 / 1.5); });
    $('[data-z="reset"]', lb).addEventListener('click', function () { S = 1; TX = 0; TY = 0; paint(); });
    $('.lbx-prev', lb).addEventListener('click', function () { go(-1); });
    $('.lbx-next', lb).addEventListener('click', function () { go(1); });
    stage.addEventListener('wheel', function (e) { e.preventDefault(); zoomBy(e.deltaY < 0 ? 1.18 : 1 / 1.18, e.clientX, e.clientY); }, { passive: false });
    stage.addEventListener('dblclick', function (e) { if (S > 1.05) { S = 1; TX = 0; TY = 0; paint(); } else { zoomBy(2.5, e.clientX, e.clientY); } });
    stage.addEventListener('pointerdown', function (e) {
      if (e.target.closest('button')) return;
      stage.setPointerCapture(e.pointerId); pts[e.pointerId] = { x: e.clientX, y: e.clientY };
      var ids = Object.keys(pts); if (ids.length === 2) { pinch0 = dist(); scale0 = S; } stage.classList.add('drag');
    });
    stage.addEventListener('pointermove', function (e) {
      var p = pts[e.pointerId]; if (!p) return;
      var ids = Object.keys(pts);
      if (ids.length === 2) { pts[e.pointerId] = { x: e.clientX, y: e.clientY }; var d = dist(); if (pinch0) { S = clamp(scale0 * d / pinch0, 1, 8); paint(); } return; }
      if (S > 1) { TX += e.clientX - p.x; TY += e.clientY - p.y; paint(); }
      pts[e.pointerId] = { x: e.clientX, y: e.clientY };
    });
    var up = function (e) { delete pts[e.pointerId]; pinch0 = 0; if (!Object.keys(pts).length) stage.classList.remove('drag'); if (S <= 1.02) { S = 1; TX = 0; TY = 0; paint(); } };
    stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up);
    lb.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); close(); }
      else if (e.key === 'ArrowRight') go(1); else if (e.key === 'ArrowLeft') go(-1);
      else if (e.key === '+' || e.key === '=') zoomBy(1.5); else if (e.key === '-') zoomBy(1 / 1.5);
      else if (e.key === '0') { S = 1; TX = 0; TY = 0; paint(); }
      else if (e.key === 'Tab') {
        var f = $$('button:not(:disabled)', lb), first = f[0], lastb = f[f.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); lastb.focus(); }
        else if (!e.shiftKey && document.activeElement === lastb) { e.preventDefault(); first.focus(); }
      }
    });
  }
  function dist() { var k = Object.keys(pts); if (k.length < 2) return 0; var a = pts[k[0]], b = pts[k[1]]; return Math.hypot(a.x - b.x, a.y - b.y); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function paint() {
    var im = $('.lbx-img', lb), st = $('.lbx-stage', lb);
    if (S <= 1) { TX = 0; TY = 0; } else {
      var mx = Math.max(0, (im.offsetWidth * S - st.clientWidth) / 2 + 40), my = Math.max(0, (im.offsetHeight * S - st.clientHeight) / 2 + 40);
      TX = clamp(TX, -mx, mx); TY = clamp(TY, -my, my);
    }
    im.style.transform = 'translate(-50%,-50%) translate(' + TX + 'px,' + TY + 'px) scale(' + S + ')';
    $('[data-z="out"]', lb).disabled = S <= 1; $('[data-z="in"]', lb).disabled = S >= 8;
  }
  function zoomBy(f, cx, cy) {
    var ns = clamp(S * f, 1, 8), st = $('.lbx-stage', lb), r = st.getBoundingClientRect();
    if (cx != null) { var ox = cx - (r.left + r.width / 2) - TX, oy = cy - (r.top + r.height / 2) - TY; TX -= ox * (ns / S - 1); TY -= oy * (ns / S - 1); }
    S = ns; paint();
  }
  function show(i) {
    cur = (i + items.length) % items.length; S = 1; TX = 0; TY = 0;
    var a = items[cur], im = $('.lbx-img', lb);
    im.src = a.getAttribute('href'); im.alt = a.getAttribute('data-caption') || '';
    $('.lbx-cap', lb).textContent = (a.getAttribute('data-caption') || '') + (items.length > 1 ? '  ·  ' + (cur + 1) + ' of ' + items.length : '');
    var multi = items.length > 1; $('.lbx-prev', lb).hidden = !multi; $('.lbx-next', lb).hidden = !multi;
    paint();
  }
  function go(d) { if (items.length > 1) show(cur + d); }
  function open(a) {
    if (!lb) build();
    var g = a.getAttribute('data-lb-group');
    items = $$('[data-lb]').filter(function (x) { return x.getAttribute('data-lb-group') === g && x.offsetParent !== null; });
    if (items.indexOf(a) < 0) items = [a];
    opener = a; closePop();
    lb.hidden = false; root.classList.add('lb-open'); show(items.indexOf(a));
    $('[data-z="close"]', lb).focus();
  }
  function close() { if (!lb || lb.hidden) return; lb.hidden = true; root.classList.remove('lb-open'); if (opener) opener.focus(); }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-lb]');
    if (a && !e.metaKey && !e.ctrlKey && !e.shiftKey) { e.preventDefault(); open(a); }
  });

  // ---- Segmented control with panes (type roles, token tiers, journey stages, Without / With ...)
  $$('[data-seg]').forEach(function (box) {
    var btns = $$('.seg-bar button', box), panes = $$('[data-pane]', box);
    var pick = function (i, scroll) {
      btns.forEach(function (b, j) { b.setAttribute('aria-pressed', i === j ? 'true' : 'false'); });
      panes.forEach(function (p, j) { p.hidden = i !== j; });
      if (scroll) { var r = box.getBoundingClientRect(); if (r.top < 70 || r.top > window.innerHeight * .6) window.scrollTo({ top: r.top + window.scrollY - 110, behavior: reduce ? 'auto' : 'smooth' }); }
    };
    btns.forEach(function (b, i) {
      b.addEventListener('click', function () { pick(i, false); });
      b.addEventListener('keydown', function (e) {
        var j = -1; if (e.key === 'ArrowRight') j = (i + 1) % btns.length; else if (e.key === 'ArrowLeft') j = (i - 1 + btns.length) % btns.length;
        if (j > -1) { e.preventDefault(); pick(j, false); btns[j].focus(); }
      });
    });
    pick(0, false);
    var fromHash = function () {
      var h = location.hash.slice(1); if (!h) return;
      for (var i = 0; i < btns.length; i++) if (btns[i].getAttribute('data-key') === h) { pick(i, true); return; }
    };
    fromHash(); window.addEventListener('hashchange', fromHash);
  });

  // ---- Screen sequence: one step at a time, with arrows, dots and keys
  $$('[data-seq]').forEach(function (box) {
    var steps = $$('.sq-step', box), n = steps.length, i = 0;
    var nav = document.createElement('div'); nav.className = 'sq-nav';
    nav.innerHTML = '<button type="button" class="wk-rnd" data-d="-1" aria-label="Previous step">' + ICON.prev + '</button><button type="button" class="wk-rnd" data-d="1" aria-label="Next step">' + ICON.next + '</button>' +
      '<div class="sq-dots" role="group" aria-label="Steps"></div><span class="sq-count" aria-live="polite"></span>';
    box.appendChild(nav);
    var dots = $('.sq-dots', nav), count = $('.sq-count', nav);
    steps.forEach(function (st, k) { var d = document.createElement('button'); d.type = 'button'; d.setAttribute('aria-label', 'Step ' + (k + 1) + ': ' + (st.getAttribute('data-label') || '')); d.addEventListener('click', function () { show(k); }); dots.appendChild(d); });
    function show(k) {
      i = (k + n) % n;
      steps.forEach(function (s, j) { s.hidden = j !== i; });
      $$('button', dots).forEach(function (d, j) { if (j === i) d.setAttribute('aria-current', 'step'); else d.removeAttribute('aria-current'); });
      count.textContent = (i + 1) + ' of ' + n;
    }
    $$('[data-d]', nav).forEach(function (b) { b.addEventListener('click', function () { show(i + +b.getAttribute('data-d')); }); });
    box.setAttribute('tabindex', '0');
    box.addEventListener('keydown', function (e) { if (e.target !== box) return; if (e.key === 'ArrowRight') { show(i + 1); e.preventDefault(); } else if (e.key === 'ArrowLeft') { show(i - 1); e.preventDefault(); } });
    show(0);
  });

  // ---- Design system: component library filter
  var lf = $('[data-libfilter]');
  if (lf) {
    var cnt2 = $('#lib-count'), all = cnt2 ? cnt2.getAttribute('data-all') : '';
    $$('button', lf).forEach(function (b) {
      b.addEventListener('click', function () {
        var f = b.getAttribute('data-fam'), k = 0;
        $$('button', lf).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        $$('.lib-grid li').forEach(function (li) { var on = f === 'all' || li.getAttribute('data-fam') === f; li.hidden = !on; if (on) k++; });
        if (cnt2) cnt2.textContent = k + (f === 'all' ? ' sheets and sections shown. Select one to enlarge it.' : (k === 1 ? ' sheet' : ' sheets') + ' in this family. Select one to enlarge it.');
      });
    });
  }

  // ---- Design system: token chain (core token -> primitive -> value)
  $$('[data-tc]').forEach(function (box) {
    var rows = $$('.tc-row', box), panes = $$('.tc-pane', box);
    rows.forEach(function (r) {
      r.addEventListener('click', function () {
        var k = r.getAttribute('data-role');
        rows.forEach(function (x) { x.setAttribute('aria-pressed', x === r ? 'true' : 'false'); });
        panes.forEach(function (p) { p.hidden = p.getAttribute('data-for') !== k; });
      });
    });
  });

  // ---- Guideline: copy a colour value
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-copy'), tag = $('.sw-c', b);
      var done = function (ok) { if (tag) { tag.textContent = ok ? 'Copied' : v; setTimeout(function () { tag.textContent = ''; }, 1600); } };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(v).then(function () { done(true); }, function () { done(false); });
      else done(false);
    });
  });
})();
