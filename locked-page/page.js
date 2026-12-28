'use strict';
(function () {
  const $ = (id) => document.getElementById(id);
  const BIG = 300000;      // pastes longer than this stay in memory instead of the text box
  const SHOW = 200000;     // most characters drawn in a result box
  const full = {};         // complete result text for the copy buttons
  const held = {};         // big input text, by input box id
  let jobId = 0;
  const latest = {};

  const worker = new Worker(URL.createObjectURL(new Blob([WORKER_SOURCE], { type: 'text/javascript' })));
  const size = (n) => n >= 1e6 ? (n / 1e6).toFixed(1) + ' MB' : Math.max(1, Math.round(n / 1000)) + ' KB';

  let toastTimer;
  function toast(msg) {
    $('toast').textContent = msg;
    $('toast').classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => $('toast').classList.remove('show'), 2200);
  }

  function show(id, text) {
    full[id] = text;
    const cut = text.length > SHOW;
    $(id).value = cut ? text.slice(0, SHOW) : text;
    $(id + 'Note').hidden = !cut;
    if (cut) $(id + 'Note').textContent = 'Showing the first ' + size(SHOW) + ' of ' + size(text.length) + '. Copy gives you all of it.';
  }

  function status(tool, text, tone) {
    const el = $(tool + 'Status');
    el.textContent = text;
    el.className = 'status' + (tone ? ' ' + tone : '');
  }

  function clearResults(tool) {
    (tool === 'jwt' ? ['jwtHeader', 'jwtPayload'] : ['jsonOutput']).forEach((id) => show(id, ''));
    if (tool === 'jwt') $('jwtTimes').textContent = '';
  }

  function run(tool) {
    const input = tool + 'Input';
    const text = held[input] || $(input).value;
    latest[tool] = ++jobId;
    if (!text.trim()) { clearResults(tool); status(tool, 'Ready'); return; }
    status(tool, 'Working…');
    worker.postMessage({ id: jobId, tool, mode: $('jsonMode').value, text });
  }

  worker.onmessage = (e) => {
    const { id, tool, ok, result, error } = e.data;
    if (latest[tool] !== id) return;
    if (!ok) { clearResults(tool); status(tool, error, 'bad'); return; }
    if (tool === 'json') { show('jsonOutput', result); status(tool, 'Valid JSON', 'good'); return; }
    show('jwtHeader', result.header);
    show('jwtPayload', result.payload);
    const names = { iat: 'Issued', nbf: 'Not valid before', exp: 'Expires' };
    $('jwtTimes').textContent = Object.keys(result.times).map((k) => {
      const d = new Date(result.times[k]);
      return names[k] + ': ' + (isNaN(d) ? 'not a valid date' : d.toLocaleString());
    }).join('  ·  ');
    if (!('exp' in result.times)) status(tool, 'Decoded, no expiry set');
    else if (result.times.exp < Date.now()) status(tool, 'Expired', 'bad');
    else status(tool, 'Not expired', 'good');
  };

  function hold(tool, text) {
    const input = tool + 'Input';
    if (text.length <= BIG) { release(tool); $(input).value = text; }
    else {
      held[input] = text;
      $(input).value = '';
      $(input + 'Note').hidden = false;
      $(input + 'Note').textContent = size(text.length) + ' loaded and kept in memory. It is not drawn in the box, so the page stays quick.';
    }
    run(tool);
  }
  function release(tool) {
    delete held[tool + 'Input'];
    $(tool + 'InputNote').hidden = true;
  }

  const timers = {};
  ['jwt', 'json'].forEach((tool) => {
    const box = $(tool + 'Input');
    box.addEventListener('paste', (e) => {
      const text = e.clipboardData.getData('text');
      if (text.length > BIG) { e.preventDefault(); hold(tool, text); }
    });
    box.addEventListener('input', () => {
      release(tool);
      clearTimeout(timers[tool]);
      timers[tool] = setTimeout(() => run(tool), 120);
    });
    const open = async (file) => { if (file) hold(tool, await file.text()); };
    $(tool + 'File').addEventListener('change', (e) => { open(e.target.files[0]); e.target.value = ''; });
    $(tool + 'Open').addEventListener('click', () => $(tool + 'File').click());
    box.addEventListener('dragover', (e) => { e.preventDefault(); box.classList.add('drag-over'); });
    box.addEventListener('dragleave', () => box.classList.remove('drag-over'));
    box.addEventListener('drop', (e) => {
      box.classList.remove('drag-over');
      if (e.dataTransfer.files.length) { e.preventDefault(); open(e.dataTransfer.files[0]); }
    });
    $(tool + 'Clear').addEventListener('click', () => { clearTimeout(timers[tool]); release(tool); box.value = ''; run(tool); box.focus(); });
  });
  // A file dropped beside the box must not make the browser open it.
  ['dragover', 'drop'].forEach((t) => window.addEventListener(t, (e) => e.preventDefault()));

  $('jsonMode').addEventListener('change', () => run('json'));
  $('jwtSample').addEventListener('click', () => {
    const enc = (o) => btoa(JSON.stringify(o)).replace(/=/g, '').replace(/\+/g, '-').replace(/\//g, '_');
    const now = Math.floor(Date.now() / 1000);
    hold('jwt', enc({ alg: 'HS256', typ: 'JWT' }) + '.' + enc({ sub: '1234567890', name: 'Alex Morgan', role: 'engineer', iat: now, exp: now + 3600 }) + '.sample_signature');
  });
  $('jsonSample').addEventListener('click', () => {
    hold('json', '{"id":42,"name":"Alex Morgan","email":"alex@example.com","active":true,"tags":["admin","beta"],"plan":{"tier":"pro","seats":5}}');
  });

  document.querySelectorAll('[data-copy]').forEach((btn) => btn.addEventListener('click', async () => {
    const text = full[btn.dataset.copy];
    if (!text) { toast('Nothing to copy yet'); return; }
    try { await navigator.clipboard.writeText(text); toast('Copied'); }
    catch (e) { toast('Your browser blocked copying'); }
  }));

  const tabs = Array.from(document.querySelectorAll('[role=tab]'));
  function pick(tab, focus) {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      $(t.getAttribute('aria-controls')).hidden = !on;
    });
    if (focus) tab.focus();
  }
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => pick(t));
    t.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); pick(tabs[(i + 1) % tabs.length], true); }
    });
  });

  // Reads the light/dark choice made on other DevArmory pages. This page never writes to storage.
  const body = document.body;
  const label = () => { $('theme').textContent = body.classList.contains('light-mode') ? '🌙 Dark' : '☀️ Light'; };
  try { if (localStorage.getItem('da_theme_mode') === 'light') body.classList.add('light-mode'); } catch (e) { /* storage off */ }
  label();
  $('theme').addEventListener('click', () => { body.classList.toggle('light-mode'); label(); });

  // Tries to connect out, then reports only what the browser itself says it blocked.
  $('lockTest').addEventListener('click', async () => {
    const blocked = new Set();
    const url = 'https://devarmory.org/lock-test/';
    const seen = (e) => blocked.add(e.blockedURI);
    document.addEventListener('securitypolicyviolation', seen);
    const tries = {
      'Fetch request': [url + 'fetch', (u) => { fetch(u).catch(() => {}); }],
      'XHR request': [url + 'xhr', (u) => { const x = new XMLHttpRequest(); x.open('GET', u); x.send(); }],
      'Image request': [url + 'image', (u) => { new Image().src = u; }],
      'WebSocket': ['wss://devarmory.org/lock-test/ws', (u) => { new WebSocket(u); }]
    };
    for (const k in tries) { try { tries[k][1](tries[k][0]); } catch (e) { /* some browsers throw when blocked */ } }
    await new Promise((r) => setTimeout(r, 600));
    document.removeEventListener('securitypolicyviolation', seen);
    const list = $('lockResults');
    list.textContent = '';
    for (const k in tries) {
      const ok = blocked.has(tries[k][0]);
      const li = document.createElement('li');
      li.className = ok ? 'good' : 'bad';
      li.textContent = k + ': ' + (ok ? 'blocked by your browser' : 'no block reported');
      list.append(li);
    }
  });
})();
