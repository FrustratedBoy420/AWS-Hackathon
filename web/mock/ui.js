/* Miraaz design mock (T11) · presentation layer.
   Language choice, sidebar (collapse on laptop, drawer on mobile) with the docked testing card,
   active navigation and a light
   tilt effect. It never changes mock states itself: navigation buttons carry data-go and are wired
   by mock.js. No network, no storage beyond two local preferences. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var root = document.documentElement;
  var KEY_LANG = 'miraaz-mock-lang', KEY_SB = 'miraaz-mock-sidebar-collapsed';
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var mobile = window.matchMedia('(max-width: 899px)');
  function save(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* file:// or private mode */ } }
  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }

  /* ---------- Language: English, or Hindi in Devanagari; one language at a time ---------- */
  /* Accessible names set from script, in the language on screen. The dish name is the cook's own words. */
  var LABELS = {
    en: { collapse: 'Collapse sidebar', expand: 'Expand sidebar', open: 'Open menu', close: 'Close menu', del: 'Delete Gajar ka halwa', nav: 'Main' },
    hi: { collapse: 'साइडबार छोटा करें', expand: 'साइडबार बड़ा करें', open: 'मेन्यू खोलें', close: 'मेन्यू बंद करें', del: '“Gajar ka halwa” डिलीट करें', nav: 'मुख्य' }
  };
  function label() { return LABELS[root.getAttribute('data-ui-lang') === 'en' ? 'en' : 'hi']; }
  function applyLabels() {
    var L = label(), c = $('sb-collapse');
    c.setAttribute('aria-label', root.classList.contains('sb-collapsed') ? L.expand : L.collapse);
    $('sb-open').setAttribute('aria-label', L.open);
    $('sb-close').setAttribute('aria-label', L.close);
    $('home-delete-1').setAttribute('aria-label', L.del);
    document.querySelector('.sb-nav').setAttribute('aria-label', L.nav);
  }
  function setLang(lang) {
    if (lang !== 'en' && lang !== 'hi') { lang = 'hi'; }
    root.setAttribute('data-ui-lang', lang);
    root.setAttribute('lang', lang);
    each('[data-lang]', function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-lang') === lang)); });
    applyLabels();
    save(KEY_LANG, lang);
  }
  each('[data-lang]', function (b) {
    b.addEventListener('click', function () { setLang(b.getAttribute('data-lang')); });
  });
  setLang(load(KEY_LANG) || root.getAttribute('data-ui-lang'));

  /* ---------- Sidebar: collapse (laptop) ---------- */
  var collapseBtn = $('sb-collapse');
  function setCollapsed(c) {
    root.classList.toggle('sb-collapsed', c);
    collapseBtn.setAttribute('aria-expanded', String(!c));
    applyLabels();
    save(KEY_SB, c ? '1' : '0');
  }
  collapseBtn.addEventListener('click', function () { setCollapsed(!root.classList.contains('sb-collapsed')); });
  setCollapsed(load(KEY_SB) === '1');

  /* ---------- Sidebar: drawer (mobile) ---------- */
  var openBtn = $('sb-open'), closeBtn = $('sb-close'), backdrop = $('sb-backdrop');
  var behind = [document.querySelector('.content')];
  function setInert(on) { behind.forEach(function (el) { if (el) { el.inert = on; } }); }
  function openDrawer() {
    root.classList.add('sb-open');
    openBtn.setAttribute('aria-expanded', 'true');
    backdrop.hidden = false;
    setInert(true);
    closeBtn.focus();
  }
  function closeDrawer(returnFocus) {
    if (!root.classList.contains('sb-open')) { return; }
    root.classList.remove('sb-open');
    openBtn.setAttribute('aria-expanded', 'false');
    backdrop.hidden = true;
    setInert(false);
    if (returnFocus) { openBtn.focus(); }
  }
  openBtn.addEventListener('click', openDrawer);
  closeBtn.addEventListener('click', function () { closeDrawer(true); });
  backdrop.addEventListener('click', function () { closeDrawer(true); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && root.classList.contains('sb-open')) { e.preventDefault(); closeDrawer(true); }
  });
  mobile.addEventListener('change', function () { closeDrawer(false); });

  /* After a jump from the drawer, keep focus somewhere visible: mock.js moves it to the new
     screen heading when the screen changes; otherwise it goes back to the menu button. */
  function closeAfterJump() {
    if (!root.classList.contains('sb-open')) { return; }
    closeDrawer(false);
    if ($('sidebar').contains(document.activeElement)) { openBtn.focus(); }
  }

  /* Navigation: mock.js changes the state (data-go); here we only close the drawer and scroll */
  each('.nav-item', function (b) {
    b.addEventListener('click', function () {
      closeAfterJump();
      if (b.getAttribute('data-nav') === 'saved') {
        var h = $('home-recent-h');
        window.requestAnimationFrame(function () { h.scrollIntoView({ block: 'start', behavior: reduceMotion.matches ? 'auto' : 'smooth' }); });
      }
    });
  });

  /* Active item follows the visible screen */
  var SCREEN_NAV = { 'screen-home': 'home', 'screen-consent': 'record', 'screen-rec': 'record', 'screen-recipe': 'recipe' };
  function syncNav() {
    var current = null;
    Object.keys(SCREEN_NAV).forEach(function (id) { if (!$(id).hidden) { current = SCREEN_NAV[id]; } });
    each('.nav-item', function (b) {
      if (b.getAttribute('data-nav') === current) { b.setAttribute('aria-current', 'page'); }
      else { b.removeAttribute('aria-current'); }
    });
  }
  new MutationObserver(syncNav).observe($('main'), { subtree: true, attributes: true, attributeFilter: ['hidden'] });
  syncNav();

  /* ---------- Testing controls (S0–S9 and every edge state) ----------
     Open by default on laptop-width screens so the state list is always in view;
     closed by default on phones, where it would push the screen down. The tester's
     own choice is remembered. */
  var testing = document.querySelector('#mock-controls details');
  if (testing) {
    var savedOpen = load('miraaz-mock-testing-open');
    testing.open = savedOpen === null ? true : savedOpen === '1';
    testing.addEventListener('toggle', function () { save('miraaz-mock-testing-open', testing.open ? '1' : '0'); });
    /* On the collapsed rail the card is a single icon: pressing it expands the sidebar and opens the card */
    testing.querySelector('summary').addEventListener('click', function (e) {
      if (root.classList.contains('sb-collapsed') && !mobile.matches) {
        e.preventDefault();
        setCollapsed(false);
        testing.open = true;
      }
    });
    /* On phones, a state jump closes the drawer so the tester sees the result */
    each('#mock-controls .mock-btn', function (b) { b.addEventListener('click', closeAfterJump); });
  }

  /* ---------- Tilt: pointer devices only, never with reduced motion ---------- */
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    each('.tilt', function (el) {
      el.addEventListener('pointermove', function (e) {
        if (reduceMotion.matches) { return; }
        var r = el.getBoundingClientRect();
        var x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
        el.style.setProperty('--rx', (-y * 5).toFixed(2) + 'deg');
        el.style.setProperty('--ry', (x * 7).toFixed(2) + 'deg');
        el.style.setProperty('--mx', ((x + 0.5) * 100).toFixed(1) + '%');
        el.style.setProperty('--my', ((y + 0.5) * 100).toFixed(1) + '%');
      });
      el.addEventListener('pointerleave', function () {
        ['--rx', '--ry', '--mx', '--my'].forEach(function (p) { el.style.removeProperty(p); });
      });
    });
  }
})();
