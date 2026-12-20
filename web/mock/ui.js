/* Miraaz design mock (T11) · presentation layer.
   Language and light/dark theme (top bar), sidebar (collapse on laptop, drawer on mobile) with the
   docked testing card, and active navigation. It never changes mock states itself: navigation
   buttons carry data-go and are wired by mock.js. No network; local preferences only. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var root = document.documentElement;
  var KEY_LANG = 'miraaz-mock-lang', KEY_SB = 'miraaz-mock-sidebar-collapsed', KEY_THEME = 'miraaz-mock-theme';
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var mobile = window.matchMedia('(max-width: 899px)');
  function save(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* file:// or private mode */ } }
  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }

  /* ---------- Language: English, or Hindi in Devanagari; one language at a time ---------- */
  /* Accessible names and the page title, set from script in the language on screen */
  var LABELS = {
    en: { collapse: 'Collapse sidebar', expand: 'Expand sidebar', open: 'Open menu', close: 'Close menu', del: 'Delete Carrot halwa', nav: 'Main', lang: 'Language', dark: 'Dark theme',
      brand: 'Miraaz', testing: 'Testing controls (design mock only)', states: 'Mock state controls', title: 'Miraaz design mock' },
    hi: { collapse: 'किनारे का मेन्यू छोटा करें', expand: 'किनारे का मेन्यू बड़ा करें', open: 'मेन्यू खोलें', close: 'मेन्यू बंद करें', del: '“गाजर का हलवा” मिटाएँ', nav: 'मुख्य', lang: 'भाषा', dark: 'गहरी थीम',
      brand: 'मिराज़', testing: 'जाँच के बटन (सिर्फ़ डिज़ाइन नमूना)', states: 'नमूने की स्थितियाँ', title: 'मिराज़ · डिज़ाइन का नमूना' }
  };
  function label() { return LABELS[root.getAttribute('data-ui-lang') === 'en' ? 'en' : 'hi']; }
  function applyLabels() {
    var L = label(), c = $('sb-collapse');
    c.setAttribute('aria-label', root.classList.contains('sb-collapsed') ? L.expand : L.collapse);
    $('sb-open').setAttribute('aria-label', L.open);
    $('sb-close').setAttribute('aria-label', L.close);
    $('home-delete-1').setAttribute('aria-label', L.del);
    document.querySelector('.sb-nav').setAttribute('aria-label', L.nav);
    $('lang-switch').setAttribute('aria-label', L.lang);
    $('theme-toggle').setAttribute('aria-label', L.dark);
    $('theme-toggle').setAttribute('title', L.dark);
    $('sidebar').setAttribute('aria-label', L.brand);
    $('mock-controls').setAttribute('aria-label', L.testing);
    $('mock-nav').setAttribute('aria-label', L.states);
    document.title = L.title;
  }
  /* A short cross-fade when the language changes (not on first load, never with reduced motion) */
  var swapTimer = null;
  function swapFade() {
    if (reduceMotion.matches) { return; }
    root.classList.remove('lang-swap');
    void root.offsetWidth;
    root.classList.add('lang-swap');
    window.clearTimeout(swapTimer);
    swapTimer = window.setTimeout(function () { root.classList.remove('lang-swap'); }, 400);
  }
  function setLang(lang, animate) {
    if (lang !== 'en' && lang !== 'hi') { lang = 'hi'; }
    if (animate && root.getAttribute('data-ui-lang') !== lang) { swapFade(); }
    root.setAttribute('data-ui-lang', lang);
    root.setAttribute('lang', lang);
    each('[data-lang]', function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-lang') === lang)); });
    applyLabels();
    save(KEY_LANG, lang);
  }
  each('[data-lang]', function (b) {
    b.addEventListener('click', function () { setLang(b.getAttribute('data-lang'), true); });
  });
  setLang(load(KEY_LANG) || root.getAttribute('data-ui-lang'));

  /* ---------- Theme: light or dark; follows the system until the person chooses ----------
     The inline script in <head> sets data-theme before first paint; this keeps it in sync. */
  var darkQuery = window.matchMedia('(prefers-color-scheme: dark)');
  var themeBtn = $('theme-toggle'), themeTimer = null;
  function setTheme(theme, animate) {
    if (theme !== 'dark') { theme = 'light'; }
    if (animate && !reduceMotion.matches) {
      root.classList.add('theming');
      window.clearTimeout(themeTimer);
      themeTimer = window.setTimeout(function () { root.classList.remove('theming'); }, 450);
    }
    root.setAttribute('data-theme', theme);
    themeBtn.setAttribute('aria-pressed', String(theme === 'dark'));
  }
  function savedTheme() { var t = load(KEY_THEME); return t === 'light' || t === 'dark' ? t : null; }
  themeBtn.addEventListener('click', function () {
    var next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
    setTheme(next, true);
    save(KEY_THEME, next);
  });
  darkQuery.addEventListener('change', function (e) { if (!savedTheme()) { setTheme(e.matches ? 'dark' : 'light', true); } });
  setTheme(savedTheme() || (darkQuery.matches ? 'dark' : 'light'), false);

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
})();
