/* Progressive enhancement only: every page reads and navigates without this file. */
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var root = document.documentElement;
  var store = { get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };

  // Theme toggle (light by default, remembered)
  var tbtn = $('.theme');
  function paintTheme() {
    var dark = root.getAttribute('data-theme') === 'dark';
    tbtn.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    var m = $('meta[name="theme-color"]'); if (m) m.setAttribute('content', dark ? '#121212' : '#ffffff');
  }
  if (tbtn) {
    paintTheme();
    tbtn.addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next); store.set('ss-theme', next); paintTheme();
    });
  }

  // Project selector: all marks on the home screen (wide), collapsed to the current mark elsewhere; hover, focus or tap expands
  var brand = $('.brand');
  if (brand) {
    var wide = window.matchMedia('(min-width: 760px)'), isHome = brand.classList.contains('is-home');
    var curMk = $('.mk[data-cur]', brand);
    var setOpen = function (o) { brand.classList.toggle('open', o); if (curMk) curMk.setAttribute('aria-expanded', o); };
    var apply = function () { brand.classList.toggle('collapsed', !(isHome && wide.matches)); if (!brand.classList.contains('collapsed')) setOpen(false); };
    apply();
    if (wide.addEventListener) wide.addEventListener('change', apply);
    // Hover expands for mouse pointers only: touch taps also fire hover events, which would open it before the click
    brand.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && brand.classList.contains('collapsed')) setOpen(true); });
    brand.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') setOpen(false); });
    brand.addEventListener('focusin', function () { if (brand.classList.contains('collapsed')) setOpen(true); });
    brand.addEventListener('focusout', function (e) { if (!brand.contains(e.relatedTarget)) setOpen(false); });
    if (curMk) curMk.addEventListener('click', function (e) {
      if (brand.classList.contains('collapsed') && !brand.classList.contains('open')) { e.preventDefault(); setOpen(true); }
    });
    document.addEventListener('click', function (e) { if (!e.target.closest('.brand')) setOpen(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setOpen(false); });
  }

  // Explored areas: a dot on each visited page, and one quiet note when the four content pages are done
  var page = document.body.getAttribute('data-page');
  var seen = [];
  try { seen = JSON.parse(store.get('ss-seen2') || '[]'); } catch (e) { seen = []; }
  if (page && page !== 'home' && seen.indexOf(page) < 0) { seen.push(page); store.set('ss-seen2', JSON.stringify(seen)); }
  var mark = function (el) {
    el.setAttribute('data-seen', '');
    if (el.classList.contains('mk')) { el.setAttribute('aria-label', el.getAttribute('aria-label') + ' (explored)'); return; }
    var s = document.createElement('span'); s.className = 'sr-only'; s.textContent = ' (explored)'; el.appendChild(s);
  };
  $$('.subnav a[data-page]').forEach(function (a) { if (a.dataset.page !== 'contact' && seen.indexOf(a.dataset.page) > -1) mark(a); });
  // The About section lives on the home page: count it as visited once it comes into view
  if (page === 'home' && 'IntersectionObserver' in window) {
    var ab = $('#about');
    if (ab) new IntersectionObserver(function (es, o) { es.forEach(function (en) { if (en.isIntersecting) { if (seen.indexOf('about') < 0) { seen.push('about'); store.set('ss-seen2', JSON.stringify(seen)); } o.disconnect(); } }); }, { threshold: 0.2 }).observe(ab);
  }
  var anyProject = seen.some(function (k) { return k.indexOf('project-') === 0; });
  $$('.brand .mk[data-key^="project-"]').forEach(function (m) { if (seen.indexOf(m.dataset.key) > -1) mark(m); });
  var aboutDone = ['about', 'journey', 'capabilities'].every(function (k) { return seen.indexOf(k) > -1; });
  $$('.primary a[data-group]').forEach(function (a) {
    if (a.dataset.group === 'about' ? aboutDone : anyProject) mark(a);
  });
  var done = ['about', 'journey', 'capabilities'].every(function (k) { return seen.indexOf(k) > -1; }) && anyProject;
  var toast = $('.toast');
  if (toast && done && page !== 'contact' && !store.get('ss-done2')) {
    store.set('ss-done2', '1');
    setTimeout(function () { toast.hidden = false; setTimeout(function () { toast.hidden = true; }, 9000); }, 1200);
  }

  // Sub-nav: highlight the section in view, track page progress, keep the active item visible
  var sub = $('.subnav');
  if (sub) {
    var links = $$('a', sub), bar = $('.subnav-bar span', sub);
    var anchored = links.filter(function (a) { return a.getAttribute('href').charAt(0) === '#'; });
    var secs = anchored.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); }).filter(Boolean);
    var tick = false;
    var update = function () {
      tick = false;
      var y = window.scrollY + window.innerHeight * 0.4, cur = 0;
      secs.forEach(function (s, i) { if (s.getBoundingClientRect().top + window.scrollY <= y) cur = i; });
      anchored.forEach(function (a, i) {
        var on = i === cur;
        a.classList.toggle('on', on);
        if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
      });
      sub.classList.toggle('on-lime', !!(anchored[cur] && anchored[cur].getAttribute('href') === '#work'));
      var fc = document.querySelector('.fcta'); if (fc) fc.classList.toggle('on-lime', !!(anchored[cur] && anchored[cur].getAttribute('href') === '#work'));
      if (page === 'home') sub.classList.toggle('show', window.scrollY > window.innerHeight * 0.55);
      var h = root, max = h.scrollHeight - h.clientHeight;
      if (bar) sub.style.setProperty('--p', max > 0 ? Math.min(1, window.scrollY / max).toFixed(3) : 0);
      var act = anchored.length ? anchored[cur] : $('a[aria-current="page"]', sub), ul = $('ul', sub);
      if (act && ul && ul.scrollWidth > ul.clientWidth) ul.scrollLeft = act.offsetLeft - ul.clientWidth / 2 + act.offsetWidth / 2;
    };
    window.addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(update); } }, { passive: true });
    window.addEventListener('resize', update);
    update();
  }

  // Phones, home: once the footer is in view, the bottom bar slides down and the floating buttons slide right
  var ft = $('.ft');
  if (ft && page === 'home' && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { root.classList.toggle('at-end', es[0].isIntersecting); }).observe(ft);
  }

  // Soft reveal
  var rv = $$('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -6% 0px' });
    rv.forEach(function (el) { io.observe(el); });
  } else { rv.forEach(function (el) { el.classList.add('in'); }); }
})();
