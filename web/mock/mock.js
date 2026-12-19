/* Miraaz design mock (T11). Static: no network, no audio, no microphone. All text is static sample text. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var SCREENS = ['screen-home', 'screen-consent', 'screen-rec', 'screen-recipe'];
  var SEQ = ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9'];
  var MILK_Q = ['Doodh daalne se pehle kaise pata chala ki gajar taiyaar thi?', 'Before adding the milk, how did you know the carrots were ready?'];
  var LINES = ['', 'Aaj gajar ka halwa bana rahe hain.', 'Do chamach ghee daala.', 'Ab gajar daal ke bhuno.',
    'Jo ghee pehle daala tha, woh do nahi, dhai chamach tha.', 'Ab doodh daalo.',
    'Chamach se beech mein raasta banao, agar paani wapas na aaye, tab doodh daalo.'];
  var ELAPSED = ['00:03', '00:08', '00:15', '00:24', '00:41', '00:52', '01:12'];
  var STATUS = {
    listening: ['Sun rahe hain', 'Listening'],
    paused: ['Ruka hua · abhi nahi sun rahe', 'Paused · not listening'],
    'mic-lost': ['Mic ruk gaya. Recording 00:52 par band hui. Jo pehle suna, woh save hai.',
      'Microphone disconnected. Recording stopped at 00:52. Everything heard before that is kept.'],
    stopping: ['Band kar rahe hain · 2 baatein baaki', 'Stopping · finishing 2 phrases'],
    'stop-incomplete': ['2 baatein process nahi ho paayin.', '2 phrases could not be processed.']
  };
  var Q = {
    asked: MILK_Q,
    'ambiguous-target': ['Shuru wala ghee ya baad wala?', 'The first ghee or the later one?'],
    'ambiguous-dahi': ['Dhai chamach ghee, ya dahi?', 'Two and a half spoons of ghee, or yogurt (dahi)?']
  };
  var CHOICES = {
    'ambiguous-target': [['Shuru wala', 'The first one'], ['Baad wala', 'The later one']],
    'ambiguous-dahi': [['Dhai chamach ghee', '2½ chamach ghee'], ['Dahi', 'Dahi (yogurt)']]
  };
  var A = { // announcement text, English, from copy.md live.* and rec.* keys
    listening: 'Listening', title: 'Recipe: Gajar ka halwa', ghee: 'Added: ghee, 2 chamach',
    carrots: 'Added: carrots, bhuno', corrected: 'Changed ghee from 2 to 2 and a half chamach',
    milk: 'Added: milk, not specified', question: 'Question: ' + MILK_Q[1], cue: 'Cue added before milk',
    saved: 'Recipe saved', paused: 'Paused · not listening', pending: 'Not added yet',
    gap: 'Audio missed (00:44–00:47). Please repeat it if it mattered.', stopping: 'Stopping · finishing 2 phrases',
    incomplete: '2 phrases could not be processed.', backlog: 'Still listening · processing 2 phrases',
    denied: 'Microphone permission was not given, so nothing is being recorded. Allow the microphone in your browser, or go back.',
    mic: 'Microphone disconnected. Recording stopped at 00:52. Everything heard before that is kept.',
    skipped: "Okay, left open. We won't ask again.", deleted: 'Recipe deleted',
    unavailable: 'Voice clip unavailable', empty: 'Nothing was recorded, so nothing was saved.'
  };
  var cur = 'S0', progress = 0, timers = [], annTimer = {}, first = true;

  function later(fn, ms) { timers.push(setTimeout(fn, ms)); }
  function announce(text, alert) {
    var id = alert ? 'live-alert' : 'live-region', el = $(id);
    el.textContent = ''; // clear then set so repeats are announced
    clearTimeout(annTimer[id]);
    annTimer[id] = setTimeout(function () { el.textContent = text; }, 80);
  }
  function setBi(el, pair) {
    el.querySelector('.hi').textContent = pair[0];
    el.querySelector('.en').textContent = pair[1];
  }
  function showScreen(id) {
    var changed = $(id).hidden;
    SCREENS.forEach(function (s) { $(s).hidden = (s !== id); });
    if (changed && !first) { $(id).querySelector('h1').focus(); }
  }

  /* ---------- Home ---------- */
  function setHome(st) {
    var dlg = $('home-delete-dialog');
    showScreen('screen-home');
    $('screen-home').dataset.state = st;
    var rowGone = (st === 'empty' || st === 'deleted');
    $('home-item-1').hidden = rowGone;
    $('home-empty').hidden = !rowGone;
    $('home-notice').hidden = true;
    if (st === 'confirm-delete') {
      if (!dlg.open) { dlg.returnValue = ''; dlg.showModal(); }
      $('home-delete-no').focus();
    }
    if (st === 'deleted') { announce(A.deleted); $('home-record').focus(); }
  }

  /* ---------- Consent ---------- */
  function setConsent(st) {
    showScreen('screen-consent');
    $('screen-consent').dataset.state = st;
    $('consent-clips-yes').checked = (st === 'denied');
    $('consent-clips-text').checked = false;
    $('consent-start').disabled = (st === 'choosing');
    $('consent-error').hidden = (st !== 'denied');
    $('consent-hint').hidden = (st !== 'choosing');
    if (st === 'denied') { announce(A.denied); }
  }

  /* ---------- Question card ---------- */
  function setQ(st) {
    var c = $('question-card'), open = (st === 'asked' || st === 'ambiguous-target' || st === 'ambiguous-dahi');
    var conf = (st === 'confirm'), amb = (st === 'ambiguous-target' || st === 'ambiguous-dahi');
    c.dataset.state = st;
    c.hidden = (st === 'hidden' || st === 'answered');
    $('q-label').hidden = !(open || conf);
    $('q-text').hidden = !open;
    $('q-hint').hidden = !open;
    $('q-skip').hidden = !open;
    ['q-quote', 'q-attach-prompt', 'q-confirm', 'q-attach-skip'].forEach(function (id) { $(id).hidden = !conf; });
    $('q-note').hidden = (st !== 'skipped');
    $('q-choice-a').hidden = !amb;
    $('q-choice-b').hidden = !amb;
    if (open) { setBi($('q-text'), Q[st]); }
    if (amb) { setBi($('q-choice-a'), CHOICES[st][0]); setBi($('q-choice-b'), CHOICES[st][1]); }
  }

  /* ---------- Recording ---------- */
  function renderCard(p, line) {
    $('rec-opening').hidden = (p >= 1);
    $('rec-latest').hidden = (p < 1);
    $('latest-text').textContent = LINES[line === undefined ? p : line];
    $('card-title').hidden = (p < 1);
    $('card-step-1').hidden = (p < 2);
    $('card-qty-n').textContent = (p >= 4) ? '2½' : '2';
    $('card-badge-1').hidden = (p < 4);
    $('card-step-2').hidden = (p < 3);
    $('card-unch-2').hidden = (p < 4);
    $('card-step-3').hidden = (p < 5);
    $('card-cue-3').hidden = (p < 6);
    $('elapsed-val').textContent = ELAPSED[Math.min(p, 6)];
  }
  function setRec(p, st, q, say, line) {
    progress = p;
    showScreen('screen-rec');
    var s = $('screen-rec'), key = (st === 'paused' || st === 'mic-lost' || st === 'stopping' || st === 'stop-incomplete') ? st : 'listening';
    s.dataset.state = st;
    s.classList.toggle('listening', key === 'listening');
    renderCard(p, line);
    setBi($('rec-status'), STATUS[key]);
    $('rec-backlog').hidden = (st !== 'catching-up');
    if (st === 'catching-up') { setBi($('rec-backlog'), ['Sun rahe hain · 2 baatein samajh rahe hain', 'Still listening · processing 2 phrases']); }
    $('pending-u5').hidden = (st !== 'agent-pending');
    $('gap-1').hidden = (st !== 'gap');
    var pauseBtn = $('rec-pause'), isPaused = (st === 'paused');
    setBi(pauseBtn, isPaused ? ['Phir se suno', 'Resume'] : ['Roko', 'Pause']);
    pauseBtn.disabled = (st === 'mic-lost' || st === 'stopping' || st === 'stop-incomplete');
    $('rec-stop').disabled = (st === 'stopping' || st === 'stop-incomplete');
    $('rec-save-wrap').hidden = (st !== 'stop-incomplete');
    setQ(q || 'hidden');
    if (say) { announce(say, st === 'mic-lost'); }
  }

  /* ---------- Recipe ---------- */
  function setRecipe(st, say) {
    showScreen('screen-recipe');
    $('screen-recipe').dataset.state = st;
    var play = $('cue-play'), tag = $('cue-state');
    play.hidden = (st === 'cue-text-only' || st === 'cue-unavailable');
    tag.hidden = !(st === 'cue-text-only' || st === 'cue-unavailable' || st === 'cue-playing');
    tag.textContent = st === 'cue-text-only' ? 'Saved as text only' : st === 'cue-unavailable' ? A.unavailable : 'Playing (mock)';
    $('cue-mock').hidden = (st !== 'cue-playing');
    $('cue-confirm-tag').hidden = (st !== 'incomplete');
    $('recipe-incomplete-tag').hidden = (st !== 'incomplete');
    $('open-skipped').hidden = (st !== 'incomplete');
    $('open-cue').hidden = (st !== 'incomplete');
    if (st === 'cue-unavailable') { announce(A.unavailable); }
    else if (st === 'cue-playing') { announce('Playing (mock)'); }
    else if (say) { announce(say); }
  }

  /* ---------- State machine: state name -> setup function ---------- */
  var STATES = {
    S0: function () { setHome('list'); },
    S1: function () { setConsent('choosing'); },
    S2: function () { setRec(0, 'listening', 'hidden', A.listening); },
    S3: function () { setRec(1, 'listening', 'hidden', A.title); },
    S4: function () { setRec(2, 'listening', 'hidden', A.ghee); },
    S5: function () { setRec(3, 'listening', 'hidden', A.carrots); },
    S6: function () { setRec(4, 'listening', 'hidden', A.corrected); },
    S7: function () {
      setRec(5, 'listening', 'asked', A.milk);
      later(function () { announce(A.question); }, 1800);
    },
    S8: function () { setRec(6, 'listening', 'answered', A.cue); },
    S9: function () { setRecipe('ready', A.saved); },
    'home-empty': function () { setHome('empty'); },
    'home-delete': function () { setHome('confirm-delete'); },
    'consent-denied': function () { setConsent('denied'); },
    'rec-paused': function () { setRec(4, 'paused', 'hidden', A.paused); },
    'rec-catching-up': function () { setRec(4, 'catching-up', 'hidden', A.backlog); },
    'rec-agent-pending': function () { setRec(4, 'agent-pending', 'hidden', A.pending, 5); },
    'rec-gap': function () { setRec(4, 'gap', 'hidden', A.gap); },
    'rec-mic-lost': function () { setRec(5, 'mic-lost', 'hidden', A.mic); },
    'rec-stopping': function () { setRec(6, 'stopping', 'hidden', A.stopping); },
    'rec-stop-incomplete': function () { setRec(5, 'stop-incomplete', 'hidden', A.incomplete); },
    'q-confirm': function () { setRec(5, 'listening', 'confirm', 'Attach this to milk?'); },
    'q-ambiguous-target': function () { setRec(3, 'listening', 'ambiguous-target', 'Question: ' + Q['ambiguous-target'][1], 4); },
    'q-ambiguous-dahi': function () { setRec(3, 'listening', 'ambiguous-dahi', 'Question: ' + Q['ambiguous-dahi'][1], 4); },
    'recipe-clips': function () { setRecipe('ready'); },
    'recipe-text-only': function () { setRecipe('cue-text-only'); },
    'recipe-unavailable': function () { setRecipe('cue-unavailable'); },
    'recipe-incomplete': function () { setRecipe('incomplete'); }
  };

  function go(name) {
    if (!STATES[name]) { name = 'S0'; }
    var dlg = $('home-delete-dialog');
    timers.forEach(clearTimeout); timers = [];
    if (dlg.open) { $('screen-home').dataset.state = 'list'; dlg.close(); }
    cur = name;
    STATES[name]();
    $('mock-current').textContent = 'Current: ' + name;
    first = false;
    // Deep link as #state=<name>. A bare #<name> could match an element id (e.g. q-confirm) and move focus there.
    try { if (location.hash !== '#state=' + name) { history.replaceState(null, '', '#state=' + name); } } catch (e) { /* file:// may block; ignore */ }
  }
  function step(d) {
    var i = SEQ.indexOf(cur);
    go(SEQ[Math.max(0, Math.min(SEQ.length - 1, (i < 0 ? 0 : i + d)))]);
  }
  function on(id, fn) { $(id).addEventListener('click', fn); }

  /* ---------- Wire up ---------- */
  Array.prototype.forEach.call(document.querySelectorAll('[data-go]'), function (b) {
    b.addEventListener('click', function () { go(b.getAttribute('data-go')); });
  });
  on('mock-next', function () { step(1); });
  on('mock-prev', function () { step(-1); });

  on('home-record', function () { go('S1'); });
  on('home-row-1', function () { go('S9'); });
  on('home-delete-1', function () { go('home-delete'); });
  // Decide in the click handlers, not in the async 'close' event, so Yes/Keep never depend on
  // a stale returnValue or on event timing. Escape fires 'cancel' and is treated as Keep.
  function keepRecipe() {
    var dlg = $('home-delete-dialog');
    if (dlg.open) { dlg.close(); }
    setHome('list');
    $('home-delete-1').focus();
  }
  on('home-delete-no', keepRecipe);
  on('home-delete-yes', function () {
    var dlg = $('home-delete-dialog');
    if (dlg.open) { dlg.close(); }
    setHome('deleted');
  });
  $('home-delete-dialog').addEventListener('cancel', function (e) { e.preventDefault(); keepRecipe(); });

  Array.prototype.forEach.call(document.querySelectorAll('input[name="clips"]'), function (r) {
    r.addEventListener('change', function () {
      $('consent-start').disabled = false;
      $('consent-hint').hidden = true;
      if ($('screen-consent').dataset.state === 'choosing') { $('screen-consent').dataset.state = 'ready'; }
    });
  });
  on('consent-start', function () { go('S2'); });
  on('consent-cancel', function () { go('S0'); });

  on('rec-pause', function () {
    if ($('screen-rec').dataset.state === 'paused') { setRec(progress, 'listening', 'hidden', A.listening); }
    else { setRec(progress, 'paused', 'hidden', A.paused); }
  });
  on('rec-stop', function () {
    if (progress === 0) { go('home-empty'); $('home-notice').hidden = false; announce(A.empty); return; }
    go('rec-stopping');
    $('rec-h1').focus();
    later(function () { go('S9'); }, 1800);
  });
  on('rec-save-incomplete', function () { go('recipe-incomplete'); });

  on('q-skip', function () { setQ('skipped'); announce(A.skipped); $('q-note').focus(); });
  on('q-attach-skip', function () { setQ('skipped'); announce(A.skipped); $('q-note').focus(); });
  on('q-confirm', function () { progress = 6; renderCard(6); setQ('answered'); announce(A.cue); $('card-h').focus(); });
  ['q-choice-a', 'q-choice-b'].forEach(function (id) {
    on(id, function () { setQ('answered'); announce('Answer noted (mock: no change applied)'); $('card-h').focus(); }); // mock: no change is applied to the card
  });

  on('recipe-back', function () { go('S0'); });
  on('cue-play', function () { setRecipe('cue-playing'); }); // never plays audio

  go((location.hash.match(/^#state=([\w-]+)$/) || [])[1] || 'S0');
})();
