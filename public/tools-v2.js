/**
 * DevArmory v2.0 — Hub, Collapsible Menu, Dark/Light Mode & 8 New Client-Side Tools
 * 100% Client-Side • Zero Server Uploads
 */
(function () {
  'use strict';

  function escHtml(s) {
    return String(s ?? '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function copyText(text, label) {
    if (!text) return;
    navigator.clipboard.writeText(text).then(function () {
      const toast = document.getElementById('toast');
      const msg = document.getElementById('toastMsg');
      if (msg) msg.textContent = label || 'Copied to clipboard!';
      if (toast) {
        toast.classList.add('show');
        clearTimeout(window.__daV2Toast);
        window.__daV2Toast = setTimeout(() => toast.classList.remove('show'), 2200);
      }
    }).catch(() => {});
  }

  // 1. Dark / Light Mode Switch
  function initThemeToggle() {
    const btn = document.getElementById('daThemeToggleBtn');
    const saved = localStorage.getItem('da_theme_mode');
    if (saved === 'light') {
      document.body.classList.add('light-mode');
      if (btn) btn.innerHTML = '<span>🌙 Dark</span>';
    }
    if (btn) {
      btn.addEventListener('click', function () {
        const isLight = document.body.classList.toggle('light-mode');
        localStorage.setItem('da_theme_mode', isLight ? 'light' : 'dark');
        btn.innerHTML = isLight ? '<span>🌙 Dark</span>' : '<span>☀️ Light</span>';
      });
    }
  }

  // 2. Collapsible Sidebar Category Accordions
  function initCollapsibleSidebar() {
    document.querySelectorAll('.sidebar-nav .nav-group-title').forEach(function (header) {
      if (header.parentElement && header.parentElement.id === 'pinnedSection') return;
      header.classList.add('collapsible-group-header');
      header.addEventListener('click', function () {
        header.parentElement.classList.toggle('collapsed');
      });
    });
  }

  // 3. Home Hub Directory (Searchable Category Grid)
  const HUB_TOOLS = [
    { id: 'json', name: 'JSON Formatter', cat: 'Code & Data', desc: 'Format, validate, minify & inspect JSON payloads locally.' },
    { id: 'diff', name: 'Code & Text Diff', cat: 'Code & Data', desc: 'Side-by-side visual diff comparison with shareable links.' },
    { id: 'curl', name: 'cURL to Code', cat: 'Web & API', desc: 'Convert cURL commands to Fetch, Python, Go & Axios.' },
    { id: 'sql', name: 'SQL Formatter', cat: 'Code & Data', desc: 'Beautify SQL queries across Postgres, MySQL & SQLite.' },
    { id: 'markdown', name: 'Markdown Studio', cat: 'Code & Data', desc: 'Live split Markdown editor & visual table builder.' },
    { id: 'base64', name: 'Base64 & URL', cat: 'Web & API', desc: 'Encode and decode Base64 strings & URL components.' },
    { id: 'ts', name: 'JSON to TypeScript', cat: 'Code & Data', desc: 'Generate strict TypeScript interfaces & types from JSON.' },
    { id: 'zod', name: 'JSON to Zod Schema', cat: 'Code & Data', desc: 'Generate strict Zod (z.object) runtime validation schemas from JSON.', isNew: true },
    { id: 'go', name: 'JSON to Go Struct', cat: 'Code & Data', desc: 'Generate idiomatic Go structs with json tags from JSON payloads.', isNew: true },
    { id: 'pydantic', name: 'JSON to Python Pydantic', cat: 'Code & Data', desc: 'Generate Python Pydantic BaseModel classes from JSON locally.', isNew: true },
    { id: 'jsonsql', name: 'JSON to SQL Table', cat: 'Code & Data', desc: 'Infer SQL CREATE TABLE schemas from JSON objects or arrays.', isNew: true },
    { id: 'yaml', name: 'YAML to JSON', cat: 'Code & Data', desc: 'Convert YAML configs (Kubernetes, GitHub Actions, Docker) to JSON locally.', isNew: true },
    { id: 'csv', name: 'JSON ↔ CSV / YAML', cat: 'Code & Data', desc: 'Convert between JSON, CSV spreadsheets & YAML configs.' },
    { id: 'urlparse', name: 'URL Parser & Builder', cat: 'Web & API', desc: 'Inspect and live-edit protocol, host, path & query params.', isNew: true },
    { id: 'httpstatus', name: 'HTTP Status Codes', cat: 'Web & API', desc: 'Searchable 1xx–5xx HTTP reference with causes & fixes.', isNew: true },
    { id: 'cidr', name: 'CIDR / Subnet Calc', cat: 'DevOps & Network', desc: 'IPv4 subnet mask, network, broadcast & usable host range.', isNew: true },
    { id: 'chmod', name: 'Linux chmod Calc', cat: 'DevOps & Network', desc: 'Interactive rwx permission matrix ↔ octal 755 / 644.', isNew: true },
    { id: 'cssgen', name: 'CSS Gradient & Shadow', cat: 'Design & CSS', desc: 'Visual box-shadow, gradient & glassmorphism generator.', isNew: true },
    { id: 'textcase', name: 'Text Case & Dedupe', cat: 'Code & Data', desc: 'camelCase, snake_case, kebab-case, slugify & line dedupe.', isNew: true },
    { id: 'numbase', name: 'Number Base & ASCII', cat: 'DevOps & Network', desc: 'Convert Binary, Octal, Decimal, Hex & ASCII text live.', isNew: true },
    { id: 'cheatsheets', name: 'Dev Cheatsheets', cat: 'Cheatsheets', desc: 'Copy-ready Docker, Linux, SQL & Regex quick references.', isNew: true },
    { id: 'colors', name: 'Color & Contrast', cat: 'Design & CSS', desc: 'WCAG AA/AAA contrast checker & color palette studio.' },
    { id: 'epoch', name: 'Unix Timestamp', cat: 'Code & Data', desc: 'Convert Epoch seconds/ms to ISO-8601 & local time.' },
    { id: 'cron', name: 'Cron Explainer', cat: 'DevOps & Network', desc: 'Translate 5-field cron schedules into plain English.' },
    { id: 'img', name: 'Image Compressor', cat: 'Design & CSS', desc: 'Compress PNG/JPG/WebP images locally in your browser.' },
    { id: 'jwt', name: 'JWT Inspector', cat: 'Security & Crypto', desc: 'Decode JWT headers, claims & expiration locally.' },
    { id: 'hash', name: 'UUID & Hash Gen', cat: 'Security & Crypto', desc: 'Generate UUIDv4 and SHA-256 / SHA-512 hashes.' },
    { id: 'qr', name: 'QR & Wi-Fi Code', cat: 'Security & Crypto', desc: 'Generate vector SVG/PNG QR codes & Wi-Fi cards.' },
    { id: 'pass', name: 'Password & API Key', cat: 'Security & Crypto', desc: 'Cryptographically secure passwords & bearer tokens.' },
    { id: 'regex', name: 'RegEx Sandbox', cat: 'Code & Data', desc: 'Live regular expression matcher with group highlights.' },
    { id: 'git', name: 'Git Cheat Sheet', cat: 'Cheatsheets', desc: 'Essential Git branching, rebase & recovery commands.' }
  ];

  function initHomeHub() {
    const grid = document.getElementById('hubToolsGrid');
    const search = document.getElementById('hubSearchInput');
    const catRow = document.getElementById('hubCatPills');
    const sortSelect = document.getElementById('hubSortSelect');
    const countLabel = document.getElementById('hubCountLabel');
    if (!grid) return;

    const ALL_TOOLS = (Array.isArray(window.DEVARMORY_ALL_TOOLS) && window.DEVARMORY_ALL_TOOLS.length)
      ? window.DEVARMORY_ALL_TOOLS
      : HUB_TOOLS;

    let activeCat = 'All';
    const cats = ['All', 'New', 'Formatters & Validators', 'Converters & Codegen', 'Encoders & Security', 'Text & Diff', 'Web, API & DevOps', 'CSS, Color & Media', 'Cheatsheets & Refs'];
    const catOrder = new Map(cats.slice(2).map((c, i) => [c, i]));

    const TOOL_SLUGS = {
      hub: '/', json: '/json-formatter/', diff: '/diff-checker/', curl: '/curl-to-code/',
      sql: '/sql-formatter/', markdown: '/markdown-studio/', base64: '/base64-encoder/',
      ts: '/json-to-typescript/', zod: '/json-to-zod/', go: '/json-to-go/', pydantic: '/json-to-pydantic/', jsonsql: '/json-to-sql/', yaml: '/yaml-to-json/', csv: '/json-csv-converter/', textcase: '/text-case-converter/',
      cssgen: '/css-generator/', numbase: '/number-base-converter/', mock: '/mock-data-generator/',
      colors: '/color-contrast-checker/', epoch: '/epoch-converter/', cron: '/cron-explainer/',
      img: '/image-compressor/', jwt: '/jwt-inspector/', hash: '/uuid-hash-generator/',
      qr: '/qr-code-generator/', pass: '/password-generator/', cidr: '/cidr-calculator/',
      urlparse: '/url-parser/', chmod: '/chmod-calculator/', httpstatus: '/http-status-codes/',
      regex: '/regex-tester/', git: '/git-cheat-sheet/', cheatsheets: '/cheatsheets/'
    };

    function cardHtml(t) {
      const href = t.href || TOOL_SLUGS[t.id] || ('/#/' + (t.id || t.slug));
      return `
        <a href="${href}" class="hub-tool-card" data-open-tool="${t.id || t.slug}" style="text-decoration:none;color:inherit;">
          <div class="hub-card-top">
            <span class="hub-card-cat">${t.cat}</span>
            ${t.isNew ? '<span class="hub-new-badge">NEW</span>' : ''}
          </div>
          <h4>${t.name}</h4>
          <p>${t.desc}</p>
        </a>
      `;
    }

    function renderGrid() {
      const q = (search ? search.value : '').trim().toLowerCase();
      const sortMode = sortSelect ? sortSelect.value : 'category';

      const filtered = ALL_TOOLS.filter(t => {
        const matchCat = activeCat === 'All' || (activeCat === 'New' ? !!t.isNew : t.cat === activeCat);
        const matchQ = !q || t.name.toLowerCase().includes(q) || t.desc.toLowerCase().includes(q) || t.cat.toLowerCase().includes(q) || (t.slug && t.slug.toLowerCase().includes(q));
        return matchCat && matchQ;
      });

      filtered.sort((a, b) => {
        if (sortMode === 'az') return a.name.localeCompare(b.name);
        if (sortMode === 'za') return b.name.localeCompare(a.name);
        if (sortMode === 'newest') {
          if (!!a.isNew !== !!b.isNew) return a.isNew ? -1 : 1;
          return a.name.localeCompare(b.name);
        }
        // 'category' default: category order -> A-Z
        const ca = catOrder.has(a.cat) ? catOrder.get(a.cat) : 99;
        const cb = catOrder.has(b.cat) ? catOrder.get(b.cat) : 99;
        if (ca !== cb) return ca - cb;
        return a.name.localeCompare(b.name);
      });

      if (countLabel) {
        countLabel.textContent = `Showing ${filtered.length} of ${ALL_TOOLS.length} tools`;
      }

      if (sortMode === 'category' && activeCat === 'All' && !q && filtered.length) {
        const isToolsPage = window.location.pathname.startsWith('/tools');
        let htmlOut = '';
        let lastCat = '';
        let shownInCat = 0;
        let totalShown = 0;
        const catCounts = new Map();
        filtered.forEach(t => catCounts.set(t.cat, (catCounts.get(t.cat) || 0) + 1));
        filtered.forEach(t => {
          if (t.cat !== lastCat) {
            lastCat = t.cat;
            shownInCat = 0;
            const totalCat = catCounts.get(t.cat);
            const seeAllLink = (!isToolsPage && totalCat > 10)
              ? `<a href="/tools/" style="color:var(--accent-cyan);text-decoration:none;font-weight:600;margin-left:10px;">See all ${totalCat} →</a>`
              : '';
            htmlOut += `<div style="grid-column:1/-1;display:flex;align-items:center;justify-content:space-between;margin-top:14px;padding-bottom:6px;border-bottom:1px solid var(--border-subtle);"><h3 style="margin:0;font-size:1rem;color:var(--accent-cyan);">${t.cat}</h3><span style="font-size:0.8rem;color:var(--text-muted);">${(!isToolsPage && totalCat > 10) ? `10 of ${totalCat}` : `${totalCat} tools`}${seeAllLink}</span></div>`;
          }
          if (!isToolsPage && shownInCat >= 10) return;
          shownInCat++;
          totalShown++;
          htmlOut += cardHtml(t);
        });
        grid.innerHTML = htmlOut;
        if (countLabel) {
          countLabel.textContent = isToolsPage
            ? `Showing ${filtered.length} of ${ALL_TOOLS.length} tools`
            : `Showing ${totalShown} featured tools (10 per category) · ${ALL_TOOLS.length} total`;
        }
      } else {
        grid.innerHTML = filtered.map(cardHtml).join('');
      }

      grid.querySelectorAll('[data-open-tool]').forEach(card => {
        card.addEventListener('click', function (e) {
          if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
          const href = card.getAttribute('href');
          if (window.location.protocol !== 'chrome-extension:' && href && href.startsWith('/')) {
            return;
          }
          e.preventDefault();
          const id = card.getAttribute('data-open-tool');
          const navTarget = document.querySelector(`.nav-item[data-tool="${id}"]`);
          if (navTarget) navTarget.click();
          else window.location.hash = '#/' + id;
        });
      });
    }

    if (catRow) {
      const counts = { All: ALL_TOOLS.length, New: ALL_TOOLS.filter(t => t.isNew).length };
      ALL_TOOLS.forEach(t => { counts[t.cat] = (counts[t.cat] || 0) + 1; });
      catRow.innerHTML = cats.map(c => {
        const label = c === 'New' ? `✨ New (${counts.New || 0})` : `${c} (${counts[c] || 0})`;
        return `<button type="button" class="hub-cat-pill ${c === 'All' ? 'active' : ''}" data-cat="${c}">${label}</button>`;
      }).join('');
      catRow.querySelectorAll('.hub-cat-pill').forEach(btn => {
        btn.addEventListener('click', function () {
          catRow.querySelectorAll('.hub-cat-pill').forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          activeCat = btn.getAttribute('data-cat');
          renderGrid();
        });
      });
    }
    if (search) search.addEventListener('input', renderGrid);
    if (sortSelect) sortSelect.addEventListener('change', renderGrid);
    renderGrid();

    // Populate left sidebar with all 159 tools grouped by category
    const sidebarNav = document.getElementById('sidebarNav');
    if (sidebarNav && Array.isArray(window.DEVARMORY_ALL_TOOLS) && window.DEVARMORY_ALL_TOOLS.length) {
      const pinned = document.getElementById('pinnedSection');
      const hubItem = sidebarNav.querySelector('[data-tool="hub"]')?.parentElement;
      const groupsHtml = cats.slice(2).map(cat => {
        const list = ALL_TOOLS.filter(t => t.cat === cat).sort((a, b) => a.name.localeCompare(b.name));
        if (!list.length) return '';
        const itemsHtml = list.map(t => `
          <a href="${t.href}" class="nav-item" data-tool="${t.slug}" style="text-decoration:none;color:inherit;">
            <div class="nav-item-left">
              <span style="opacity:0.65;font-size:0.75rem;">•</span>
              <span>${t.name}</span>
            </div>
          </a>
        `).join('');
        return `<div><div class="nav-group-title">${cat} (${list.length})</div>${itemsHtml}</div>`;
      }).join('');
      const preserved = [pinned ? pinned.outerHTML : '', hubItem ? hubItem.outerHTML : ''].join('');
      sidebarNav.innerHTML = preserved + groupsHtml;
    }
  }

  // 4. CIDR / Subnet IP Calculator
  function initCidrTool() {
    const input = document.getElementById('cidrInput');
    const out = document.getElementById('cidrOutput');
    if (!input || !out) return;

    function intToIp(n) {
      return [(n >>> 24) & 255, (n >>> 16) & 255, (n >>> 8) & 255, n & 255].join('.');
    }

    function calc() {
      const val = input.value.trim();
      const m = val.match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\/(\d{1,2})$/);
      if (!m) {
        out.innerHTML = '<div style="color:#f43f5e;padding:12px;">Enter a valid IPv4 CIDR (e.g., 192.168.1.10/24 or 10.0.0.0/16)</div>';
        return;
      }
      const octs = [1, 2, 3, 4].map(i => parseInt(m[i], 10));
      const prefix = parseInt(m[5], 10);
      if (octs.some(o => o > 255) || prefix > 32) {
        out.innerHTML = '<div style="color:#f43f5e;padding:12px;">Invalid octet or prefix (/0 to /32).</div>';
        return;
      }
      const ipInt = (((octs[0] << 24) | (octs[1] << 16) | (octs[2] << 8) | octs[3]) >>> 0);
      const mask = prefix === 0 ? 0 : ((0xFFFFFFFF << (32 - prefix)) >>> 0);
      const wildcard = (~mask) >>> 0;
      const network = (ipInt & mask) >>> 0;
      const broadcast = (network | wildcard) >>> 0;
      const totalHosts = Math.pow(2, 32 - prefix);
      const usableHosts = prefix >= 31 ? (prefix === 32 ? 1 : 2) : Math.max(0, totalHosts - 2);
      const firstUsable = prefix >= 31 ? network : (network + 1) >>> 0;
      const lastUsable = prefix >= 31 ? broadcast : (broadcast - 1) >>> 0;
      const isPrivate = (octs[0] === 10) || (octs[0] === 172 && octs[1] >= 16 && octs[1] <= 31) || (octs[0] === 192 && octs[1] === 168);

      const rows = [
        ['Network Address', intToIp(network)],
        ['Broadcast Address', intToIp(broadcast)],
        ['Subnet Mask', intToIp(mask)],
        ['Wildcard Mask', intToIp(wildcard)],
        ['First Usable IP', intToIp(firstUsable)],
        ['Last Usable IP', intToIp(lastUsable)],
        ['Total IP Addresses', totalHosts.toLocaleString()],
        ['Usable Host IPs', usableHosts.toLocaleString()],
        ['Network Scope', isPrivate ? 'Private (RFC 1918)' : 'Public Routable']
      ];
      out.innerHTML = rows.map(([k, v]) => `
        <div class="v2-kv-card" onclick="navigator.clipboard.writeText('${v}')">
          <span class="v2-kv-label">${k}</span>
          <span class="v2-kv-val">${v}</span>
        </div>
      `).join('');
    }
    input.addEventListener('input', calc);
    document.querySelectorAll('[data-cidr-preset]').forEach(b => {
      b.addEventListener('click', () => { input.value = b.getAttribute('data-cidr-preset'); calc(); });
    });
    if (window.__DA_PRESET__ && window.__DA_PRESET__.cidrPreset) {
      input.value = String(window.__DA_PRESET__.cidrPreset);
    }
    calc();
  }

  // 5. Linux chmod Permissions Calculator
  function initChmodTool() {
    const grid = document.getElementById('chmodMatrix');
    const octalEl = document.getElementById('chmodOctal');
    const symEl = document.getElementById('chmodSymbolic');
    const cmdEl = document.getElementById('chmodCmd');
    if (!grid) return;

    function update() {
      const roles = ['owner', 'group', 'public'];
      let octal = '';
      let sym = '';
      roles.forEach(r => {
        const rd = document.getElementById(`ch_${r}_r`).checked ? 4 : 0;
        const wr = document.getElementById(`ch_${r}_w`).checked ? 2 : 0;
        const ex = document.getElementById(`ch_${r}_x`).checked ? 1 : 0;
        octal += String(rd + wr + ex);
        sym += (rd ? 'r' : '-') + (wr ? 'w' : '-') + (ex ? 'x' : '-');
      });
      if (octalEl) octalEl.textContent = octal;
      if (symEl) symEl.textContent = sym;
      if (cmdEl) cmdEl.textContent = `chmod ${octal} script.sh`;
    }

    function applyOctal(oct) {
      const roles = ['owner', 'group', 'public'];
      roles.forEach((r, idx) => {
        const d = parseInt(oct[idx] || '0', 10);
        document.getElementById(`ch_${r}_r`).checked = Boolean(d & 4);
        document.getElementById(`ch_${r}_w`).checked = Boolean(d & 2);
        document.getElementById(`ch_${r}_x`).checked = Boolean(d & 1);
      });
      update();
    }

    grid.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.addEventListener('change', update));
    document.querySelectorAll('[data-chmod-preset]').forEach(btn => {
      btn.addEventListener('click', () => applyOctal(btn.getAttribute('data-chmod-preset')));
    });
    const copyBtn = document.getElementById('chmodCopyBtn');
    if (copyBtn) copyBtn.addEventListener('click', () => copyText(cmdEl.textContent, 'Copied chmod command!'));
    const initialOctal = (window.__DA_PRESET__ && window.__DA_PRESET__.chmodOctal) ? String(window.__DA_PRESET__.chmodOctal) : '755';
    applyOctal(initialOctal);
  }

  // 6. CSS Gradient & Box-Shadow Generator
  function initCssGenTool() {
    const preview = document.getElementById('cssGenPreview');
    const codeEl = document.getElementById('cssGenCode');
    if (!preview || !codeEl) return;

    const c1 = document.getElementById('cssColor1');
    const c2 = document.getElementById('cssColor2');
    const angle = document.getElementById('cssAngle');
    const blur = document.getElementById('cssBlur');
    const radius = document.getElementById('cssRadius');

    function render() {
      const grad = `linear-gradient(${angle.value}deg, ${c1.value} 0%, ${c2.value} 100%)`;
      const shadow = `0 18px ${blur.value}px -8px rgba(0, 0, 0, 0.45)`;
      const rad = `${radius.value}px`;
      preview.style.background = grad;
      preview.style.boxShadow = shadow;
      preview.style.borderRadius = rad;
      codeEl.textContent = `background: ${grad};\nborder-radius: ${rad};\nbox-shadow: ${shadow};`;
    }

    [c1, c2, angle, blur, radius].forEach(el => el && el.addEventListener('input', render));
    const copyBtn = document.getElementById('cssGenCopyBtn');
    if (copyBtn) copyBtn.addEventListener('click', () => copyText(codeEl.textContent, 'Copied CSS!'));
    render();
  }

  // 7. URL Parser & Query Param Inspector
  function initUrlParserTool() {
    const input = document.getElementById('urlParserInput');
    const out = document.getElementById('urlParserOutput');
    if (!input || !out) return;

    function parse() {
      try {
        const u = new URL(input.value.trim());
        const baseRows = [
          ['Protocol', u.protocol],
          ['Host', u.hostname],
          ['Port', u.port || '(default)'],
          ['Pathname', u.pathname],
          ['Hash', u.hash || '(none)']
        ];
        let html = '<div class="v2-kv-grid">' + baseRows.map(([k, v]) => `
          <div class="v2-kv-card"><span class="v2-kv-label">${escHtml(k)}</span><span class="v2-kv-val">${escHtml(v)}</span></div>
        `).join('') + '</div>';

        const params = Array.from(u.searchParams.entries());
        html += `<h4 style="margin:16px 0 8px;color:var(--text-main);">Query Parameters (${params.length})</h4>`;
        if (params.length === 0) {
          html += '<p style="color:var(--text-dim);font-size:0.85rem;">No query parameters found.</p>';
        } else {
          html += '<div class="v2-kv-grid">' + params.map(([k, v]) => `
            <div class="v2-kv-card"><span class="v2-kv-label">${escHtml(k)}</span><span class="v2-kv-val">${escHtml(v)}</span></div>
          `).join('') + '</div>';
        }
        out.innerHTML = html;
      } catch (_) {
        out.innerHTML = '<div style="color:#f43f5e;padding:12px;">Enter a full URL including https:// (e.g., https://api.devarmory.org/v2/users?page=2&sort=desc#top)</div>';
      }
    }
    input.addEventListener('input', parse);
    parse();
  }

  // 8. Text Case, Slugify & Line Dedupe Studio
  function initTextCaseTool() {
    const input = document.getElementById('textCaseInput');
    const stats = document.getElementById('textCaseStats');
    const grid = document.getElementById('textCaseGrid');
    if (!input || !grid) return;

    function wordsOf(s) {
      return s.replace(/([a-z])([A-Z])/g, '$1 $2').replace(/[^a-zA-Z0-9]+/g, ' ').trim().split(/\s+/).filter(Boolean);
    }

    function render() {
      const raw = input.value;
      const lines = raw ? raw.split('\n') : [];
      const wordCount = raw.trim() ? raw.trim().split(/\s+/).length : 0;
      if (stats) stats.textContent = `${raw.length} chars • ${wordCount} words • ${lines.length} lines`;

      const w = wordsOf(raw.split('\n')[0] || raw);
      const camel = w.map((x, i) => i === 0 ? x.toLowerCase() : x[0].toUpperCase() + x.slice(1).toLowerCase()).join('');
      const pascal = w.map(x => x[0].toUpperCase() + x.slice(1).toLowerCase()).join('');
      const snake = w.map(x => x.toLowerCase()).join('_');
      const kebab = w.map(x => x.toLowerCase()).join('-');
      const constant = w.map(x => x.toUpperCase()).join('_');
      const title = w.map(x => x[0].toUpperCase() + x.slice(1).toLowerCase()).join(' ');

      const cards = [
        ['camelCase', camel], ['PascalCase', pascal], ['snake_case', snake],
        ['kebab-case / slug', kebab], ['CONSTANT_CASE', constant], ['Title Case', title]
      ];
      grid.innerHTML = cards.map(([lbl, val]) => `
        <div class="v2-kv-card" data-copy-val="${escHtml(val)}">
          <span class="v2-kv-label">${escHtml(lbl)}</span>
          <span class="v2-kv-val">${escHtml(val) || '—'}</span>
        </div>
      `).join('');
      grid.querySelectorAll('[data-copy-val]').forEach(c => {
        c.addEventListener('click', () => copyText(c.getAttribute('data-copy-val'), 'Copied!'));
      });
    }

    input.addEventListener('input', render);
    const btnDedupe = document.getElementById('btnTextDedupe');
    const btnSort = document.getElementById('btnTextSort');
    if (btnDedupe) btnDedupe.addEventListener('click', () => {
      const uniq = Array.from(new Set(input.value.split('\n').map(l => l.trim()).filter(Boolean)));
      input.value = uniq.join('\n'); render();
    });
    if (btnSort) btnSort.addEventListener('click', () => {
      input.value = input.value.split('\n').sort((a, b) => a.localeCompare(b)).join('\n'); render();
    });
    render();
  }

  // 9. HTTP Status Code Explorer
  function initHttpStatusTool() {
    const search = document.getElementById('httpStatusSearch');
    const list = document.getElementById('httpStatusList');
    if (!list) return;

    const CODES = [
      [100, 'Continue', 'Server received request headers; client should proceed to send body.'],
      [101, 'Switching Protocols', 'Upgrading connection (e.g., HTTP/1.1 → WebSocket).'],
      [102, 'Processing', 'WebDAV server received request and is still processing it.'],
      [103, 'Early Hints', 'Preload linked CSS/JS assets while the server prepares the final response.'],
      [200, 'OK', 'Standard successful HTTP response.'],
      [201, 'Created', 'New resource created (typical for POST).'],
      [202, 'Accepted', 'Request accepted for asynchronous background processing.'],
      [204, 'No Content', 'Success with empty response body (typical for DELETE/PUT).'],
      [206, 'Partial Content', 'Byte-range partial response for video streaming or resumable downloads.'],
      [301, 'Moved Permanently', 'Resource permanently redirected; update bookmarks & SEO canonical.'],
      [302, 'Found', 'Temporary redirect to another URL.'],
      [303, 'See Other', 'Redirect client to fetch a resource via GET (Post/Redirect/Get pattern).'],
      [304, 'Not Modified', 'Cached version is still valid; saves bandwidth.'],
      [307, 'Temporary Redirect', 'Temporary redirect that strictly preserves the original HTTP method & body.'],
      [308, 'Permanent Redirect', 'Permanent redirect that strictly preserves the original HTTP method & body.'],
      [400, 'Bad Request', 'Malformed syntax, invalid JSON, or missing required fields.'],
      [401, 'Unauthorized', 'Missing or invalid authentication credentials / JWT token.'],
      [402, 'Payment Required', 'Reserved for digital payment / API billing quota exceeded.'],
      [403, 'Forbidden', 'Authenticated, but lacking permission for this resource.'],
      [404, 'Not Found', 'Endpoint or resource does not exist.'],
      [405, 'Method Not Allowed', 'HTTP verb (e.g., POST) not supported on this route.'],
      [406, 'Not Acceptable', 'Server cannot produce a response matching the Accept header.'],
      [408, 'Request Timeout', 'Server timed out waiting for the client to finish sending the request.'],
      [409, 'Conflict', 'Duplicate record or state conflict (e.g., email already exists).'],
      [410, 'Gone', 'Resource was permanently deleted and will not return.'],
      [413, 'Payload Too Large', 'Request body exceeds server or Nginx client_max_body_size limit.'],
      [414, 'URI Too Long', 'Request URL exceeds server maximum length.'],
      [415, 'Unsupported Media Type', 'Content-Type header is unsupported (e.g. missing application/json).'],
      [418, "I'm a teapot", 'RFC 2324 April Fools status code sometimes used to reject automated bots.'],
      [422, 'Unprocessable Entity', 'Valid JSON syntax, but semantic validation failed.'],
      [425, 'Too Early', 'Server refuses to process a request that might be replayed in TLS 1.3 early data.'],
      [426, 'Upgrade Required', 'Client must switch to a newer protocol such as TLS/1.3 or WebSocket.'],
      [428, 'Precondition Required', 'Origin server requires conditional headers like If-Match to prevent lost updates.'],
      [429, 'Too Many Requests', 'Rate limit exceeded; check Retry-After header.'],
      [431, 'Request Header Fields Too Large', 'Headers or cookies exceed server buffer limit.'],
      [451, 'Unavailable For Legal Reasons', 'Resource blocked due to legal demand or geo-restriction.'],
      [500, 'Internal Server Error', 'Unhandled backend exception or crash.'],
      [501, 'Not Implemented', 'Server does not support the requested HTTP method or functionality.'],
      [502, 'Bad Gateway', 'Upstream proxy/Nginx received an invalid response from backend.'],
      [503, 'Service Unavailable', 'Server overloaded or in maintenance mode.'],
      [504, 'Gateway Timeout', 'Upstream backend timed out before responding.'],
      [505, 'HTTP Version Not Supported', 'Server does not support the HTTP protocol version used in the request.'],
      [507, 'Insufficient Storage', 'Server cannot store the representation needed to complete the request.'],
      [508, 'Loop Detected', 'Server detected an infinite loop while processing the request.'],
      [511, 'Network Authentication Required', 'Client must authenticate to gain network access (captive portal).']
    ];

    function render() {
      const q = (search ? search.value : '').trim().toLowerCase();
      const filtered = CODES.filter(([c, n, d]) => !q || String(c).includes(q) || n.toLowerCase().includes(q) || d.toLowerCase().includes(q));
      list.innerHTML = filtered.map(([code, name, desc]) => {
        const cls = code < 200 ? '#38bdf8' : (code < 300 ? '#10b981' : (code < 400 ? '#f59e0b' : '#f43f5e'));
        return `<div class="v2-kv-card"><span class="v2-kv-label" style="color:${cls};font-size:1rem;font-weight:800;">${code} ${name}</span><span style="font-size:0.84rem;color:var(--text-muted);">${desc}</span></div>`;
      }).join('');
    }
    if (search) {
      if (window.__DA_PRESET__ && window.__DA_PRESET__.httpQuery) {
        search.value = String(window.__DA_PRESET__.httpQuery);
      }
      search.addEventListener('input', render);
    }
    render();
  }

  // 10. Number Base Converter (Bin / Oct / Dec / Hex)
  function initNumBaseTool() {
    const dec = document.getElementById('nbDec');
    const hex = document.getElementById('nbHex');
    const bin = document.getElementById('nbBin');
    const oct = document.getElementById('nbOct');
    if (!dec || !hex || !bin || !oct) return;

    function syncFrom(val, base) {
      const clean = val.trim().replace(/^0x/i, '').replace(/\s+/g, '');
      if (!clean) { dec.value = hex.value = bin.value = oct.value = ''; return; }
      const n = parseInt(clean, base);
      if (isNaN(n) || n < 0) return;
      if (base !== 10) dec.value = n.toString(10);
      if (base !== 16) hex.value = n.toString(16).toUpperCase();
      if (base !== 2) bin.value = n.toString(2);
      if (base !== 8) oct.value = n.toString(8);
    }
    dec.addEventListener('input', () => syncFrom(dec.value, 10));
    hex.addEventListener('input', () => syncFrom(hex.value, 16));
    bin.addEventListener('input', () => syncFrom(bin.value, 2));
    oct.addEventListener('input', () => syncFrom(oct.value, 8));
    dec.value = '255'; syncFrom('255', 10);
  }

  // 11. Interactive Developer Cheatsheets (Docker, Linux, SQL, Regex)
  function initCheatsheetsTool() {
    const tabs = document.querySelectorAll('[data-cheat-tab]');
    const body = document.getElementById('cheatsheetBody');
    if (!body || !tabs.length) return;

    const DATA = {
      docker: [
        ['docker compose up -d --build', 'Build images and start containers in background'],
        ['docker ps -a', 'List all running and stopped containers'],
        ['docker logs -f --tail 100 <container>', 'Stream last 100 log lines live'],
        ['docker exec -it <container> /bin/sh', 'Open interactive shell inside container'],
        ['docker system prune -af --volumes', 'Reclaim disk space from unused images & volumes']
      ],
      linux: [
        ['lsof -i :3000', 'Find which process is using port 3000'],
        ['tar -czvf archive.tar.gz folder/', 'Compress folder into .tar.gz archive'],
        ['grep -rn "pattern" ./src', 'Recursive search with line numbers'],
        ['chmod 600 ~/.ssh/id_ed25519', 'Set strict SSH private key permissions'],
        ['df -h && du -sh *', 'Check disk free space & folder sizes']
      ],
      sql: [
        ['SELECT a.*, b.name FROM orders a INNER JOIN users b ON a.user_id = b.id;', 'Inner join matching rows from both tables'],
        ['SELECT status, COUNT(*), SUM(total) FROM invoices GROUP BY status;', 'Aggregate totals grouped by status'],
        ['CREATE INDEX CONCURRENTLY idx_email ON users(email);', 'Create Postgres index without locking writes'],
        ['EXPLAIN ANALYZE SELECT * FROM invoices WHERE status = \'Paid\';', 'Inspect actual query execution plan']
      ],
      regex: [
        ['^[\\w.-]+@[\\w.-]+\\.[a-zA-Z]{2,}$', 'Match standard email address'],
        ['^\\d{4}-\\d{2}-\\d{2}$', 'Match ISO-8601 date (YYYY-MM-DD)'],
        ['https?:\\/\\/[\\w\\-._~:/?#[\\]@!$&\'()*+,;=%]+', 'Match HTTP/HTTPS URL'],
        ['^(?=.*[A-Z])(?=.*\\d).{8,}$', 'Strong password (8+ chars, uppercase & digit)']
      ]
    };

    function render(key) {
      tabs.forEach(t => t.classList.toggle('active', t.getAttribute('data-cheat-tab') === key));
      body.innerHTML = (DATA[key] || []).map(([cmd, desc]) => `
        <div class="v2-kv-card" data-copy-cmd="${escHtml(cmd)}">
          <code style="color:var(--accent-cyan);font-family:var(--font-mono), monospace;font-size:0.88rem;">${escHtml(cmd)}</code>
          <span style="font-size:0.82rem;color:var(--text-muted);">${escHtml(desc)}</span>
        </div>
      `).join('');
      body.querySelectorAll('[data-copy-cmd]').forEach(el => {
        el.addEventListener('click', () => copyText(el.getAttribute('data-copy-cmd'), 'Command copied!'));
      });
    }

    tabs.forEach(t => t.addEventListener('click', () => render(t.getAttribute('data-cheat-tab'))));
    render('docker');
  }

  window.__DA_V2_TEST__ = { escHtml };

  document.addEventListener('DOMContentLoaded', function () {
    initThemeToggle();
    initCollapsibleSidebar();
    initHomeHub();
    initCidrTool();
    initChmodTool();
    initCssGenTool();
    initUrlParserTool();
    initTextCaseTool();
    initHttpStatusTool();
    initNumBaseTool();
    initCheatsheetsTool();
  });
})();

;(function(){if(!window.__DA_ENH_LOADED){var s=document.createElement("script");s.src="/enhancements.js?v=7";s.defer=true;document.body.appendChild(s);}})();
