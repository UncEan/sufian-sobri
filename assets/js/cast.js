/* One character through three scenes. The page scrolls natively; this only reads the scroll position and sets a transform.
   Wide screens: the character (.cast) is lifted into a fixed layer and placed between three empty slots:
   the hero slot, the profile slot and the journey marker above the active milestone. Position = a blend of two slots,
   so there is never a jump and never a second copy. Phones, tablets and reduced motion: it stays in the hero. */
(function () {
  var cast = document.querySelector('[data-cast]');
  if (!cast) return;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var wide = window.matchMedia('(min-width: 960px)');
  var phone = window.matchMedia('(max-width: 767px)');
  var morph = false, avEl = null;
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var lerp = function (a, b, t) { return a + (b - a) * t; };
  var ease = function (t) { return t * t * (3 - 2 * t); };

  var heroSlot = $('.slot-hero'), pfSlot = $('.slot-pf'), jrSlot = $('.slot-jr'), pfSec = $('.profile'), jrn = $('[data-jrn]');
  var rail = $('.jrn-rail'), line = $('.jrn-line'), items = $$('.ms'), btns = $$('.ms-btn'), N = items.length;
  var travel = false, H0 = 0, W0 = 0, active = parseInt(jrn.getAttribute('data-cur'), 10) || 0, touched = false, walkT = 0, loopUntil = 0, raf = 0;

  // ------------------------------------------------------------ journey: select a milestone
  function select(i, user) {
    if (user) touched = true;
    active = i;
    items.forEach(function (li, j) {
      li.classList.toggle('on', j === i); li.classList.toggle('done', j < i);
      btns[j].setAttribute('aria-expanded', j === i ? 'true' : 'false');
    });
    place(); loop(900);
    if (travel) { cast.classList.add('walking'); clearTimeout(walkT); walkT = setTimeout(function () { cast.classList.remove('walking'); }, 650); }
  }
  btns.forEach(function (b, i) {
    b.addEventListener('click', function () { select(i, true); });
    b.addEventListener('focus', function () { if (i !== active) select(i, true); });
    if (fine) b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && wide.matches && i !== active) select(i, true); });
    b.addEventListener('keydown', function (e) {
      var to = null;
      if (e.key === 'ArrowRight' || e.key === 'ArrowDown') to = Math.min(N - 1, i + 1);
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') to = Math.max(0, i - 1);
      if (to !== null && to !== i) { e.preventDefault(); btns[to].focus(); }
    });
  });

  // the path line and the marker slot follow the active milestone's dot
  function dotX(i) { var d = $('.ms-dot', items[i]), r = d.getBoundingClientRect(), rr = rail.getBoundingClientRect(); return r.left + r.width / 2 - rr.left; }
  function place() {
    if (!travel) { line.style.removeProperty('--ll'); line.style.removeProperty('--lw'); line.style.setProperty('--lp', (active / (N - 1)).toFixed(3)); return; }
    var x0 = dotX(0), x1 = dotX(N - 1);
    line.style.setProperty('--ll', x0 + 'px'); line.style.setProperty('--lw', (x1 - x0) + 'px');
    line.style.setProperty('--lp', (active / (N - 1)).toFixed(3));
    jrSlot.style.setProperty('--sx', dotX(active) + 'px');
  }

  // ------------------------------------------------------------ the character
  function box(el) { var r = el.getBoundingClientRect(); return { cx: r.left + r.width / 2, b: r.bottom, h: r.height }; }
  function render() {
    raf = 0;
    var y = window.scrollY, vh = window.innerHeight;
    // reveal the milestones as the rail comes into view; the active one follows the scroll until the visitor takes over
    var rr = rail.getBoundingClientRect();
    items.forEach(function (li, i) { if (!li.classList.contains('in') && rr.top < vh * .85 - i * 20) li.classList.add('in'); });
    if (travel && !touched) {
      var p = clamp((vh * .7 - rr.top) / (rr.height * .85), 0, 1), idx = Math.min(N - 1, Math.floor(p * N * .999));
      if (idx === idx && idx !== active) select(idx, false);
    }
    if (morph) { renderMorph(y, vh); return; }
    if (!travel) return;
    var A = box(heroSlot), B = box(pfSlot), C = box(jrSlot);
    var P0 = pfSec.getBoundingClientRect().top + y, PH = pfSec.offsetHeight, Mb = C.b + y;
    var g1 = ease(clamp(y / (P0 * .9), 0, 1));
    var ys = P0 + PH * .3, ye = Math.max(ys + 240, Mb - vh * .62);
    var g2 = ease(clamp((y - ys) / (ye - ys), 0, 1));
    var cx, b, h;
    if (g2 > 0) { cx = lerp(B.cx, C.cx, g2); b = lerp(B.b, C.b, g2); h = lerp(B.h, C.h, g2); }
    else { cx = lerp(A.cx, B.cx, g1); b = lerp(A.b, B.b, g1); h = lerp(A.h, B.h, g1); }
    var s = h / H0;
    cast.style.transform = 'translate3d(' + (cx - W0 * s / 2).toFixed(1) + 'px,' + (b - H0 * s).toFixed(1) + 'px,0) scale(' + s.toFixed(4) + ')';
    var atHero = g1 < .02 && g2 === 0;
    if (cast.classList.contains('at-hero') !== atHero) {
      cast.classList.toggle('at-hero', atHero);
      cast.tabIndex = atHero ? 0 : -1; cast.setAttribute('aria-hidden', atHero ? 'false' : 'true');
      if (!atHero) { cast.style.setProperty('--mx', '0'); cast.style.setProperty('--my', '0'); if (window.ssFocus) window.ssFocus(false); }
    }
    cast.style.visibility = (b < -30 || b - h > vh + 30) ? 'hidden' : 'visible';
    pfSec.style.setProperty('--pg', clamp((g1 - .25) / .65, 0, 1).toFixed(3));
  }
  // Phones: the hero character shrinks into the round profile photo beside the name as you scroll, then hands over to it.
  // The avatar is the same portrait cropped in a circle, so the target is its image box; an iris (clip-path) closes onto the circle.
  function renderMorph(y, vh) {
    var im = avEl.querySelector('img'), T = im.getBoundingClientRect(), ac = avEl.getBoundingClientRect();
    var A = box(heroSlot), P0 = pfSec.getBoundingClientRect().top + y;
    var g = ease(clamp(y / (P0 * .8), 0, 1));
    var Tc = { cx: T.left + T.width / 2, b: T.bottom, h: T.height };
    var cx = lerp(A.cx, Tc.cx, g), b = lerp(A.b, Tc.b, g), h = lerp(A.h, Tc.h, g);
    var s = h / H0, sf = Tc.h / H0;
    cast.style.transform = 'translate3d(' + (cx - W0 * s / 2).toFixed(1) + 'px,' + (b - H0 * s).toFixed(1) + 'px,0) scale(' + s.toFixed(4) + ')';
    // iris: from "everything" to the avatar circle (local, unscaled coordinates of the character)
    var ex = (ac.left + ac.width / 2 - (Tc.cx - W0 * sf / 2)) / sf, ey = (ac.top + ac.height / 2 - (Tc.b - Tc.h)) / sf, er = ac.width / 2 / sf;
    var t = ease(clamp((g - .3) / .7, 0, 1)), sx = W0 / 2, sy = H0 * .55, sr = H0 * 3;
    cast.style.clipPath = t > 0 ? 'circle(' + lerp(sr, er, t).toFixed(1) + 'px at ' + lerp(sx, ex, t).toFixed(1) + 'px ' + lerp(sy, ey, t).toFixed(1) + 'px)' : '';
    var atHero = g < .02;
    if (cast.classList.contains('at-hero') !== atHero) {
      cast.classList.toggle('at-hero', atHero);
      cast.tabIndex = atHero ? 0 : -1; cast.setAttribute('aria-hidden', atHero ? 'false' : 'true');
      if (!atHero) { cast.style.setProperty('--mx', '0'); cast.style.setProperty('--my', '0'); if (window.ssFocus) window.ssFocus(false); }
    }
    var done = g > .995;
    pfSec.classList.toggle('morph-on', !done);
    cast.style.visibility = (done || b < -30 || b - h > vh + 30) ? 'hidden' : 'visible';
  }
  function frame() { if (!raf) raf = requestAnimationFrame(render); }
  function loop(ms) {            // keep rendering while the marker slot glides after a click
    loopUntil = Math.max(loopUntil, performance.now() + ms);
    (function step() { if (performance.now() < loopUntil) { requestAnimationFrame(function () { render(); step(); }); } })();
  }

  // ------------------------------------------------------------ mode: travel (wide) or stay in the hero
  function setMode() {
    var calm = reduce.matches;
    var wantT = wide.matches && !calm, wantM = !wantT && phone.matches && !calm && !!$('.pf-name .avatar');
    if (wantT !== travel || wantM !== morph) {
      var lifted = travel || morph, lift = wantT || wantM;
      travel = wantT; morph = wantM;
      root.classList.toggle('cast-travel', travel);
      root.classList.toggle('cast-morph', morph);
      avEl = morph ? $('.pf-name .avatar') : null;
      if (morph) { var ai = avEl.querySelector('img'); ai.loading = 'eager'; }
      if (lift && !lifted) { var mn = $('#main'); mn.parentNode.insertBefore(cast, mn); cast.classList.add('cast-fixed'); }
      else if (!lift && lifted) {
        heroSlot.appendChild(cast); cast.classList.remove('cast-fixed', 'at-hero'); cast.style.transform = ''; cast.style.visibility = ''; cast.style.clipPath = ''; cast.style.removeProperty('--ch');
        cast.removeAttribute('aria-hidden'); cast.tabIndex = 0; pfSec.style.setProperty('--pg', '1'); pfSec.classList.remove('morph-on');
      }
    }
    if (travel || morph) {
      var r = heroSlot.getBoundingClientRect(); H0 = r.height; W0 = r.width;
      cast.style.setProperty('--ch', H0 + 'px');
      cast.classList.add('at-hero');
    }
    place(); render();
  }
  var rs; window.addEventListener('resize', function () { clearTimeout(rs); rs = setTimeout(setMode, 120); });
  wide.addEventListener && wide.addEventListener('change', setMode);
  phone.addEventListener && phone.addEventListener('change', setMode);
  reduce.addEventListener && reduce.addEventListener('change', setMode);
  window.addEventListener('scroll', frame, { passive: true });

  // static layout: open the current milestone, nothing moves
  select(active, false);
  setMode();
  window.addEventListener('load', setMode);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(setMode);
})();
