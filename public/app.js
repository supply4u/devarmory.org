/**
 * DevArmory — Client Application Engine v1.2 (devarmory.org)
 * 100% Client-Side Developer Utilities, Privacy-First, Ad Impression Engine
 */

(function () {
  'use strict';

  // --- Studio App Spotlight & Ad Inventory ---
  const TECH_ADS = [
    {
      logo: 'S4U',
      title: 'Supply4u Studio — Focused Mobile Apps & Web Tools That Respect Your Time',
      desc: 'Explore Instant Invoice, LandlordProof, SlipStash, and SubWire Pro on iOS, Android, and Web.',
      cta: 'Explore Apps',
      url: 'https://supply4uapps.com'
    },
    {
      logo: 'INV',
      title: 'Instant Invoice — Professional PDF Invoices & Estimates in 60 Seconds',
      desc: 'Built for freelancers, contractors, and small business owners. Live on Apple App Store and Google Play.',
      cta: 'Try Instant Invoice',
      url: 'https://supply4uapps.com/instantinvoice'
    },
    {
      logo: 'LP',
      title: 'LandlordProof — Property Inspection, Rent Ledger & Schedule E Tax Tracker',
      desc: 'Timestamped move-in/move-out photo inspections and audit-ready landlord tax reports.',
      cta: 'Visit LandlordProof',
      url: 'https://landlordproof.com'
    },
    {
      logo: 'SS',
      title: 'SlipStash — Smart Receipt Scanner, Warranty & Tax Expense Vault',
      desc: 'Scan receipts offline with instant OCR, track return windows, and export clean CSV/PDF tax reports.',
      cta: 'Visit SlipStash',
      url: 'https://slipstashapp.com'
    },
    {
      logo: 'SWP',
      title: 'SubWire Pro — Interactive 2D/3D Subwoofer Wiring & Box Calculator',
      desc: 'Calculate exact final ohm loads, speaker/RCA cable runs, and custom ported/sealed enclosure specs.',
      cta: 'Try SubWire Pro',
      url: 'https://subwirepro.com'
    }
  ];

  let currentAdIndex = 0;
  let adImpressionCount = 1;

  // --- All Tools Metadata (for Command Palette, Routing & Favorites) ---
  const TOOLS = [
    { id: 'hub', title: 'All Tools Hub', group: 'Home', icon: 'M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z' },
    { id: 'json', title: 'JSON Formatter & Validator', group: 'Code & Formatters', icon: 'M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z' },
    { id: 'diff', title: 'Code & Text Diff Checker', group: 'Code & Formatters', icon: 'M8 9l3 3-3 3m5 0h3M5 20h14a2 2 0 002-2V6a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z' },
    { id: 'curl', title: 'cURL to Code Converter', group: 'Code & Formatters', icon: 'M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4' },
    { id: 'sql', title: 'SQL Formatter & Beautifier', group: 'Code & Formatters', icon: 'M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4m0 5c0 2.21-3.582 4-8 4s-8-1.79-8-4' },
    { id: 'markdown', title: 'Markdown Studio & Tables', group: 'Code & Formatters', icon: 'M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3H9M7 16h6M7 8h6v4H7V8z' },
    { id: 'base64', title: 'Base64 & URL Encoder / Decoder', group: 'Code & Formatters', icon: 'M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4' },
    { id: 'ts', title: 'JSON to TypeScript Generator', group: 'Code & Formatters', icon: 'M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4' },
    { id: 'csv', title: 'JSON ↔ CSV / YAML Converter', group: 'Code & Formatters', icon: 'M3 10h18M3 14h18m-9-4v8m-7 0h14a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z' },
    { id: 'textcase', title: 'Text Case, Slugify & Line Studio', group: 'Code & Formatters', icon: 'M4 6h16M4 12h10M4 18h14' },
    { id: 'cssgen', title: 'CSS Gradient & Box-Shadow Generator', group: 'Data & Design', icon: 'M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343' },
    { id: 'numbase', title: 'Number Base Converter (Bin/Oct/Dec/Hex)', group: 'Data & Design', icon: 'M9 7h6m0 10v-3m-3 3h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z' },
    { id: 'mock', title: 'Mock Data Generator', group: 'Data & Design', icon: 'M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z' },
    { id: 'colors', title: 'Color & Contrast Studio', group: 'Data & Design', icon: 'M7 21a4 4 0 01-4-4 8 8 0 0116 0 4 4 0 01-4 4 4 4 0 01-4-4 4 4 0 00-4-4' },
    { id: 'epoch', title: 'Unix Timestamp & Epoch Converter', group: 'Data & Design', icon: 'M12 2a10 10 0 100 20 10 10 0 000-20zm0 18a8 8 0 110-16 8 8 0 010 16zm1-13h-2v6l5.25 3.15.75-1.23-4.5-2.67z' },
    { id: 'cron', title: 'Cron Expression Explainer', group: 'Data & Design', icon: 'M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z' },
    { id: 'img', title: 'Image Compressor & WebP Converter', group: 'Data & Design', icon: 'M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z' },
    { id: 'jwt', title: 'JSON Web Token (JWT) Inspector', group: 'Security & Network', icon: 'M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z' },
    { id: 'hash', title: 'UUID & Hash Generator', group: 'Security & Network', icon: 'M7 11V7a5 5 0 0110 0v4' },
    { id: 'qr', title: 'QR Code & Wi-Fi Sharing', group: 'Security & Network', icon: 'M3 3h7v7H3V3zm11 0h7v7h-7V3zm0 11h7v7h-7v-7zM3 14h7v7H3v-7z' },
    { id: 'pass', title: 'Password & API Key Generator', group: 'Security & Network', icon: 'M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z' },
    { id: 'cidr', title: 'CIDR / IPv4 Subnet Calculator', group: 'Security & Network', icon: 'M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3' },
    { id: 'urlparse', title: 'URL & Query String Parser', group: 'Security & Network', icon: 'M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101' },
    { id: 'httpstatus', title: 'HTTP Status Code Explorer', group: 'Security & Network', icon: 'M5 12h14M5 12a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v4a2 2 0 01-2 2' },
    { id: 'chmod', title: 'Linux chmod Permissions Calculator', group: 'DevOps & Cheats', icon: 'M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04' },
    { id: 'cheatsheets', title: 'Developer Cheatsheets (Docker, Linux, SQL, RegEx)', group: 'DevOps & Cheats', icon: 'M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13' },
    { id: 'regex', title: 'Regular Expression (RegEx) Sandbox', group: 'DevOps & Cheats', icon: 'M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z' },
    { id: 'git', title: 'Git Command Cheat Sheet', group: 'DevOps & Cheats', icon: 'M13 6h3a2 2 0 012 2v7' },
    { id: 'about', title: 'About DevArmory & Mission', group: 'Information', icon: 'M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z' },
    { id: 'privacy', title: 'Privacy Policy & Cookies', group: 'Legal & Policy', icon: 'M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z' },
    { id: 'terms', title: 'Terms of Service', group: 'Legal & Policy', icon: 'M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z' }
  ];

  function safeGetStorage(key, fallback = null) {
    try {
      return typeof localStorage !== 'undefined' ? localStorage.getItem(key) : fallback;
    } catch (_) {
      return fallback;
    }
  }

  function safeSetStorage(key, value) {
    try {
      if (typeof localStorage !== 'undefined') localStorage.setItem(key, value);
    } catch (_) {}
  }

  let pinnedTools = ['json', 'diff', 'curl'];
  try {
    const rawPinned = safeGetStorage('da_pinned_tools');
    if (rawPinned) pinnedTools = JSON.parse(rawPinned);
  } catch (_) {}

  // --- DOM Elements ---
  const dom = {
    sidebarNav: document.getElementById('sidebarNav'),
    searchBoxTrigger: document.getElementById('searchBoxTrigger'),
    activeToolHeading: document.getElementById('activeToolHeading'),
    adImpressionCount: document.getElementById('adImpressionCount'),
    topAdBanner: document.getElementById('topAdBanner'),
    adLogo: document.getElementById('adLogo'),
    adTitle: document.getElementById('adTitle'),
    adDescription: document.getElementById('adDescription'),
    adCtaBtn: document.getElementById('adCtaBtn'),
    cycleAdBtn: document.getElementById('cycleAdBtn'),
    installPwaBtn: document.getElementById('installPwaBtn'),
    shortcutsBtn: document.getElementById('shortcutsBtn'),
    closeShortcutsBtn: document.getElementById('closeShortcutsBtn'),
    shortcutsModalBackdrop: document.getElementById('shortcutsModalBackdrop'),
    toast: document.getElementById('toast'),
    toastMsg: document.getElementById('toastMsg'),

    // Pinned
    pinnedSection: document.getElementById('pinnedSection'),
    pinnedItemsList: document.getElementById('pinnedItemsList'),

    // Command Palette
    commandPaletteBackdrop: document.getElementById('commandPaletteBackdrop'),
    paletteSearchInput: document.getElementById('paletteSearchInput'),
    paletteResultsList: document.getElementById('paletteResultsList'),

    // JSON
    jsonInput: document.getElementById('jsonInput'),
    jsonOutput: document.getElementById('jsonOutput'),
    jsonStatus: document.getElementById('jsonStatus'),
    jsonIndent: document.getElementById('jsonIndent'),
    btnFormatJson: document.getElementById('btnFormatJson'),
    btnMinifyJson: document.getElementById('btnMinifyJson'),
    btnSampleJson: document.getElementById('btnSampleJson'),
    btnClearJson: document.getElementById('btnClearJson'),
    btnCopyJson: document.getElementById('btnCopyJson'),
    btnShareJson: document.getElementById('btnShareJson'),

    // Diff
    diffOriginal: document.getElementById('diffOriginal'),
    diffModified: document.getElementById('diffModified'),
    diffOutput: document.getElementById('diffOutput'),
    diffSummary: document.getElementById('diffSummary'),
    btnRunDiff: document.getElementById('btnRunDiff'),
    btnSampleDiff: document.getElementById('btnSampleDiff'),
    btnClearDiff: document.getElementById('btnClearDiff'),
    btnShareDiff: document.getElementById('btnShareDiff'),

    // cURL
    curlInput: document.getElementById('curlInput'),
    curlOutput: document.getElementById('curlOutput'),
    curlTargetLang: document.getElementById('curlTargetLang'),
    curlOutputTitle: document.getElementById('curlOutputTitle'),
    btnConvertCurl: document.getElementById('btnConvertCurl'),
    btnSampleCurl: document.getElementById('btnSampleCurl'),
    btnClearCurl: document.getElementById('btnClearCurl'),
    btnCopyCurl: document.getElementById('btnCopyCurl'),
    btnShareCurl: document.getElementById('btnShareCurl'),

    // SQL
    sqlInput: document.getElementById('sqlInput'),
    sqlOutput: document.getElementById('sqlOutput'),
    btnFormatSql: document.getElementById('btnFormatSql'),
    btnMinifySql: document.getElementById('btnMinifySql'),
    btnSampleSql: document.getElementById('btnSampleSql'),
    btnClearSql: document.getElementById('btnClearSql'),
    btnCopySql: document.getElementById('btnCopySql'),
    btnShareSql: document.getElementById('btnShareSql'),

    // Markdown
    markdownInput: document.getElementById('markdownInput'),
    markdownPreview: document.getElementById('markdownPreview'),
    btnInsertTable: document.getElementById('btnInsertTable'),
    btnSampleMarkdown: document.getElementById('btnSampleMarkdown'),
    btnClearMarkdown: document.getElementById('btnClearMarkdown'),
    btnCopyMarkdown: document.getElementById('btnCopyMarkdown'),
    btnCopyHtml: document.getElementById('btnCopyHtml'),

    // Mock Data
    mockSchema: document.getElementById('mockSchema'),
    mockCount: document.getElementById('mockCount'),
    mockOutput: document.getElementById('mockOutput'),
    mockMetaBadge: document.getElementById('mockMetaBadge'),
    btnGenMock: document.getElementById('btnGenMock'),
    btnCopyMock: document.getElementById('btnCopyMock'),
    btnDownloadMock: document.getElementById('btnDownloadMock'),

    // QR Code
    qrMode: document.getElementById('qrMode'),
    qrInputStandard: document.getElementById('qrInputStandard'),
    qrInputWifi: document.getElementById('qrInputWifi'),
    qrText: document.getElementById('qrText'),
    wifiSsid: document.getElementById('wifiSsid'),
    wifiPass: document.getElementById('wifiPass'),
    wifiEnc: document.getElementById('wifiEnc'),
    qrContainer: document.getElementById('qrContainer'),
    btnRenderQr: document.getElementById('btnRenderQr'),
    btnDownloadQr: document.getElementById('btnDownloadQr'),
    btnCopyQr: document.getElementById('btnCopyQr'),

    // Colors
    nativeColorPicker: document.getElementById('nativeColorPicker'),
    colorHex: document.getElementById('colorHex'),
    colorRgb: document.getElementById('colorRgb'),
    colorHsl: document.getElementById('colorHsl'),
    colorSwatchPreview: document.getElementById('colorSwatchPreview'),
    contrastDarkRatio: document.getElementById('contrastDarkRatio'),
    contrastLightRatio: document.getElementById('contrastLightRatio'),
    badgeDarkAA: document.getElementById('badgeDarkAA'),
    badgeDarkAALarge: document.getElementById('badgeDarkAALarge'),
    badgeDarkAAA: document.getElementById('badgeDarkAAA'),
    badgeLightAA: document.getElementById('badgeLightAA'),
    badgeLightAALarge: document.getElementById('badgeLightAALarge'),
    badgeLightAAA: document.getElementById('badgeLightAAA'),
    btnShareColors: document.getElementById('btnShareColors'),

    // Epoch
    liveEpoch: document.getElementById('liveEpoch'),
    btnCopyLiveEpoch: document.getElementById('btnCopyLiveEpoch'),
    epochInput: document.getElementById('epochInput'),
    btnConvertEpoch: document.getElementById('btnConvertEpoch'),
    resLocalTime: document.getElementById('resLocalTime'),
    resUtcTime: document.getElementById('resUtcTime'),
    resRelativeTime: document.getElementById('resRelativeTime'),
    dateInput: document.getElementById('dateInput'),
    btnConvertDate: document.getElementById('btnConvertDate'),
    resEpochSec: document.getElementById('resEpochSec'),
    resEpochMs: document.getElementById('resEpochMs'),

    // Base64 & URL
    base64Input: document.getElementById('base64Input'),
    base64Output: document.getElementById('base64Output'),
    btnBase64Encode: document.getElementById('btnBase64Encode'),
    btnBase64Decode: document.getElementById('btnBase64Decode'),
    btnUrlEncode: document.getElementById('btnUrlEncode'),
    btnUrlDecode: document.getElementById('btnUrlDecode'),
    btnCopyBase64: document.getElementById('btnCopyBase64'),

    // TypeScript
    tsJsonInput: document.getElementById('tsJsonInput'),
    tsOutput: document.getElementById('tsOutput'),
    tsOutputTitle: document.getElementById('tsOutputTitle'),
    tsRootName: document.getElementById('tsRootName'),
    tsMode: document.getElementById('tsMode'),
    tsStatus: document.getElementById('tsStatus'),
    btnGenTs: document.getElementById('btnGenTs'),
    btnSampleTs: document.getElementById('btnSampleTs'),
    btnClearTs: document.getElementById('btnClearTs'),
    btnCopyTs: document.getElementById('btnCopyTs'),
    btnShareTs: document.getElementById('btnShareTs'),

    // Cron
    cronInput: document.getElementById('cronInput'),
    btnExplainCron: document.getElementById('btnExplainCron'),
    btnShareCron: document.getElementById('btnShareCron'),
    cronMeaning: document.getElementById('cronMeaning'),
    cronUpcoming: document.getElementById('cronUpcoming'),

    // JWT
    jwtInput: document.getElementById('jwtInput'),
    btnDecodeJwt: document.getElementById('btnDecodeJwt'),
    btnSampleJwt: document.getElementById('btnSampleJwt'),
    jwtHeader: document.getElementById('jwtHeader'),
    jwtPayload: document.getElementById('jwtPayload'),
    jwtExpBadge: document.getElementById('jwtExpBadge'),

    // UUID & Hash
    uuidCount: document.getElementById('uuidCount'),
    btnGenUuid: document.getElementById('btnGenUuid'),
    uuidOutput: document.getElementById('uuidOutput'),
    btnCopyUuid: document.getElementById('btnCopyUuid'),
    hashInput: document.getElementById('hashInput'),
    btnGenHash: document.getElementById('btnGenHash'),
    hashSha256: document.getElementById('hashSha256'),
    hashSha1: document.getElementById('hashSha1'),

    // Regex
    regexPattern: document.getElementById('regexPattern'),
    regexFlags: document.getElementById('regexFlags'),
    regexInput: document.getElementById('regexInput'),
    regexOutput: document.getElementById('regexOutput'),
    regexCount: document.getElementById('regexCount'),
    btnShareRegex: document.getElementById('btnShareRegex'),

    // Git
    gitSearch: document.getElementById('gitSearch'),
    gitCheatList: document.getElementById('gitCheatList')
  };

  // --- Toast Notification & Universal Clipboard ---
  let muteStartupToasts = false;
  function showToast(msg) {
    if (muteStartupToasts) return;
    dom.toastMsg.textContent = msg;
    dom.toast.classList.add('show');
    clearTimeout(dom.toast._timeout);
    dom.toast._timeout = setTimeout(() => dom.toast.classList.remove('show'), 2200);
  }
  window.showToast = showToast;

  function fallbackCopy(text) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      document.body.removeChild(ta);
      showToast('Copied to clipboard!');
    } catch (_) {
      showToast('Press Ctrl+C or Cmd+C to copy');
    }
  }

  window.copyText = function (text) {
    if (!text) {
      showToast('Nothing to copy!');
      return;
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text)
        .then(() => showToast('Copied to clipboard!'))
        .catch(() => fallbackCopy(text));
    } else {
      fallbackCopy(text);
    }
  };

  // --- Ad Rotation Engine ---
  function rotateAd() {
    currentAdIndex = (currentAdIndex + 1) % TECH_ADS.length;
    const ad = TECH_ADS[currentAdIndex];
    dom.adLogo.textContent = ad.logo;
    dom.adTitle.textContent = ad.title;
    dom.adDescription.textContent = ad.desc;
    dom.adCtaBtn.textContent = ad.cta;
    dom.adCtaBtn.setAttribute('data-open-url', ad.url);

    adImpressionCount++;
    dom.adImpressionCount.textContent = adImpressionCount.toString();
  }
  setInterval(rotateAd, 45000);

  // --- Pinned Favorites Engine ---
  function renderPinnedSection() {
    if (!pinnedTools || pinnedTools.length === 0) {
      dom.pinnedSection.style.display = 'none';
      return;
    }
    dom.pinnedSection.style.display = 'block';
    dom.pinnedItemsList.innerHTML = '';

    pinnedTools.forEach(toolId => {
      const tool = TOOLS.find(t => t.id === toolId);
      if (!tool) return;

      const item = document.createElement('div');
      item.className = 'nav-item';
      item.setAttribute('data-tool', tool.id);
      item.innerHTML = `
        <div class="nav-item-left">
          <svg class="tool-icon" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="${tool.icon}" />
          </svg>
          <span>${tool.title}</span>
        </div>
        <span class="star-btn starred" data-tool="${tool.id}">★</span>
      `;
      dom.pinnedItemsList.appendChild(item);
    });

    // Update stars in all nav items
    document.querySelectorAll('.star-btn').forEach(btn => {
      const tid = btn.getAttribute('data-tool');
      btn.classList.toggle('starred', pinnedTools.includes(tid));
    });
  }

  function togglePinTool(toolId) {
    if (pinnedTools.includes(toolId)) {
      pinnedTools = pinnedTools.filter(id => id !== toolId);
      showToast('Unpinned from favorites');
    } else {
      pinnedTools.push(toolId);
      showToast('Pinned to top of sidebar!');
    }
    safeSetStorage('da_pinned_tools', JSON.stringify(pinnedTools));
    renderPinnedSection();
  }

  // --- URL Hash Routing & Navigation ---
  function selectTool(toolKey, updateHash = true) {
    const found = TOOLS.find(t => t.id === toolKey);
    if (!found) toolKey = 'json';

    // Each tool has its own page with its own guide, so user navigation loads that page.
    if (updateHash) {
      const link = document.querySelector(`a[data-tool="${toolKey}"][href^="/"]`);
      const path = link && link.getAttribute('href');
      if (window.location.protocol !== 'chrome-extension:' && path && path !== window.location.pathname) {
        window.location.href = path;
        return;
      }
    }

    document.querySelectorAll('.nav-item').forEach(item => {
      item.classList.toggle('active', item.getAttribute('data-tool') === toolKey);
    });

    document.querySelectorAll('.tool-panel').forEach(panel => {
      panel.classList.toggle('active', panel.id === `panel-${toolKey}`);
    });

    const targetTool = TOOLS.find(t => t.id === toolKey);
    if (targetTool && (updateHash || !document.querySelector('h1#activeToolHeading'))) {
      if (dom.activeToolHeading) dom.activeToolHeading.textContent = targetTool.title;
      document.title = `${targetTool.title} — DevArmory`;
    }

    if (updateHash && window.location.hash !== `#/${toolKey}`) {
      window.location.hash = `#/${toolKey}`;
    }
  }

  // --- Viral Share-with-Team Encoding Engine ---
  function encodeSharePayload(obj) {
    try {
      const jsonStr = JSON.stringify(obj);
      const utf8Bytes = new TextEncoder().encode(jsonStr);
      let binary = '';
      utf8Bytes.forEach(b => binary += String.fromCharCode(b));
      return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
    } catch (e) {
      return null;
    }
  }

  function decodeSharePayload(base64UrlStr) {
    try {
      let base64 = base64UrlStr.replace(/-/g, '+').replace(/_/g, '/');
      while (base64.length % 4) base64 += '=';
      const binary = atob(base64);
      const bytes = new Uint8Array(binary.length);
      for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
      const jsonStr = new TextDecoder().decode(bytes);
      return JSON.parse(jsonStr);
    } catch (e) {
      return null;
    }
  }

  const SHARE_TOOL_PATHS = {
    json: '/json-formatter/',
    diff: '/diff-checker/',
    curl: '/curl-to-code/',
    sql: '/sql-formatter/',
    colors: '/color-contrast-checker/',
    ts: '/json-to-typescript/',
    cron: '/cron-explainer/',
    regex: '/regex-tester/',
    csv: '/json-csv-converter/'
  };

  function copyShareUrl(toolId, dataObj) {
    const token = encodeSharePayload(dataObj);
    if (!token) {
      showToast('Payload too large to share via URL');
      return;
    }
    const cleanOrigin = window.location.origin && window.location.origin !== 'null' ? window.location.origin : 'https://devarmory.org';
    const targetPath = (toolId === 'ts' && dataObj && dataObj.mode === 'zod')
      ? '/json-to-zod/'
      : (SHARE_TOOL_PATHS[toolId] || `/#/${toolId}`);
    const url = targetPath.startsWith('/#/')
      ? `${cleanOrigin}${targetPath}?share=${token}`
      : `${cleanOrigin}${targetPath}#share=${token}`;
    copyText(url);
    showToast('Share link copied! Teammates can open it 100% offline.');
  }

  function checkAndLoadSharedPayload() {
    const fullHash = window.location.hash || '';
    const shareMatch = fullHash.match(/(?:[?#&]|^#)share=([A-Za-z0-9_-]+)/);
    if (!shareMatch) return false;

    const payload = decodeSharePayload(shareMatch[1]);
    if (!payload || !payload.t) return false;

    if (payload.t === 'diff' && payload.orig !== undefined && dom.diffOriginal) {
      dom.diffOriginal.value = payload.orig;
      dom.diffModified.value = payload.mod || '';
      runDiff();
      showToast('Shared code diff loaded · 100% Offline');
      return true;
    } else if (payload.t === 'json' && payload.data && dom.jsonInput) {
      dom.jsonInput.value = payload.data;
      formatJson();
      showToast('Shared JSON loaded · 100% Offline');
      return true;
    } else if (payload.t === 'curl' && payload.data && dom.curlInput) {
      dom.curlInput.value = payload.data;
      if (payload.lang && dom.curlTargetLang) dom.curlTargetLang.value = payload.lang;
      convertCurl();
      showToast('Shared cURL loaded · 100% Offline');
      return true;
    } else if (payload.t === 'sql' && payload.data && dom.sqlInput) {
      dom.sqlInput.value = payload.data;
      formatSql();
      showToast('Shared SQL loaded · 100% Offline');
      return true;
    } else if (payload.t === 'colors' && payload.hex && dom.colorHex) {
      updateColorStudio(payload.hex);
      showToast('Shared color palette loaded · 100% Offline');
      return true;
    } else if (payload.t === 'ts' && payload.data && dom.tsJsonInput) {
      dom.tsJsonInput.value = payload.data;
      if (dom.tsRootName && payload.root) dom.tsRootName.value = payload.root;
      if (dom.tsMode && payload.mode) dom.tsMode.value = payload.mode;
      generateTypeScript();
      showToast('Shared schema loaded · 100% Offline');
      return true;
    } else if (payload.t === 'cron' && payload.expr && dom.cronInput) {
      dom.cronInput.value = payload.expr;
      explainCron();
      showToast('Shared cron schedule loaded · 100% Offline');
      return true;
    } else if (payload.t === 'regex' && payload.pattern !== undefined && dom.regexPattern) {
      dom.regexPattern.value = payload.pattern;
      if (dom.regexFlags && payload.flags !== undefined) dom.regexFlags.value = payload.flags;
      if (dom.regexInput && payload.text !== undefined) dom.regexInput.value = payload.text;
      testRegex();
      showToast('Shared regex loaded · 100% Offline');
      return true;
    } else if (payload.t === 'csv' && payload.data !== undefined) {
      const inEl = document.getElementById('csvInput');
      const modeEl = document.getElementById('csvModeSelect');
      if (inEl) {
        if (modeEl && payload.mode) modeEl.value = payload.mode;
        inEl.value = payload.data;
        const btn = document.getElementById('btnConvertCsv');
        if (btn) btn.click();
        showToast('Shared data loaded · 100% Offline');
        return true;
      }
    }
    return false;
  }

  function handleHashChange() {
    const raw = window.location.hash.replace('#/', '').trim();
    const hash = raw.split('?')[0];
    if (hash) selectTool(hash, false);
    checkAndLoadSharedPayload();
  }

  // --- Raycast Command Palette ---
  let paletteSelectedIndex = 0;
  let filteredTools = [...TOOLS];

  function openCommandPalette() {
    dom.commandPaletteBackdrop.classList.add('open');
    dom.paletteSearchInput.value = '';
    renderPaletteResults(TOOLS);
    dom.paletteSearchInput.focus();
  }

  function closeCommandPalette() {
    dom.commandPaletteBackdrop.classList.remove('open');
  }

  function renderPaletteResults(toolsList) {
    filteredTools = toolsList;
    paletteSelectedIndex = 0;
    dom.paletteResultsList.innerHTML = '';

    if (toolsList.length === 0) {
      dom.paletteResultsList.innerHTML = '<div style="padding:16px;text-align:center;color:var(--text-dim);">No tools found</div>';
      return;
    }

    toolsList.forEach((tool, index) => {
      const item = document.createElement('div');
      item.className = `palette-item ${index === 0 ? 'active' : ''}`;
      item.innerHTML = `
        <div class="palette-item-left">
          <svg fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="${tool.icon}" />
          </svg>
          <span>${tool.title}</span>
        </div>
        <span style="font-size:0.75rem;color:var(--text-dim);">${tool.group}</span>
      `;
      item.onclick = () => { selectTool(tool.id); closeCommandPalette(); };
      dom.paletteResultsList.appendChild(item);
    });
  }

  function filterPalette(query) {
    const q = query.toLowerCase().trim();
    const matches = TOOLS.filter(t => t.title.toLowerCase().includes(q) || t.group.toLowerCase().includes(q) || t.id.toLowerCase().includes(q));
    renderPaletteResults(matches);
  }

  // --- LocalStorage Persistence ---
  const PERSIST_FIELDS = ['jsonInput', 'diffOriginal', 'diffModified', 'curlInput', 'sqlInput', 'markdownInput', 'base64Input', 'regexPattern', 'regexInput', 'tsJsonInput', 'tsRootName'];

  function savePersistedFields() {
    PERSIST_FIELDS.forEach(id => {
      const el = dom[id];
      if (el) safeSetStorage(`da_persist_${id}`, el.value);
    });
  }

  function restorePersistedFields() {
    PERSIST_FIELDS.forEach(id => {
      const el = dom[id];
      const saved = safeGetStorage(`da_persist_${id}`);
      if (el && saved !== null && saved.trim() !== '') {
        // Automatically discard the old pre-formatted default sample from localStorage
        if (id === 'jsonInput' && saved.includes('"armory": "DevArmory"') && saved.includes('\n')) {
          return;
        }
        el.value = saved;
      }
    });
  }

  // --- 1. JSON Formatter Logic ---
  function formatJson() {
    const raw = dom.jsonInput.value.trim();
    savePersistedFields();
    if (!raw) {
      dom.jsonOutput.value = '';
      dom.jsonStatus.textContent = 'Empty';
      dom.jsonStatus.style.color = 'var(--text-dim)';
      return;
    }

    try {
      const parsed = JSON.parse(raw);
      const indentVal = dom.jsonIndent.value;
      const space = indentVal === 'tab' ? '\t' : parseInt(indentVal, 10);
      dom.jsonOutput.value = JSON.stringify(parsed, null, space);
      dom.jsonStatus.textContent = 'Valid JSON ✓';
      dom.jsonStatus.style.color = 'var(--accent-emerald)';
    } catch (err) {
      dom.jsonOutput.value = err.message;
      dom.jsonStatus.textContent = 'Invalid JSON ✕';
      dom.jsonStatus.style.color = 'var(--accent-rose)';
    }
  }

  function minifyJson() {
    const raw = dom.jsonInput.value.trim();
    savePersistedFields();
    if (!raw) return;
    try {
      const parsed = JSON.parse(raw);
      dom.jsonOutput.value = JSON.stringify(parsed);
      dom.jsonStatus.textContent = 'Minified ✓';
      dom.jsonStatus.style.color = 'var(--accent-emerald)';
    } catch (err) {
      dom.jsonOutput.value = err.message;
      dom.jsonStatus.textContent = 'Invalid JSON ✕';
      dom.jsonStatus.style.color = 'var(--accent-rose)';
    }
  }

  function loadSampleJson() {
    dom.jsonInput.value = '{"armory":"DevArmory","domain":"devarmory.org","toolsCount":31,"offline":true,"features":["JSON Formatter","Visual Diff","cURL to Code","SQL Beautifier","JWT Inspector"],"publisher":{"studio":"Supply4u Studio","url":"https://supply4uapps.com"},"license":"MIT"}';
    formatJson();
  }

  // --- 2. Visual Diff Logic ---
  function computeLineDiff(originalText, modifiedText) {
    const a = originalText.split(/\r?\n/);
    const b = modifiedText.split(/\r?\n/);
    const dp = Array(a.length + 1).fill(null).map(() => Array(b.length + 1).fill(0));

    for (let i = 1; i <= a.length; i++) {
      for (let j = 1; j <= b.length; j++) {
        dp[i][j] = a[i - 1] === b[j - 1] ? dp[i - 1][j - 1] + 1 : Math.max(dp[i - 1][j], dp[i][j - 1]);
      }
    }

    const diff = [];
    let i = a.length, j = b.length;
    while (i > 0 || j > 0) {
      if (i > 0 && j > 0 && a[i - 1] === b[j - 1]) {
        diff.unshift({ type: 'unchanged', text: a[i - 1] });
        i--; j--;
      } else if (j > 0 && (i === 0 || dp[i][j - 1] >= dp[i - 1][j])) {
        diff.unshift({ type: 'added', text: b[j - 1] });
        j--;
      } else if (i > 0 && (j === 0 || dp[i][j - 1] < dp[i - 1][j])) {
        diff.unshift({ type: 'deleted', text: a[i - 1] });
        i--;
      }
    }
    return diff;
  }

  function runDiff() {
    savePersistedFields();
    const orig = dom.diffOriginal.value;
    const mod = dom.diffModified.value;

    if (!orig && !mod) {
      dom.diffOutput.innerHTML = '<div style="padding:24px;text-align:center;color:var(--text-dim);">Enter text above to compute diff.</div>';
      dom.diffSummary.textContent = 'Ready';
      return;
    }

    const diff = computeLineDiff(orig, mod);
    let additions = 0, deletions = 0;
    dom.diffOutput.innerHTML = '';

    diff.forEach(item => {
      if (item.type === 'added') additions++;
      if (item.type === 'deleted') deletions++;
      const line = document.createElement('div');
      line.className = `diff-line ${item.type}`;
      const prefix = item.type === 'added' ? '+ ' : (item.type === 'deleted' ? '- ' : '  ');
      line.innerHTML = `<span class="diff-prefix">${prefix}</span><span>${escapeHtml(item.text) || '&nbsp;'}</span>`;
      dom.diffOutput.appendChild(line);
    });

    dom.diffSummary.textContent = `+${additions} added, -${deletions} deleted`;
  }

  function loadSampleDiff() {
    dom.diffOriginal.value = `{\n  "name": "DevArmory",\n  "version": "1.0",\n  "tools": 10\n}`;
    dom.diffModified.value = `{\n  "name": "DevArmory",\n  "version": "1.2",\n  "tools": 15,\n  "offline": true\n}`;
    runDiff();
    showToast('Loaded sample diff!');
  }

  // --- 3. cURL to Code Converter Logic ---
  function parseCurl(curlCmd) {
    curlCmd = curlCmd.trim().replace(/\\\r?\n/g, ' ');
    let url = '';
    let method = 'GET';
    const headers = {};
    let data = null;

    // Extract URL (quoted or unquoted anywhere in command)
    const urlMatch = curlCmd.match(/['"](https?:\/\/[^'"]+)['"]|(https?:\/\/[^\s'"]+)/i);
    if (urlMatch) url = urlMatch[1] || urlMatch[2];

    // Method
    const methodMatch = curlCmd.match(/(?:-X|--request)\s+([A-Z]+)/i);
    if (methodMatch) method = methodMatch[1].toUpperCase();

    // Headers
    const headerRegex = /(?:-H|--header)\s+(?:'([^']*)'|"([^"]*)")/gi;
    let hMatch;
    while ((hMatch = headerRegex.exec(curlCmd)) !== null) {
      const hStr = hMatch[1] !== undefined ? hMatch[1] : hMatch[2];
      const parts = hStr.split(':');
      if (parts.length >= 2) {
        headers[parts[0].trim()] = parts.slice(1).join(':').trim();
      }
    }

    // Body
    const dataMatch = curlCmd.match(/(?:-d|--data|--data-raw|--data-binary)\s+(?:'([^']*)'|"((?:\\.|[^"\\])*)"|(\S+))/i);
    if (dataMatch) {
      data = dataMatch[1] !== undefined ? dataMatch[1] : (dataMatch[2] !== undefined ? dataMatch[2] : dataMatch[3]);
      if (method === 'GET') method = 'POST';
    }

    return { url, method, headers, data };
  }

  function convertCurl() {
    const raw = dom.curlInput.value.trim();
    savePersistedFields();
    if (!raw) return;

    const parsed = parseCurl(raw);
    const lang = dom.curlTargetLang.value;

    if (lang === 'fetch') {
      dom.curlOutputTitle.textContent = 'JavaScript (fetch)';
      dom.curlOutput.value = `const response = await fetch('${parsed.url || 'https://api.example.com'}', {\n  method: '${parsed.method}',\n  headers: ${JSON.stringify(parsed.headers, null, 4)},\n${parsed.data ? `  body: ${JSON.stringify(parsed.data)}\n` : ''}});\nconst data = await response.json();\nconsole.log(data);`;
    } else if (lang === 'python') {
      dom.curlOutputTitle.textContent = 'Python (requests)';
      dom.curlOutput.value = `import requests\n\nurl = "${parsed.url || 'https://api.example.com'}"\nheaders = ${JSON.stringify(parsed.headers, null, 4)}\n${parsed.data ? `data = ${JSON.stringify(parsed.data)}\n` : ''}\nresponse = requests.${parsed.method.toLowerCase()}(url, headers=headers${parsed.data ? ', data=data' : ''})\nprint(response.json())`;
    } else if (lang === 'go') {
      dom.curlOutputTitle.textContent = 'Go (net/http)';
      const hasBody = Boolean(parsed.data);
      const imports = hasBody ? `\t"fmt"\n\t"io"\n\t"net/http"\n\t"strings"` : `\t"fmt"\n\t"io"\n\t"net/http"`;
      const bodyInit = hasBody ? `\tpayload := strings.NewReader(${JSON.stringify(parsed.data)})\n\treq, _ := http.NewRequest("${parsed.method}", "${parsed.url || 'https://api.example.com'}", payload)` : `\treq, _ := http.NewRequest("${parsed.method}", "${parsed.url || 'https://api.example.com'}", nil)`;
      const hdrs = Object.entries(parsed.headers).map(([k, v]) => `\treq.Header.Set("${k}", "${v}")`).join('\n');
      dom.curlOutput.value = `package main\n\nimport (\n${imports}\n)\n\nfunc main() {\n${bodyInit}\n${hdrs ? hdrs + '\n' : ''}\tres, _ := http.DefaultClient.Do(req)\n\tdefer res.Body.Close()\n\tbody, _ := io.ReadAll(res.Body)\n\tfmt.Println(string(body))\n}`;
    } else if (lang === 'node') {
      dom.curlOutputTitle.textContent = 'Node.js (axios)';
      dom.curlOutput.value = `const axios = require('axios');\n\nconst config = {\n  method: '${parsed.method.toLowerCase()}',\n  url: '${parsed.url || 'https://api.example.com'}',\n  headers: ${JSON.stringify(parsed.headers, null, 4)},\n${parsed.data ? `  data: ${JSON.stringify(parsed.data)}\n` : ''}};\n\naxios(config)\n  .then(res => console.log(res.data))\n  .catch(err => console.error(err));`;
    } else if (lang === 'rust') {
      dom.curlOutputTitle.textContent = 'Rust (reqwest)';
      const hdrs = Object.entries(parsed.headers).map(([k, v]) => `        .header("${k}", "${v}")`).join('\n');
      const bodyLine = parsed.data ? `\n        .body(${JSON.stringify(parsed.data)})` : '';
      dom.curlOutput.value = `use reqwest::Client;\n\n#[tokio::main]\nasync fn main() -> Result<(), reqwest::Error> {\n    let client = Client::new();\n    let res = client\n        .${parsed.method.toLowerCase()}("${parsed.url || 'https://api.example.com'}")${hdrs ? '\n' + hdrs : ''}${bodyLine}\n        .send()\n        .await?\n        .text()\n        .await?;\n    println!("{}", res);\n    Ok(())\n}`;
    } else if (lang === 'php') {
      dom.curlOutputTitle.textContent = 'PHP (cURL)';
      const hdrArr = Object.entries(parsed.headers).map(([k, v]) => `  "${k}: ${v}"`).join(',\n');
      const postBlock = parsed.data ? `curl_setopt($ch, CURLOPT_POSTFIELDS, ${JSON.stringify(parsed.data)});\n` : '';
      const hdrBlock = hdrArr ? `curl_setopt($ch, CURLOPT_HTTPHEADER, [\n${hdrArr}\n]);\n` : '';
      dom.curlOutput.value = `<?php\n$ch = curl_init("${parsed.url || 'https://api.example.com'}");\ncurl_setopt($ch, CURLOPT_RETURNTRANSFER, true);\ncurl_setopt($ch, CURLOPT_CUSTOMREQUEST, "${parsed.method}");\n${hdrBlock}${postBlock}$response = curl_exec($ch);\ncurl_close($ch);\necho $response;\n`;
    }
  }

  function loadSampleCurl() {
    dom.curlInput.value = `curl 'https://api.github.com/repos/octocat/Hello-World' \\\n  -H 'Accept: application/vnd.github.v3+json' \\\n  -H 'User-Agent: DevArmory-App'`;
    convertCurl();
    showToast('Loaded sample cURL request!');
  }

  // --- 4. SQL Formatter Logic ---
  function formatSql() {
    let sql = dom.sqlInput.value.trim();
    savePersistedFields();
    if (!sql) return;

    // Mask single-quoted and double-quoted SQL string literals so keywords inside strings are never modified
    const literals = [];
    sql = sql.replace(/'(?:''|\\.|[^'\\])*'|"(?:""|\\.|[^"\\])*"/g, (m) => {
      const idx = literals.length;
      literals.push(m);
      return `@@SQLLIT_${idx}@@`;
    });

    const keywords = [
      'SELECT', 'FROM', 'WHERE', 'AND', 'OR',
      'LEFT OUTER JOIN', 'RIGHT OUTER JOIN', 'FULL OUTER JOIN',
      'LEFT JOIN', 'RIGHT JOIN', 'INNER JOIN', 'FULL JOIN', 'CROSS JOIN',
      'JOIN', 'ON', 'GROUP BY', 'ORDER BY', 'HAVING', 'LIMIT', 'OFFSET', 'UNION ALL', 'UNION',
      'INSERT INTO', 'VALUES', 'UPDATE', 'SET', 'DELETE FROM', 'CREATE TABLE', 'ALTER TABLE', 'DROP TABLE'
    ];

    // Clean whitespace
    sql = sql.replace(/\s+/g, ' ');

    // Normalize and uppercase keywords
    keywords.forEach(kw => {
      const regex = new RegExp(`\\b${kw}\\b`, 'gi');
      sql = sql.replace(regex, kw);
    });

    // Line breaks before major clauses in one atomic pass (compound joins first to avoid splits)
    sql = sql.replace(/\s+\b(FROM|WHERE|LEFT OUTER JOIN|RIGHT OUTER JOIN|FULL OUTER JOIN|LEFT JOIN|RIGHT JOIN|INNER JOIN|FULL JOIN|CROSS JOIN|JOIN|GROUP BY|ORDER BY|HAVING|LIMIT|OFFSET|UNION ALL|UNION|SET|VALUES)\b/gi, '\n$1');

    // Indent sub-conditions
    sql = sql.replace(/\s+(AND|OR)\b/g, '\n  $1');

    // Restore SQL string literals
    sql = sql.replace(/@@SQLLIT_(\d+)@@/g, (_, idx) => literals[Number(idx)]);

    dom.sqlOutput.value = sql;
    showToast('SQL Formatted!');
  }

  function minifySql() {
    let sql = dom.sqlInput.value.trim();
    savePersistedFields();
    if (!sql) return;
    const literals = [];
    sql = sql.replace(/'(?:''|\\.|[^'\\])*'|"(?:""|\\.|[^"\\])*"/g, (m) => {
      const idx = literals.length;
      literals.push(m);
      return `@@SQLLIT_${idx}@@`;
    });
    sql = sql.replace(/\s+/g, ' ').replace(/\s*([,;()=])\s*/g, '$1');
    sql = sql.replace(/@@SQLLIT_(\d+)@@/g, (_, idx) => literals[Number(idx)]);
    dom.sqlOutput.value = sql;
    showToast('SQL Minified!');
  }

  function loadSampleSql() {
    dom.sqlInput.value = `select u.id, u.email, count(o.id) as order_count, sum(o.total_amount) as total_spent from users u left join orders o on u.id = o.user_id where u.created_at >= '2026-01-01' and u.is_active = 1 group by u.id, u.email having count(o.id) > 5 order by total_spent desc limit 25;`;
    formatSql();
    showToast('Loaded sample SQL query!');
  }

  // --- 5. Markdown Studio Logic ---
  function renderMarkdown() {
    const raw = dom.markdownInput.value;
    savePersistedFields();

    const codeBlocks = [];
    let html = raw.replace(/```([a-z0-9_-]*)\n([\s\S]*?)```/gi, (_, _lang, code) => {
      const idx = codeBlocks.length;
      codeBlocks.push(`<pre><code>${escapeHtml(code)}</code></pre>`);
      return `@@CODEBLOCK_${idx}@@`;
    });

    const inlineCodes = [];
    html = html.replace(/`([^`]+)`/g, (_, c) => {
      const idx = inlineCodes.length;
      inlineCodes.push(`<code>${escapeHtml(c)}</code>`);
      return `@@INLINECODE_${idx}@@`;
    });

    // Escape raw HTML in normal markdown text to prevent DOM XSS while preserving blockquote `>` at line start
    html = html
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/(^|\n)>\s?(.*)/g, '$1@@BLOCKQUOTE_START@@$2')
      .replace(/>/g, '&gt;')
      .replace(/@@BLOCKQUOTE_START@@(.*)/g, '<blockquote>$1</blockquote>');

    html = html
      // Headers
      .replace(/^### (.*$)/gim, '<h3>$1</h3>')
      .replace(/^## (.*$)/gim, '<h2>$1</h2>')
      .replace(/^# (.*$)/gim, '<h1>$1</h1>')
      // Links (safe http/https/mailto/relative only — disallow quotes to prevent attribute breakout)
      .replace(/\[([^[\]]+)\]\((https?:\/\/[^\s)"']+|mailto:[^\s)"']+|\/[^\s)"']*)\)/gi, (_, label, href) => `<a href="${href}" target="_blank" rel="noopener noreferrer">${label}</a>`)
      // Bold & Italic
      .replace(/\*\*(.*?)\*\*/gim, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/gim, '<em>$1</em>')
      // Lists
      .replace(/(?:^\s*[-*]\s+.*(?:\r?\n|$))+/gm, (listBlock) => {
        const items = listBlock.trim().split(/\r?\n/).map(line => line.replace(/^\s*[-*]\s+/, '').trim());
        return `<ul>${items.map(it => `<li>${it}</li>`).join('')}</ul>`;
      })
      // Tables
      .replace(/(?:^\|.+\|\r?\n?)+/gm, (tableBlock) => {
        const rows = tableBlock.trim().split(/\r?\n/);
        const trs = [];
        rows.forEach((row, rIdx) => {
          const cells = row.split('|').slice(1, -1);
          if (cells.length === 0) return;
          if (cells.every(c => /^[\s:-]+$/.test(c))) return;
          const tag = rIdx === 0 ? 'th' : 'td';
          trs.push(`<tr>${cells.map(c => `<${tag}>${c.trim()}</${tag}>`).join('')}</tr>`);
        });
        return trs.length ? `<table>${trs.join('')}</table>` : '';
      })
      // Paragraphs
      .replace(/\n\n/gim, '</p><p>');

    html = `<p>${html}</p>`
      .replace(/@@INLINECODE_(\d+)@@/g, (_, idx) => inlineCodes[Number(idx)])
      .replace(/@@CODEBLOCK_(\d+)@@/g, (_, idx) => codeBlocks[Number(idx)]);
    dom.markdownPreview.innerHTML = html;
  }

  function insertMarkdownTable() {
    const prefix = dom.markdownInput.value.endsWith('\n\n') ? '' : (dom.markdownInput.value.endsWith('\n') ? '\n' : '\n\n');
    const tableTemplate = `${prefix}| Feature | Status | Speed |\n| :--- | :---: | ---: |\n| Visual Diff | ✓ Active | Instant |\n| cURL to Code | ✓ Active | < 1ms |\n| 100% Client-Side | ✓ Protected | Zero Lag |\n\n`;
    dom.markdownInput.value += tableTemplate;
    renderMarkdown();
    showToast('Inserted Markdown Table!');
  }

  function loadSampleMarkdown() {
    dom.markdownInput.value = `# DevArmory (devarmory.org)\n\n> The developer's everyday utility armory. 100% client-side.\n\n### Core Armory Tools\n* **JSON Formatter** — instant beautifier\n* **Visual Diff** — side-by-side comparison\n* **cURL Converter** — translate to fetch/python/go\n\n\`\`\`javascript\nconst armory = "DevArmory";\nconsole.log(\`Ready in \${armory}\`);\n\`\`\`\n\n| Tool | Category | Status |\n|---|---|---|\n| Diff | Code | Ready |\n| SQL | Data | Ready |\n| QR Code | Network | Ready |`;
    renderMarkdown();
  }

  // --- 6. Mock Data Generator Logic ---
  const MOCK_FIRST_NAMES = ['Alex', 'Jordan', 'Taylor', 'Morgan', 'Sam', 'Chris', 'Robin', 'Casey', 'Jesse', 'Riley', 'Jamie'];
  const MOCK_LAST_NAMES = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Miller', 'Davis', 'Wilson', 'Anderson', 'Taylor'];
  const MOCK_PRODUCTS = ['Cloud VPS 4GB', 'Database Instance Small', 'Kubernetes Node', 'Edge Cache Addon', 'Pro Support Plan'];
  const MOCK_STATUSES = ['completed', 'pending', 'processing', 'delivered', 'active'];

  function generateMockData(silent) {
    const schema = dom.mockSchema.value;
    const count = parseInt(dom.mockCount.value, 10) || 10;
    const records = [];

    for (let i = 1; i <= count; i++) {
      if (schema === 'users') {
        const fn = MOCK_FIRST_NAMES[Math.floor(Math.random() * MOCK_FIRST_NAMES.length)];
        const ln = MOCK_LAST_NAMES[Math.floor(Math.random() * MOCK_LAST_NAMES.length)];
        records.push({
          id: `usr_${1000 + i}`,
          name: `${fn} ${ln}`,
          email: `${fn.toLowerCase()}.${ln.toLowerCase()}@example.com`,
          role: i === 1 ? 'admin' : (i % 2 === 0 ? 'engineer' : 'viewer'),
          avatar: `https://api.dicebear.com/7.x/identicon/svg?seed=${fn}${ln}`,
          isActive: Math.random() > 0.2,
          createdAt: new Date(Date.now() - Math.floor(Math.random() * 10000000000)).toISOString()
        });
      } else if (schema === 'products') {
        records.push({
          sku: `SKU-${Math.floor(10000 + Math.random() * 90000)}`,
          title: MOCK_PRODUCTS[Math.floor(Math.random() * MOCK_PRODUCTS.length)],
          price: parseFloat((19.99 + Math.random() * 180).toFixed(2)),
          currency: 'USD',
          stock: Math.floor(Math.random() * 500),
          category: 'Cloud Services'
        });
      } else if (schema === 'orders') {
        records.push({
          orderId: `ORD-${Math.floor(100000 + Math.random() * 900000)}`,
          customer: `${MOCK_FIRST_NAMES[Math.floor(Math.random() * MOCK_FIRST_NAMES.length)]} ${MOCK_LAST_NAMES[Math.floor(Math.random() * MOCK_LAST_NAMES.length)]}`,
          total: parseFloat((25 + Math.random() * 400).toFixed(2)),
          currency: 'USD',
          status: MOCK_STATUSES[Math.floor(Math.random() * MOCK_STATUSES.length)],
          date: new Date(Date.now() - Math.floor(Math.random() * 5000000000)).toISOString().split('T')[0]
        });
      }
    }

    dom.mockOutput.value = JSON.stringify(records, null, 2);
    dom.mockMetaBadge.textContent = `${count} ${schema} generated`;
    if (!silent) showToast(`Generated ${count} mock ${schema}!`);
  }

  function downloadMockJson() {
    const data = dom.mockOutput.value;
    if (!data) return;
    const blob = new Blob([data], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `mock-${dom.mockSchema.value}.json`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    showToast('Downloaded mock data JSON!');
  }

  // --- 7. QR Code & Wi-Fi Logic ---
  function renderQrCode() {
    const mode = dom.qrMode.value;
    let payload;

    if (mode === 'wifi') {
      const ssid = dom.wifiSsid.value || 'HomeNetwork';
      const pass = dom.wifiPass.value || '';
      const enc = dom.wifiEnc.value;
      payload = `WIFI:T:${enc};S:${ssid};P:${pass};;`;
    } else {
      payload = dom.qrText.value || 'https://devarmory.org';
    }

    if (window.QRCode) {
      dom.qrContainer.innerHTML = window.QRCode.generateSVG(payload, {
        size: 200,
        colorDark: '#090d16',
        colorLight: '#ffffff'
      });
    }
  }

  function downloadQrSvg() {
    const svg = dom.qrContainer.innerHTML;
    if (!svg) return;
    const blob = new Blob([svg], { type: 'image/svg+xml' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'devarmory-qrcode.svg';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    showToast('Downloaded QR Code SVG!');
  }

  // --- 8. Color Studio Logic ---
  function hexToRgb(hex) {
    hex = hex.replace(/^#/, '');
    if (hex.length === 3) hex = hex.split('').map(c => c + c).join('');
    if (hex.length !== 6) return null;
    const num = parseInt(hex, 16);
    return { r: (num >> 16) & 255, g: (num >> 8) & 255, b: num & 255 };
  }

  function rgbToHex(r, g, b) {
    return '#' + [r, g, b].map(x => Number(x).toString(16).padStart(2, '0')).join('');
  }

  function rgbToHsl(r, g, b) {
    r /= 255; g /= 255; b /= 255;
    const max = Math.max(r, g, b), min = Math.min(r, g, b);
    let h, s, l = (max + min) / 2;
    if (max === min) h = s = 0;
    else {
      const d = max - min;
      s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
      switch (max) {
        case r: h = (g - b) / d + (g < b ? 6 : 0); break;
        case g: h = (b - r) / d + 2; break;
        case b: h = (r - g) / d + 4; break;
      }
      h /= 6;
    }
    return { h: Math.round(h * 360), s: Math.round(s * 100), l: Math.round(l * 100) };
  }

  function getLuminance(r, g, b) {
    const a = [r, g, b].map(v => {
      v /= 255;
      return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
    });
    return a[0] * 0.2126 + a[1] * 0.7152 + a[2] * 0.0722;
  }

  function getContrastRatio(rgb1, rgb2) {
    const l1 = getLuminance(rgb1.r, rgb1.g, rgb1.b);
    const l2 = getLuminance(rgb2.r, rgb2.g, rgb2.b);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }

  function hslToRgb(h, s, l) {
    h = ((h % 360) + 360) % 360;
    s = Math.max(0, Math.min(100, s)) / 100;
    l = Math.max(0, Math.min(100, l)) / 100;
    const c = (1 - Math.abs(2 * l - 1)) * s;
    const x = c * (1 - Math.abs((h / 60) % 2 - 1));
    const m = l - c / 2;
    let r = 0, g = 0, b = 0;
    if (h < 60) { r = c; g = x; }
    else if (h < 120) { r = x; g = c; }
    else if (h < 180) { g = c; b = x; }
    else if (h < 240) { g = x; b = c; }
    else if (h < 300) { r = x; b = c; }
    else { r = c; b = x; }
    return {
      r: Math.round((r + m) * 255),
      g: Math.round((g + m) * 255),
      b: Math.round((b + m) * 255)
    };
  }

  function updateColorStudio(hex, source = 'picker') {
    const rgb = hexToRgb(hex);
    if (!rgb) return;

    const normHex = rgbToHex(rgb.r, rgb.g, rgb.b);
    dom.nativeColorPicker.value = normHex;
    if (source !== 'hex') dom.colorHex.value = normHex;
    if (source !== 'rgb') dom.colorRgb.value = `rgb(${rgb.r}, ${rgb.g}, ${rgb.b})`;

    const hsl = rgbToHsl(rgb.r, rgb.g, rgb.b);
    if (source !== 'hsl') dom.colorHsl.value = `hsl(${hsl.h}, ${hsl.s}%, ${hsl.l}%)`;

    dom.colorSwatchPreview.style.backgroundColor = normHex;
    dom.colorSwatchPreview.textContent = normHex;
    dom.colorSwatchPreview.style.color = hsl.l > 60 ? '#0b0f17' : '#ffffff';

    const darkRatio = getContrastRatio(rgb, hexToRgb('#07090e'));
    dom.contrastDarkRatio.textContent = darkRatio.toFixed(2) + ' : 1';
    setContrastBadge(dom.badgeDarkAA, darkRatio >= 4.5);
    setContrastBadge(dom.badgeDarkAALarge, darkRatio >= 3.0);
    setContrastBadge(dom.badgeDarkAAA, darkRatio >= 7.0);

    const lightRatio = getContrastRatio(rgb, hexToRgb('#ffffff'));
    dom.contrastLightRatio.textContent = lightRatio.toFixed(2) + ' : 1';
    setContrastBadge(dom.badgeLightAA, lightRatio >= 4.5);
    setContrastBadge(dom.badgeLightAALarge, lightRatio >= 3.0);
    setContrastBadge(dom.badgeLightAAA, lightRatio >= 7.0);
  }

  function setContrastBadge(el, isPass) {
    el.className = `contrast-badge ${isPass ? 'pass' : 'fail'}`;
    const baseText = el.textContent.replace(/[✓✕]/g, '').trim();
    el.textContent = `${baseText} ${isPass ? '✓' : '✕'}`;
  }

  // --- 9. Unix Timestamp Logic ---
  function startLiveEpoch() {
    if (!dom.liveEpoch) return;
    function tick() {
      dom.liveEpoch.textContent = Math.floor(Date.now() / 1000).toString();
    }
    tick();
    setInterval(tick, 1000);
  }

  function convertEpochToDate() {
    let val = dom.epochInput.value.trim();
    if (!val) val = Math.floor(Date.now() / 1000).toString();
    let num = Number(val);
    if (isNaN(num)) { showToast('Enter valid numeric timestamp'); return; }
    const absDigits = val.replace(/^-/, '').split('.')[0].length;
    if (absDigits <= 10) num = num * 1000;
    else if (absDigits >= 16 && absDigits <= 17) num = Math.floor(num / 1000);
    else if (absDigits >= 18) num = Math.floor(num / 1000000);

    const date = new Date(num);
    if (isNaN(date.getTime())) {
      dom.resLocalTime.textContent = 'Invalid timestamp';
      dom.resUtcTime.textContent = 'Invalid timestamp';
      dom.resRelativeTime.textContent = '—';
      return;
    }
    dom.resLocalTime.textContent = date.toLocaleString();
    dom.resUtcTime.textContent = date.toUTCString();
    dom.resRelativeTime.textContent = getRelativeTime(date);
  }

  function convertDateToEpoch() {
    const val = dom.dateInput.value;
    if (!val) return;
    const date = new Date(val);
    const ms = date.getTime();
    if (isNaN(ms)) {
      dom.resEpochSec.textContent = '—';
      dom.resEpochMs.textContent = '—';
      return;
    }
    dom.resEpochSec.textContent = Math.floor(ms / 1000).toString();
    dom.resEpochMs.textContent = ms.toString();
  }

  function getRelativeTime(date) {
    const diff = (Date.now() - date.getTime()) / 1000;
    if (Math.abs(diff) < 60) return 'Just now';
    if (diff > 0) {
      if (diff < 3600) return `${Math.floor(diff / 60)} minutes ago`;
      if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`;
      return `${Math.floor(diff / 86400)} days ago`;
    } else {
      const future = Math.abs(diff);
      if (future < 3600) return `in ${Math.floor(future / 60)} minutes`;
      if (future < 86400) return `in ${Math.floor(future / 3600)} hours`;
      return `in ${Math.floor(future / 86400)} days`;
    }
  }

  // --- 10. Base64 & URL Logic ---
  function base64Encode() {
    try {
      const bytes = new TextEncoder().encode(dom.base64Input.value);
      let bin = '';
      for (let i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
      dom.base64Output.value = btoa(bin);
      showToast('Base64 Encoded!');
    } catch (e) { dom.base64Output.value = 'Error: ' + e.message; }
  }

  function base64Decode() {
    try {
      let b64 = dom.base64Input.value.trim().replace(/-/g, '+').replace(/_/g, '/');
      while (b64.length % 4) b64 += '=';
      const bin = atob(b64);
      const bytes = Uint8Array.from(bin, (ch) => ch.charCodeAt(0));
      dom.base64Output.value = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
      showToast('Base64 Decoded!');
    } catch (_) { dom.base64Output.value = 'Invalid Base64 string'; }
  }

  function urlEncode() {
    dom.base64Output.value = encodeURIComponent(dom.base64Input.value);
    showToast('URL Encoded!');
  }

  function urlDecode() {
    try {
      dom.base64Output.value = decodeURIComponent(dom.base64Input.value);
      showToast('URL Decoded!');
    } catch (e) { dom.base64Output.value = 'Invalid URL encoded string'; }
  }

  // --- 6b. JSON to TypeScript Interface Generator Logic ---
  // Describes every sample seen at one position in the JSON, so all generators agree on
  // which keys are optional (absent from some objects), nullable, or of mixed type.
  function inferShape(samples) {
    const shape = { nullable: false, kinds: [], strings: [], isInt: true, items: null, fields: null };
    const objects = [];
    const elements = [];
    for (const val of samples) {
      if (val === null) {
        shape.nullable = true;
        continue;
      }
      const kind = Array.isArray(val) ? 'array' : typeof val;
      if (!shape.kinds.includes(kind)) shape.kinds.push(kind);
      if (kind === 'string') shape.strings.push(val);
      else if (kind === 'number') shape.isInt = shape.isInt && Number.isInteger(val);
      else if (kind === 'array') for (const x of val) elements.push(x);
      else if (kind === 'object') objects.push(val);
    }
    if (shape.kinds.includes('array')) shape.items = inferShape(elements);
    if (shape.kinds.includes('object')) {
      const byKey = new Map();
      for (const obj of objects) {
        for (const [k, v] of Object.entries(obj)) {
          if (!byKey.has(k)) byKey.set(k, []);
          byKey.get(k).push(v);
        }
      }
      shape.fields = Array.from(byKey, ([key, vals]) => ({
        key,
        optional: vals.length < objects.length,
        shape: inferShape(vals)
      }));
    }
    return shape;
  }

  const isObjectShape = (shape) => shape.kinds.length === 1 && shape.kinds[0] === 'object';

  // Claims a type name, adding a number when different objects would share it.
  function claimTypeName(used, baseName) {
    let name = baseName;
    for (let i = 2; used.has(name); i++) name = `${baseName}${i}`;
    used.add(name);
    return name;
  }

  function jsonToTypeScript(jsonStr, rootName = 'RootObject', mode = 'interface') {
    let parsed;
    try {
      parsed = JSON.parse(jsonStr);
    } catch (err) {
      throw new Error('Invalid JSON: ' + err.message);
    }

    const interfaces = [];
    const generatedByBody = new Map();
    const usedNames = new Set();
    const isType = mode === 'type';

    function toPascalCase(str) {
      if (!str) return 'Item';
      let res = str
        .replace(/[^a-zA-Z0-9]/g, ' ')
        .split(' ')
        .filter(Boolean)
        .map(w => w.charAt(0).toUpperCase() + w.slice(1))
        .join('') || 'Type';
      if (/^[0-9]/.test(res)) res = 'T' + res;
      return res;
    }

    function getType(shape, keyName) {
      if (!shape.kinds.length) return 'any';
      const types = shape.kinds.map(kind => {
        if (kind === 'array') {
          const inner = getType(shape.items, keyName ? keyName.replace(/s$/, '') : 'Item');
          return inner.includes(' | ') ? `(${inner})[]` : `${inner}[]`;
        }
        if (kind === 'object') return parseObject(shape.fields, toPascalCase(keyName || 'Nested'));
        return kind;
      });
      if (shape.nullable) types.push('null');
      return types.join(' | ');
    }

    function parseObject(fields, desiredName, isRoot = false) {
      const lines = fields.map(({ key, optional, shape }) => {
        const safeKey = /^[a-zA-Z_$][a-zA-Z0-9_$]*$/.test(key) ? key : JSON.stringify(key);
        return `  ${safeKey}${optional ? '?' : ''}: ${getType(shape, key)};`;
      });
      const bodySignature = lines.join('\n');
      if (generatedByBody.has(bodySignature)) {
        return generatedByBody.get(bodySignature);
      }
      const finalName = isRoot ? desiredName : claimTypeName(usedNames, desiredName);
      generatedByBody.set(bodySignature, finalName);

      if (isType) {
        interfaces.unshift(`export type ${finalName} = {\n${bodySignature}\n};`);
      } else {
        interfaces.unshift(`export interface ${finalName} {\n${bodySignature}\n}`);
      }
      return finalName;
    }

    const root = inferShape([parsed]);
    const rootType = toPascalCase(rootName);
    usedNames.add(rootType); // the whole document keeps this name, so nothing nested can take it
    if (isObjectShape(root)) {
      parseObject(root.fields, rootType, true);
    } else {
      // "Users" holds User items (getType drops the "s"); "UserProfile" holds UserProfileItem.
      const itemKey = /s$/.test(rootType) ? rootType : `${rootType}Item`;
      interfaces.unshift(`export type ${rootType} = ${getType(root, itemKey)};`);
    }

    return interfaces.join('\n\n');
  }

  function jsonToZod(rawJson, rootName = 'RootObject') {
    const parsed = JSON.parse(rawJson);
    const toPascal = (str) => {
      const cleaned = str.replace(/[^a-zA-Z0-9_]/g, ' ').replace(/(^\w|[A-Z]|\b\w)/g, l => l.toUpperCase()).replace(/\s+/g, '');
      return cleaned || 'Item';
    };
    const formats = [
      [/^[^\s@]+@[^\s@]+\.[^\s@]+$/, '.email()'],
      [/^https?:\/\//, '.url()'],
      [/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i, '.uuid()']
    ];
    function inferKind(kind, shape, indent) {
      const pad = '  '.repeat(indent);
      if (kind === 'string') {
        const format = formats.find(([re]) => shape.strings.every(str => re.test(str)));
        return `z.string()${format ? format[1] : ''}`;
      }
      if (kind === 'number') return shape.isInt ? 'z.number().int()' : 'z.number()';
      if (kind === 'boolean') return 'z.boolean()';
      if (kind === 'array') {
        return `z.array(${shape.items.kinds.length ? inferZod(shape.items, indent) : 'z.unknown()'})`;
      }
      if (!shape.fields.length) return 'z.object({})';
      const inner = shape.fields.map(({ key, optional, shape: field }) => {
        const safeKey = /^[a-zA-Z_$][a-zA-Z0-9_$]*$/.test(key) ? key : JSON.stringify(key);
        return `${pad}  ${safeKey}: ${inferZod(field, indent + 1)}${optional ? '.optional()' : ''},`;
      }).join('\n');
      return `z.object({\n${inner}\n${pad}})`;
    }
    function inferZod(shape, indent) {
      if (!shape.kinds.length) return 'z.null()';
      const types = shape.kinds.map(kind => inferKind(kind, shape, indent));
      const type = types.length > 1 ? `z.union([${types.join(', ')}])` : types[0];
      return shape.nullable ? `${type}.nullable()` : type;
    }
    const cleanRoot = toPascal(rootName);
    return `import { z } from "zod";\n\nexport const ${cleanRoot}Schema = ${inferZod(inferShape([parsed]), 0)};\n\nexport type ${cleanRoot} = z.infer<typeof ${cleanRoot}Schema>;`;
  }

    // JSON keys can be anything ("_id", "class", "2fa"). These helpers turn them into names the
  // target language accepts, without giving two keys in one object the same name.
  const PYTHON_RESERVED = new Set(('False None True and as assert async await break class continue def del elif else ' +
    'except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield ' +
    // Built-in types used in the generated annotations: a field with the same name would hide them.
    'str int float bool list ' +
    // Names Pydantic's BaseModel already uses.
    'model_config model_fields model_computed_fields model_extra model_fields_set model_construct model_copy ' +
    'model_dump model_dump_json model_json_schema model_parametrized_name model_post_init model_rebuild ' +
    'model_validate model_validate_json model_validate_strings ' +
    'copy json dict schema schema_json construct validate parse_obj parse_raw parse_file from_orm update_forward_refs').split(' '));

  const SQL_RESERVED = new Set(('all analyse analyze and any array as asc asymmetric authorization between binary both case ' +
    'cast check collate column concurrently constraint create cross current_date current_role current_time ' +
    'current_timestamp current_user default deferrable desc distinct do else end except false fetch for foreign freeze ' +
    'from full grant group having ilike in initially inner intersect into is isnull join key lateral leading left like ' +
    'limit localtime localtimestamp natural not notnull null offset on only or order outer overlaps placing primary ' +
    'references returning right select session_user similar some symmetric table then to trailing true union unique ' +
    'user using variadic verbose when where window with').split(' '));

  const toCodeSnake = (s) => s.replace(/([a-z0-9])([A-Z])/g, '$1_$2').replace(/[^a-zA-Z0-9_]/g, '_').toLowerCase();

  const toCodePascal = (s, fallback = 'Item') => {
    const words = s.replace(/[^a-zA-Z0-9]+/g, ' ').trim();
    if (!words) return fallback;
    const name = words.split(' ').map((w) => w.charAt(0).toUpperCase() + w.slice(1)).join('');
    return /^[0-9]/.test(name) ? fallback + name : name;
  };

  const pythonName = (key) => {
    const name = toCodeSnake(key).replace(/^_+/, '') || 'field';
    if (/^[0-9]/.test(name)) return `field_${name}`;
    return PYTHON_RESERVED.has(name) ? `${name}_` : name;
  };

  // Gives every key its own name. A key that already is a good name keeps it.
  function assignNames(keys, toName, separator) {
    const names = new Map();
    const used = new Set();
    const ordered = [...keys.filter((k) => toName(k) === k), ...keys.filter((k) => toName(k) !== k)];
    for (const key of ordered) {
      const base = toName(key);
      let name = base;
      for (let i = 2; used.has(name); i++) name = `${base}${separator}${i}`;
      used.add(name);
      names.set(key, name);
    }
    return names;
  }

  // Characters Go's encoding/json accepts in a struct tag name.
  const goTagName = (key) => /^[\p{L}\p{N}!#$%&()*+\-./:;<=>?@[\]^_{|}~ ]+$/u.test(key);

  function jsonToGoStruct(rawJson, rootName = 'RootObject') {
    const parsed = JSON.parse(rawJson);
    const structs = [];
    const usedNames = new Set();
    const generated = new Map();
    function inferGo(shape, name, isRoot = false) {
      if (shape.kinds.length !== 1) return 'any';
      const kind = shape.kinds[0];
      if (kind === 'string') return 'string';
      if (kind === 'boolean') return 'bool';
      if (kind === 'number') return shape.isInt ? 'int64' : 'float64';
      if (kind === 'array') return '[]' + inferGoRef(shape.items, name.replace(/s$/, '') || 'Item');
      const names = assignNames(shape.fields.map((f) => f.key), (key) => toCodePascal(key, 'Field'), '');
      const fields = shape.fields.map(({ key, optional, shape: field }) => {
        if (!goTagName(key)) return `\t// Skipped ${JSON.stringify(key)}: Go cannot match this key with a struct tag.`;
        const fName = names.get(key);
        const fType = inferGoRef(field, fName, optional);
        const tag = `${key}${optional ? ',omitempty' : key === '-' ? ',' : ''}`;
        return `\t${fName} ${fType} \`json:"${tag}"\``;
      }).join('\n');
      const baseName = toCodePascal(name);
      const signature = `${baseName}\n${fields}`;
      if (!isRoot && generated.has(signature)) return generated.get(signature);
      const sName = isRoot ? baseName : claimTypeName(usedNames, baseName);
      generated.set(signature, sName);
      structs.unshift(`type ${sName} struct {\n${fields}\n}`);
      return sName;
    }
    // Values that can be absent or null need a pointer; slices and any already have nil.
    function inferGoRef(shape, name, optional = false, isRoot = false) {
      const type = inferGo(shape, name, isRoot);
      const needsPointer = (optional || shape.nullable) && type !== 'any' && !type.startsWith('[]');
      return needsPointer ? `*${type}` : type;
    }
    const root = inferShape([parsed]);
    const isRootList = !!root.items;
    const top = isRootList ? root.items : root;
    const topIsObject = isObjectShape(top);
    if (topIsObject) usedNames.add(toCodePascal(rootName));
    const rootType = (isRootList ? '[]' : '') + inferGoRef(top, rootName, false, topIsObject);
    if (structs.length) return `package main\n\n${structs.join('\n\n')}`;
    return `type ${toCodePascal(rootName)} ${rootType}`;
  }

  function jsonToPydantic(rawJson, rootName = 'RootObject') {
    const parsed = JSON.parse(rawJson);
    const models = [];
    const usedNames = new Set(['Any', 'Optional', 'Union', 'BaseModel', 'Field', 'None', 'True', 'False']); // imported names
    const generated = new Map();
    function inferPyKind(kind, shape, name, isRoot) {
      if (kind === 'string') return 'str';
      if (kind === 'boolean') return 'bool';
      if (kind === 'number') return shape.isInt ? 'int' : 'float';
      if (kind === 'array') {
        return `list[${shape.items.kinds.length ? inferPy(shape.items, name.replace(/s$/, '') || 'Item') : 'Any'}]`;
      }
      const names = assignNames(shape.fields.map((f) => f.key), pythonName, '_');
      const fields = shape.fields.map(({ key, optional, shape: field }) => {
        const pyKey = names.get(key);
        const pyType = inferPy(field, key, optional);
        const hasDefault = optional || !field.kinds.length;
        if (pyKey !== key) return `    ${pyKey}: ${pyType} = Field(${hasDefault ? 'default=None, ' : ''}alias=${JSON.stringify(key)})`;
        return `    ${pyKey}: ${pyType}${hasDefault ? ' = None' : ''}`;
      }).join('\n') || '    pass';
      const baseName = toCodePascal(name);
      const signature = `${baseName}\n${fields}`;
      if (!isRoot && generated.has(signature)) return generated.get(signature);
      const cName = isRoot ? baseName : claimTypeName(usedNames, baseName);
      generated.set(signature, cName);
      models.push(`class ${cName}(BaseModel):\n${fields}`);
      return cName;
    }
    function inferPy(shape, name, optional = false, isRoot = false) {
      if (!shape.kinds.length) return 'Optional[Any]';
      const types = shape.kinds.map(kind => inferPyKind(kind, shape, name, isRoot));
      const type = types.length > 1 ? `Union[${types.join(', ')}]` : types[0];
      return optional || shape.nullable ? `Optional[${type}]` : type;
    }
    const root = inferShape([parsed]);
    // An array of objects at the root is named after the root itself, not its singular.
    const isRootList = !!(root.items && root.items.kinds.length);
    const top = isRootList ? root.items : root;
    const topHasObject = !!top.fields;
    if (topHasObject) usedNames.add(toCodePascal(rootName));
    const topType = inferPy(top, rootName, false, topHasObject);
    const rootType = isRootList ? `list[${topType}]` : topType;
    if (models.length) {
      const body = models.join('\n\n');
      const typing = body.includes('Union[') ? 'Any, Optional, Union' : 'Any, Optional';
      return `from typing import ${typing}\nfrom pydantic import BaseModel, Field\n\n${body}`;
    }
    return `# Primitive JSON value: ${rootType}`;
  }

  function jsonToSqlTable(rawJson, rootName = 'RootObject') {
    const parsed = JSON.parse(rawJson);
    const quote = (name) => (/^[a-z_][a-z0-9_]*$/.test(name) && !SQL_RESERVED.has(name) ? name : `"${name}"`);
    const tableName = quote(toCodeSnake(rootName) || 'items');
    const root = inferShape(Array.isArray(parsed) ? parsed : [parsed]);
    if (!root.fields) {
      return `-- Provide a JSON object or array of objects to generate CREATE TABLE`;
    }
    const names = assignNames(root.fields.map((f) => f.key), (key) => toCodeSnake(key) || 'field', '_');
    const cols = root.fields.map(({ key, optional, shape }) => {
      const col = names.get(key);
      const required = !optional && !shape.nullable;
      let sqlType = 'TEXT';
      let notNull = required;
      if (shape.items || shape.fields) {
        sqlType = 'JSONB';
        notNull = false;
      } else if (shape.kinds.length === 1) {
        const kind = shape.kinds[0];
        if (kind === 'boolean') sqlType = 'BOOLEAN';
        else if (kind === 'number') sqlType = shape.isInt ? 'INTEGER' : 'DOUBLE PRECISION';
        else if (shape.strings.every(str => str.length <= 255)) sqlType = 'VARCHAR(255)';
      }
      if (notNull) sqlType += ' NOT NULL';
      if (col === 'id' && required) sqlType += ' PRIMARY KEY';
      return `  ${quote(col)} ${sqlType}`;
    });
    return `CREATE TABLE ${tableName} (\n${cols.join(',\n')}\n);`;
  }

  const TS_MODE_NAMES = { zod: 'Zod Schema', go: 'Go Struct', pydantic: 'Pydantic Model', sql: 'SQL Table' };

  function updateTsLabels() {
    const name = TS_MODE_NAMES[dom.tsMode && dom.tsMode.value] || 'TypeScript';
    if (dom.btnGenTs) dom.btnGenTs.textContent = `Generate ${name}`;
    if (dom.btnCopyTs) dom.btnCopyTs.textContent = `📋 Copy ${name}`;
    if (dom.tsOutputTitle) dom.tsOutputTitle.textContent = `Generated ${name === 'TypeScript' ? 'TypeScript Types' : name}`;
  }

  function generateTypeScript() {
    if (!dom.tsJsonInput) return;
    updateTsLabels();
    const raw = dom.tsJsonInput.value.trim();
    if (!raw) {
      dom.tsOutput.value = '';
      if (dom.tsStatus) dom.tsStatus.textContent = 'Please enter JSON';
      return;
    }
    const rootName = (dom.tsRootName && dom.tsRootName.value.trim()) || 'RootObject';
    const mode = (dom.tsMode && dom.tsMode.value) || 'interface';

    try {
      let code;
      if (mode === 'zod') code = jsonToZod(raw, rootName);
      else if (mode === 'go') code = jsonToGoStruct(raw, rootName);
      else if (mode === 'pydantic') code = jsonToPydantic(raw, rootName);
      else if (mode === 'sql') code = jsonToSqlTable(raw, rootName);
      else code = jsonToTypeScript(raw, rootName, mode);
      dom.tsOutput.value = code;
      const labels = { zod: 'Valid Zod schema generated', go: 'Valid Go struct generated', pydantic: 'Valid Pydantic model generated', sql: 'Valid SQL CREATE TABLE generated' };
      if (dom.tsStatus) dom.tsStatus.textContent = labels[mode] || 'Valid TypeScript generated';
    } catch (e) {
      dom.tsOutput.value = '// Error generating schema:\n// ' + e.message;
      if (dom.tsStatus) dom.tsStatus.textContent = 'Invalid JSON syntax';
    }
  }

  function loadSampleTs(silent) {
    if (!dom.tsJsonInput) return;
    dom.tsJsonInput.value = JSON.stringify({
      id: "usr_99812",
      name: "Alex Rivera",
      email: "alex.rivera@devarmory.org",
      roles: ["engineer", "admin"],
      settings: {
        theme: "dark",
        notifications: true,
        refreshIntervalMs: 5000
      },
      tags: ["security", "typescript"]
    }, null, 2);
    if (dom.tsRootName) dom.tsRootName.value = "UserProfile";
    generateTypeScript();
    if (!silent) showToast('Sample JSON loaded!');
  }

  // --- Drag and Drop File Loader ---
  function setupDragAndDrop(textarea, onLoaded) {
    if (!textarea) return;

    ['dragenter', 'dragover'].forEach(eventName => {
      textarea.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        textarea.classList.add('drag-over');
      });
    });

    ['dragleave', 'drop'].forEach(eventName => {
      textarea.addEventListener(eventName, (e) => {
        e.preventDefault();
        e.stopPropagation();
        textarea.classList.remove('drag-over');
      });
    });

    textarea.addEventListener('drop', (e) => {
      const files = e.dataTransfer && e.dataTransfer.files;
      if (!files || files.length === 0) return;
      const file = files[0];
      const reader = new FileReader();
      reader.onload = (event) => {
        textarea.value = event.target.result;
        showToast(`Loaded ${file.name} (${(file.size / 1024).toFixed(1)} KB)`);
        if (typeof onLoaded === 'function') onLoaded(event.target.result, file.name);
      };
      reader.onerror = () => {
        showToast(`Failed to read ${file.name}`);
      };
      reader.readAsText(file);
    });
  }

  // --- 11. Cron Explainer Logic ---
  window.setCron = function (expr) {
    dom.cronInput.value = expr;
    explainCron();
  };

  function matchCronField(val, field, isDow = false) {
    if (field === '*') return true;
    return field.split(',').some(part => {
      let step = 1;
      if (part.includes('/')) {
        const [rangePart, stepStr] = part.split('/');
        part = rangePart;
        step = parseInt(stepStr, 10) || 1;
      }
      if (part === '*') return val % step === 0;
      if (part.includes('-')) {
        let [start, end] = String(part).split('-').map(n => parseInt(n, 10));
        if (isDow && end === 7) end = 7;
        const checkVal = (isDow && val === 0 && end === 7) ? 7 : val;
        return checkVal >= start && checkVal <= end && (checkVal - start) % step === 0;
      }
      const target = parseInt(String(part), 10);
      if (isDow && target === 7 && val === 0) return true;
      return val === target;
    });
  }

  function explainCron() {
    const expr = dom.cronInput.value.trim();
    const parts = expr.split(/\s+/);
    if (parts.length < 5) {
      dom.cronMeaning.textContent = 'Invalid expression (needs 5 fields: min hour day month weekday)';
      dom.cronUpcoming.innerHTML = '';
      return;
    }

    const [min, hr, domField, mon, dow] = parts;
    const DOW_NAMES = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const MON_NAMES = ['', 'January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];

    let desc = 'Runs ';
    if (min.startsWith('*/')) {
      desc += `every ${min.slice(2)} minutes`;
    } else if (min === '*') {
      desc += 'every minute';
    } else if (min === '0' && hr === '0') {
      desc += 'at midnight (00:00)';
    } else if (min === '0' && hr === '*') {
      desc += 'at minute 0 of every hour';
    } else if (hr !== '*' && !hr.includes('/') && !hr.includes(',') && !hr.includes('-')) {
      desc += `at ${hr.padStart(2, '0')}:${min.padStart(2, '0')} UTC`;
    } else {
      desc += `at minute ${min}`;
    }

    if (hr.startsWith('*/')) desc += ` past every ${hr.slice(2)} hours`;
    else if (hr !== '*' && (min.startsWith('*/') || min === '*')) desc += ` during hour ${hr}`;

    if (domField !== '*') {
      desc += domField.startsWith('*/') ? `, every ${domField.slice(2)} days` : `, on day ${domField} of the month`;
    }
    if (mon !== '*') {
      const mNum = parseInt(mon, 10);
      desc += MON_NAMES[mNum] ? ` in ${MON_NAMES[mNum]}` : ` in month ${mon}`;
    }
    if (dow !== '*') {
      if (dow === '1-5') desc += ', Monday through Friday';
      else if (dow === '0,6' || dow === '6,0') desc += ', on weekends';
      else if (DOW_NAMES[parseInt(dow, 10)]) desc += `, every ${DOW_NAMES[parseInt(dow, 10)]}`;
      else desc += `, on day-of-week ${dow}`;
    }

    dom.cronMeaning.textContent = desc;

    const upcoming = [];
    const cursor = new Date();
    cursor.setUTCSeconds(0, 0);
    cursor.setUTCMinutes(cursor.getUTCMinutes() + 1);

    let iterations = 0;
    const maxIterations = 525600; // 1 year in minutes
    while (upcoming.length < 5 && iterations < maxIterations) {
      iterations++;
      const cMin = cursor.getUTCMinutes();
      const cHr = cursor.getUTCHours();
      const cDom = cursor.getUTCDate();
      const cMon = cursor.getUTCMonth() + 1;
      const cDow = cursor.getUTCDay();

      if (
        matchCronField(cMin, min) &&
        matchCronField(cHr, hr) &&
        matchCronField(cDom, domField) &&
        matchCronField(cMon, mon) &&
        matchCronField(cDow, dow, true)
      ) {
        upcoming.push(`• ${cursor.toUTCString().replace('GMT', 'UTC')}`);
      }
      cursor.setUTCMinutes(cursor.getUTCMinutes() + 1);
    }

    dom.cronUpcoming.innerHTML = upcoming.length
      ? upcoming.map(t => `<div>${t}</div>`).join('')
      : '<div>No matching execution found within the next year</div>';
  }

  // --- 12. JWT Inspector Logic ---
  function decodeBase64UrlUtf8(str) {
    let base64 = str.replace(/-/g, '+').replace(/_/g, '/');
    while (base64.length % 4) base64 += '=';
    const binary = atob(base64);
    const bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return new TextDecoder().decode(bytes);
  }

  function decodeJwt() {
    const token = dom.jwtInput.value.trim().replace(/^Bearer\s+/i, '').trim();
    if (!token) return;
    const parts = token.split('.');
    if (parts.length < 2) {
      dom.jwtHeader.value = 'Invalid JWT format (needs at least header and payload)';
      dom.jwtPayload.value = '';
      dom.jwtExpBadge.textContent = 'Invalid Format';
      dom.jwtExpBadge.style.color = 'var(--accent-rose)';
      return;
    }

    try {
      const headerDecoded = JSON.parse(decodeBase64UrlUtf8(parts[0]));
      const payloadDecoded = JSON.parse(decodeBase64UrlUtf8(parts[1]));
      dom.jwtHeader.value = JSON.stringify(headerDecoded, null, 2);
      dom.jwtPayload.value = JSON.stringify(payloadDecoded, null, 2);

      if (payloadDecoded.exp) {
        const expMs = payloadDecoded.exp * 1000;
        const isExpired = Date.now() > expMs;
        const expDate = new Date(expMs).toLocaleString();
        dom.jwtExpBadge.textContent = isExpired ? `Expired (${expDate})` : `Active (expires ${expDate})`;
        dom.jwtExpBadge.style.color = isExpired ? 'var(--accent-rose)' : 'var(--accent-emerald)';
      } else {
        dom.jwtExpBadge.textContent = 'Valid Claims (No exp)';
        dom.jwtExpBadge.style.color = 'var(--accent-cyan)';
      }
    } catch (err) {
      dom.jwtHeader.value = 'Error decoding token: ' + err.message;
      dom.jwtPayload.value = '';
      dom.jwtExpBadge.textContent = 'Invalid Token';
      dom.jwtExpBadge.style.color = 'var(--accent-rose)';
    }
  }

  function loadSampleJwt() {
    dom.jwtInput.value = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkFsZXggTW9yZ2FuIiwicm9sZSI6ImVuZ2luZWVyIiwiaWF0IjoxNTE2MjM5MDIyLCJleHAiOjE3OTk5OTk5OTl9.4z9a6z8G_sample_signature_not_verified';
    decodeJwt();
  }

  // --- 13. UUID & Hash Generator Logic ---
  function generateUuids(silent) {
    const count = parseInt(dom.uuidCount.value, 10) || 1;
    const list = [];
    for (let i = 0; i < count; i++) {
      list.push(crypto.randomUUID ? crypto.randomUUID() : fakeUuid());
    }
    dom.uuidOutput.value = list.join('\n');
    if (!silent) showToast(`Generated ${count} UUID(s)!`);
  }

  function fakeUuid() {
    return 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
      const r = Math.random() * 16 | 0, v = c === 'x' ? r : (r & 0x3 | 0x8);
      return v.toString(16);
    });
  }

  async function generateHashes() {
    const text = dom.hashInput.value;
    if (!text) { dom.hashSha256.textContent = '—'; dom.hashSha1.textContent = '—'; return; }
    const encoder = new TextEncoder();
    const data = encoder.encode(text);
    const hashBuffer256 = await crypto.subtle.digest('SHA-256', data);
    dom.hashSha256.textContent = Array.from(new Uint8Array(hashBuffer256)).map(b => b.toString(16).padStart(2, '0')).join('');

    try {
      const hashBuffer1 = await crypto.subtle.digest('SHA-1', data);
      dom.hashSha1.textContent = Array.from(new Uint8Array(hashBuffer1)).map(b => b.toString(16).padStart(2, '0')).join('');
    } catch (_) { dom.hashSha1.textContent = 'SHA-1 unavailable'; }
  }

  // --- 14. Regex Sandbox Logic ---
  function testRegex() {
    const pattern = dom.regexPattern.value;
    const flags = dom.regexFlags.value;
    const text = dom.regexInput.value;
    savePersistedFields();

    if (!pattern) { dom.regexOutput.textContent = text; dom.regexCount.textContent = '0 matches'; return; }

    try {
      const re = new RegExp(pattern, flags);
      const isGlobal = re.global;
      let count = 0;
      let lastIdx = 0;
      let outHtml = '';
      let match;

      if (isGlobal) {
        while ((match = re.exec(text)) !== null) {
          count++;
          outHtml += escapeHtml(text.slice(lastIdx, match.index));
          outHtml += `<mark style="background:rgba(56,189,248,0.35);color:#fff;border-radius:2px;padding:0 2px;">${escapeHtml(match[0])}</mark>`;
          lastIdx = match.index + match[0].length;
          if (match[0].length === 0) {
            re.lastIndex++;
            if (re.lastIndex > text.length) break;
          }
        }
        outHtml += escapeHtml(text.slice(lastIdx));
      } else {
        match = re.exec(text);
        if (match) {
          count = 1;
          outHtml = escapeHtml(text.slice(0, match.index)) +
            `<mark style="background:rgba(56,189,248,0.35);color:#fff;border-radius:2px;padding:0 2px;">${escapeHtml(match[0])}</mark>` +
            escapeHtml(text.slice(match.index + match[0].length));
        } else {
          outHtml = escapeHtml(text);
        }
      }

      dom.regexCount.textContent = `${count} match${count === 1 ? '' : 'es'}`;
      dom.regexOutput.innerHTML = outHtml;
    } catch (err) {
      dom.regexCount.textContent = 'Syntax error';
      dom.regexOutput.innerHTML = `<span style="color:var(--accent-rose);">${escapeHtml(err.message)}</span>`;
    }
  }

  function escapeHtml(str) {
    return str.replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[m]);
  }

  // --- 15. Git Search Logic ---
  function filterGit() {
    const query = dom.gitSearch.value.toLowerCase().trim();
    document.querySelectorAll('.cheat-row').forEach(row => {
      const tags = row.getAttribute('data-tags') || '';
      const text = row.textContent.toLowerCase();
      row.style.display = (!query || tags.includes(query) || text.includes(query)) ? 'flex' : 'none';
    });
  }

  // --- Shortcuts Modal ---
  function openShortcuts() {
    dom.shortcutsModalBackdrop.classList.add('open');
  }
  function closeShortcuts() {
    dom.shortcutsModalBackdrop.classList.remove('open');
  }

  // --- Setup Event Listeners ---
  function setupEvents() {
    // Navigation items (preserve Cmd/Ctrl/middle-click for opening dedicated SEO pages in a new tab)
    dom.sidebarNav.addEventListener('click', (e) => {
      const star = e.target.closest('.star-btn');
      if (star) {
        e.preventDefault();
        e.stopPropagation();
        togglePinTool(star.getAttribute('data-tool'));
        return;
      }
      const item = e.target.closest('.nav-item');
      if (item) {
        if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
        e.preventDefault();
        selectTool(item.getAttribute('data-tool'));
      }
    });

    // Hash routing
    window.addEventListener('hashchange', handleHashChange);

    // Search / Command Palette
    dom.searchBoxTrigger.addEventListener('click', openCommandPalette);

    // Global Keydown (Cmd+K, Cmd+Enter, Escape, ?)
    window.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        dom.commandPaletteBackdrop.classList.contains('open') ? closeCommandPalette() : openCommandPalette();
      }
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') {
        e.preventDefault();
        const activePanel = document.querySelector('.tool-panel.active');
        const activeId = activePanel ? activePanel.id.replace('panel-', '') : 'json';
        const actions = {
          json: formatJson,
          diff: runDiff,
          curl: convertCurl,
          sql: formatSql,
          markdown: renderMarkdown,
          base64: base64Encode,
          ts: generateTypeScript,
          mock: generateMockData,
          qr: renderQrCode,
          epoch: convertEpochToDate,
          cron: explainCron,
          jwt: decodeJwt,
          hash: () => { generateUuids(); void generateHashes(); },
          regex: testRegex
        };
        if (actions[activeId]) actions[activeId]();
      }
      if (e.key === '?' && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) {
        e.preventDefault();
        dom.shortcutsModalBackdrop.classList.contains('open') ? closeShortcuts() : openShortcuts();
      }
      if (e.key === 'Escape') {
        closeCommandPalette();
        closeShortcuts();
      }
    });

    // Shortcuts modal button
    dom.shortcutsBtn.addEventListener('click', openShortcuts);
    dom.closeShortcutsBtn.addEventListener('click', closeShortcuts);
    dom.shortcutsModalBackdrop.addEventListener('click', (e) => {
      if (e.target === dom.shortcutsModalBackdrop) closeShortcuts();
    });

    // Palette search
    dom.paletteSearchInput.addEventListener('input', (e) => filterPalette(e.target.value));
    dom.paletteSearchInput.addEventListener('keydown', (e) => {
      const items = dom.paletteResultsList.querySelectorAll('.palette-item');
      if (items.length === 0) return;

      if (e.key === 'ArrowDown') {
        e.preventDefault();
        paletteSelectedIndex = (paletteSelectedIndex + 1) % items.length;
        items.forEach((it, idx) => it.classList.toggle('active', idx === paletteSelectedIndex));
        items[paletteSelectedIndex].scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        paletteSelectedIndex = (paletteSelectedIndex - 1 + items.length) % items.length;
        items.forEach((it, idx) => it.classList.toggle('active', idx === paletteSelectedIndex));
        items[paletteSelectedIndex].scrollIntoView({ block: 'nearest' });
      } else if (e.key === 'Enter') {
        e.preventDefault();
        if (filteredTools[paletteSelectedIndex]) {
          selectTool(filteredTools[paletteSelectedIndex].id);
          closeCommandPalette();
        }
      }
    });

    dom.commandPaletteBackdrop.addEventListener('click', (e) => {
      if (e.target === dom.commandPaletteBackdrop) closeCommandPalette();
    });

    dom.cycleAdBtn.addEventListener('click', rotateAd);

    const on = (el, ev, fn) => { if (el) el.addEventListener(ev, fn); };

    // JSON events
    on(dom.btnFormatJson, 'click', formatJson);
    on(dom.jsonInput, 'input', formatJson);
    on(dom.btnMinifyJson, 'click', minifyJson);
    on(dom.btnSampleJson, 'click', loadSampleJson);
    on(dom.btnClearJson, 'click', () => { dom.jsonInput.value = ''; dom.jsonOutput.value = ''; dom.jsonStatus.textContent = 'Cleared'; savePersistedFields(); });
    on(dom.btnCopyJson, 'click', () => copyText(dom.jsonOutput.value));
    on(dom.jsonIndent, 'change', formatJson);
    on(dom.btnShareJson, 'click', () => {
      if (!dom.jsonInput.value.trim()) { showToast('Please enter or format JSON first'); return; }
      copyShareUrl('json', { t: 'json', data: dom.jsonInput.value });
    });

    // Diff events
    on(dom.btnRunDiff, 'click', runDiff);
    on(dom.btnSampleDiff, 'click', loadSampleDiff);
    on(dom.btnClearDiff, 'click', () => { dom.diffOriginal.value = ''; dom.diffModified.value = ''; dom.diffOutput.innerHTML = ''; dom.diffSummary.textContent = 'Cleared'; savePersistedFields(); });
    on(dom.btnShareDiff, 'click', () => {
      if (!dom.diffOriginal.value.trim() && !dom.diffModified.value.trim()) { showToast('Please enter code to diff first'); return; }
      copyShareUrl('diff', { t: 'diff', orig: dom.diffOriginal.value, mod: dom.diffModified.value });
    });

    // cURL events
    on(dom.btnConvertCurl, 'click', convertCurl);
    on(dom.btnSampleCurl, 'click', loadSampleCurl);
    on(dom.btnClearCurl, 'click', () => { dom.curlInput.value = ''; dom.curlOutput.value = ''; savePersistedFields(); });
    on(dom.btnCopyCurl, 'click', () => copyText(dom.curlOutput.value));
    on(dom.curlTargetLang, 'change', convertCurl);
    on(dom.btnShareCurl, 'click', () => {
      if (!dom.curlInput.value.trim()) { showToast('Please enter cURL command first'); return; }
      copyShareUrl('curl', { t: 'curl', data: dom.curlInput.value, lang: dom.curlTargetLang ? dom.curlTargetLang.value : 'fetch' });
    });

    // SQL events
    on(dom.btnFormatSql, 'click', formatSql);
    on(dom.btnMinifySql, 'click', minifySql);
    on(dom.btnSampleSql, 'click', loadSampleSql);
    on(dom.btnClearSql, 'click', () => { dom.sqlInput.value = ''; dom.sqlOutput.value = ''; savePersistedFields(); });
    on(dom.btnCopySql, 'click', () => copyText(dom.sqlOutput.value));
    on(dom.btnShareSql, 'click', () => {
      if (!dom.sqlInput.value.trim()) { showToast('Please enter SQL query first'); return; }
      copyShareUrl('sql', { t: 'sql', data: dom.sqlInput.value });
    });

    // Markdown events
    on(dom.markdownInput, 'input', renderMarkdown);
    on(dom.btnInsertTable, 'click', insertMarkdownTable);
    on(dom.btnSampleMarkdown, 'click', loadSampleMarkdown);
    on(dom.btnClearMarkdown, 'click', () => { dom.markdownInput.value = ''; renderMarkdown(); });
    on(dom.btnCopyMarkdown, 'click', () => copyText(dom.markdownInput.value));
    on(dom.btnCopyHtml, 'click', () => copyText(dom.markdownPreview.innerHTML));

    // Mock Data events
    on(dom.btnGenMock, 'click', () => generateMockData());
    on(dom.btnCopyMock, 'click', () => copyText(dom.mockOutput.value));
    on(dom.btnDownloadMock, 'click', downloadMockJson);

    // QR Code events
    on(dom.qrMode, 'change', () => {
      const isWifi = dom.qrMode.value === 'wifi';
      dom.qrInputWifi.style.display = isWifi ? 'flex' : 'none';
      dom.qrInputStandard.style.display = isWifi ? 'none' : 'block';
      renderQrCode();
    });
    on(dom.qrText, 'input', renderQrCode);
    on(dom.wifiSsid, 'input', renderQrCode);
    on(dom.wifiPass, 'input', renderQrCode);
    on(dom.wifiEnc, 'change', renderQrCode);
    on(dom.btnRenderQr, 'click', renderQrCode);
    on(dom.btnDownloadQr, 'click', downloadQrSvg);
    on(dom.btnCopyQr, 'click', () => copyText(dom.qrContainer.innerHTML));

    // Color events
    on(dom.nativeColorPicker, 'input', (e) => updateColorStudio(e.target.value, 'picker'));
    on(dom.colorHex, 'input', (e) => updateColorStudio(e.target.value, 'hex'));
    on(dom.colorHex, 'blur', (e) => updateColorStudio(e.target.value, 'picker'));
    on(dom.colorRgb, 'input', (e) => {
      const m = e.target.value.match(/(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})/);
      if (m) {
        const r = Math.min(255, parseInt(m[1], 10));
        const g = Math.min(255, parseInt(m[2], 10));
        const b = Math.min(255, parseInt(m[3], 10));
        updateColorStudio(rgbToHex(r, g, b), 'rgb');
      }
    });
    on(dom.colorHsl, 'input', (e) => {
      const m = e.target.value.match(/(\d{1,3})\s*,\s*(\d{1,3})%?\s*,\s*(\d{1,3})%?/);
      if (m) {
        const rgb = hslToRgb(parseInt(m[1], 10), parseInt(m[2], 10), parseInt(m[3], 10));
        updateColorStudio(rgbToHex(rgb.r, rgb.g, rgb.b), 'hsl');
      }
    });
    on(dom.btnShareColors, 'click', () => {
      copyShareUrl('colors', { t: 'colors', hex: dom.colorHex.value });
    });

    // Epoch events
    on(dom.btnConvertEpoch, 'click', convertEpochToDate);
    on(dom.btnConvertDate, 'click', convertDateToEpoch);
    on(dom.btnCopyLiveEpoch, 'click', () => copyText(dom.liveEpoch.textContent));

    // Base64 events
    on(dom.btnBase64Encode, 'click', base64Encode);
    on(dom.btnBase64Decode, 'click', base64Decode);
    on(dom.btnUrlEncode, 'click', urlEncode);
    on(dom.btnUrlDecode, 'click', urlDecode);
    on(dom.btnCopyBase64, 'click', () => copyText(dom.base64Output.value));

    // TypeScript / Zod events
    on(dom.btnGenTs, 'click', generateTypeScript);
    on(dom.tsJsonInput, 'input', generateTypeScript);
    on(dom.btnSampleTs, 'click', () => loadSampleTs());
    on(dom.btnClearTs, 'click', () => {
      dom.tsJsonInput.value = '';
      dom.tsOutput.value = '';
      if (dom.tsStatus) dom.tsStatus.textContent = 'Cleared';
    });
    on(dom.btnCopyTs, 'click', () => copyText(dom.tsOutput.value));
    on(dom.tsMode, 'change', generateTypeScript);
    on(dom.tsRootName, 'input', generateTypeScript);
    on(dom.btnShareTs, 'click', () => {
      if (!dom.tsJsonInput.value.trim()) { showToast('Please enter JSON first'); return; }
      copyShareUrl('ts', {
        t: 'ts',
        data: dom.tsJsonInput.value,
        root: dom.tsRootName.value,
        mode: dom.tsMode.value
      });
    });

    // Drag & Drop File Handlers across editors
    setupDragAndDrop(dom.jsonInput, () => formatJson());
    setupDragAndDrop(dom.diffOriginal, () => runDiff());
    setupDragAndDrop(dom.diffModified, () => runDiff());
    setupDragAndDrop(dom.sqlInput, () => formatSql());
    setupDragAndDrop(dom.curlInput, () => convertCurl());
    setupDragAndDrop(dom.markdownInput, () => renderMarkdown());
    setupDragAndDrop(dom.tsJsonInput, () => generateTypeScript());

    // Cron events
    on(dom.btnExplainCron, 'click', explainCron);
    on(dom.cronInput, 'input', explainCron);
    on(dom.btnShareCron, 'click', () => {
      if (!dom.cronInput || !dom.cronInput.value.trim()) { showToast('Enter a cron expression first'); return; }
      copyShareUrl('cron', { t: 'cron', expr: dom.cronInput.value.trim() });
    });

    // JWT events
    on(dom.btnDecodeJwt, 'click', decodeJwt);
    on(dom.jwtInput, 'input', decodeJwt);
    on(dom.btnSampleJwt, 'click', loadSampleJwt);

    // UUID & Hash events
    on(dom.btnGenUuid, 'click', () => generateUuids());
    on(dom.btnCopyUuid, 'click', () => copyText(dom.uuidOutput.value));
    on(dom.btnGenHash, 'click', generateHashes);
    on(dom.hashInput, 'input', generateHashes);

    // Regex events
    on(dom.regexPattern, 'input', testRegex);
    on(dom.regexFlags, 'input', testRegex);
    on(dom.regexInput, 'input', testRegex);
    on(dom.btnShareRegex, 'click', () => {
      if (!dom.regexPattern || !dom.regexPattern.value.trim()) { showToast('Enter a regex pattern first'); return; }
      copyShareUrl('regex', {
        t: 'regex',
        pattern: dom.regexPattern.value,
        flags: dom.regexFlags ? dom.regexFlags.value : 'gi',
        text: dom.regexInput ? dom.regexInput.value : ''
      });
    });

    // Git search
    on(dom.gitSearch, 'input', filterGit);

    // CSV/YAML share button
    on(document.getElementById('btnShareCsv'), 'click', () => {
      const inEl = document.getElementById('csvInput');
      const modeEl = document.getElementById('csvModeSelect');
      if (!inEl || !inEl.value.trim()) { showToast('Enter data to share first'); return; }
      copyShareUrl('csv', { t: 'csv', mode: modeEl ? modeEl.value : 'json2csv', data: inEl.value });
    });

    // PWA Install prompt
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      window.deferredPrompt = e;
      dom.installPwaBtn.style.display = 'inline-flex';
    });

    dom.installPwaBtn.addEventListener('click', async () => {
      if (window.deferredPrompt) {
        window.deferredPrompt.prompt();
        const { outcome } = await window.deferredPrompt.userChoice;
        if (outcome === 'accepted') dom.installPwaBtn.style.display = 'none';
        window.deferredPrompt = null;
      }
    });

    // Sidebar footer links
    document.querySelectorAll('.sidebar-footer-link[data-tool]').forEach(link => {
      link.addEventListener('click', (e) => {
        const tid = link.getAttribute('data-tool');
        if (tid) {
          e.preventDefault();
          selectTool(tid);
        }
      });
    });

    // Top bar Hub & Cheatsheets links (MV3 CSP-safe event listeners instead of inline onclick)
    document.querySelectorAll('a[data-top-nav]').forEach(link => {
      link.addEventListener('click', (e) => {
        if (window.location.protocol !== 'chrome-extension:' && (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0)) {
          return;
        }
        e.preventDefault();
        const target = link.getAttribute('data-top-nav');
        if (target) {
          window.location.hash = '#/' + target;
        }
      });
    });

    // Delegated MV3 CSP-safe click handlers for sample triggers, cron presets, git cheats, and external ad CTAs
    document.addEventListener('click', (e) => {
      const target = e.target instanceof Element ? e.target : null;
      if (!target) return;

      const clickProxy = target.closest('[data-click-id]');
      if (clickProxy) {
        document.getElementById(clickProxy.getAttribute('data-click-id'))?.click();
        return;
      }

      const sampleBtn = target.closest('[data-sample-action]');
      if (sampleBtn) {
        const kind = sampleBtn.getAttribute('data-sample-action');
        if (kind === 'epoch' && dom.epochInput) {
          dom.epochInput.value = String(Math.floor(Date.now() / 1000));
          convertEpochToDate();
        } else if (kind === 'base64' && dom.base64Input) {
          dom.base64Input.value = 'https://devarmory.org/api/v1/convert?format=json&mode=live';
          base64Encode();
        }
        return;
      }

      const cronBtn = target.closest('[data-cron-preset]');
      if (cronBtn) {
        window.setCron(cronBtn.getAttribute('data-cron-preset'));
        return;
      }

      const copyEl = target.closest('[data-copy-text]');
      if (copyEl) {
        window.copyText(copyEl.getAttribute('data-copy-text'));
        return;
      }

      const openUrlEl = target.closest('[data-open-url]');
      if (openUrlEl) {
        const url = openUrlEl.getAttribute('data-open-url');
        if (url) window.open(url, '_blank', 'noopener,noreferrer');
      }
    });

    // Brand logo & title home link
    const brandLink = document.getElementById('brandLink');
    if (brandLink) {
      brandLink.addEventListener('click', (e) => {
        if (window.location.protocol !== 'chrome-extension:' && window.location.pathname !== '/' && window.location.pathname !== '/index.html') {
          return; // Follow real href="/" back to Home Hub
        }
        e.preventDefault();
        selectTool('hub', false);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
    }

    // Cookie consent banner logic
    const cookieBanner = document.getElementById('cookieBanner');
    const acceptCookiesBtn = document.getElementById('acceptCookiesBtn');
    const cookiePrivacyLink = document.getElementById('cookieBannerPrivacyLink');
    if (cookiePrivacyLink) {
      cookiePrivacyLink.addEventListener('click', (e) => {
        e.preventDefault();
        selectTool('privacy');
      });
    }
    if (cookieBanner && acceptCookiesBtn) {
      if (!safeGetStorage('da_cookie_consent')) {
        cookieBanner.style.display = 'flex';
      }
      acceptCookiesBtn.addEventListener('click', () => {
        safeSetStorage('da_cookie_consent', 'true');
        cookieBanner.style.display = 'none';
        showToast('Cookie preferences saved');
      });
    }

    // Register Offline PWA Service Worker
    if (window.location.protocol !== 'chrome-extension:' && typeof navigator !== 'undefined' && 'serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').then((reg) => {
        if (reg && typeof reg.update === 'function') void reg.update();
      }).catch(() => {});
    }
  }

  function initMobileDrawer() {
    const sidebar = document.querySelector('aside.sidebar');
    const header = sidebar?.querySelector('.sidebar-header');
    if (!sidebar || !header || header.querySelector('.mobile-menu-toggle')) return;

    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'mobile-menu-toggle';
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-label', 'Toggle tools menu');
    btn.textContent = '☰ Tools';
    header.appendChild(btn);

    function setOpen(open) {
      sidebar.classList.toggle('mobile-open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.textContent = open ? '✕ Close' : '☰ Tools';
    }

    btn.addEventListener('click', () => {
      setOpen(!sidebar.classList.contains('mobile-open'));
    });

    sidebar.addEventListener('click', (e) => {
      if (window.innerWidth > 900) return;
      if (e.target.closest('.nav-item') && !e.target.closest('.pin-star')) {
        setOpen(false);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      } else if (e.target.closest('.brand')) {
        setOpen(false);
      }
    });
  }

  // --- Bootstrap ---
  window.addEventListener('DOMContentLoaded', () => {
    initMobileDrawer();
    setupEvents();
    renderPinnedSection();
    restorePersistedFields();
    startLiveEpoch();

    const rawHash = window.location.hash.replace('#/', '').trim();
    const initialHash = rawHash.split('?')[0];
    if (window.location.protocol !== 'chrome-extension:' && initialHash && !/[?&]share=/.test(window.location.hash)) {
      const legacy = document.querySelector(`a[data-tool="${initialHash}"][href^="/"]`);
      const legacyPath = legacy && legacy.getAttribute('href');
      if (legacyPath && legacyPath !== window.location.pathname) {
        window.location.replace(legacyPath);
        return;
      }
    }
    if (initialHash && TOOLS.some(t => t.id === initialHash)) {
      selectTool(initialHash, false);
    } else {
      // Check if the page pre-rendered an active panel (e.g. dedicated SEO landing pages)
      const preActivePanel = document.querySelector('.tool-panel.active');
      const preActiveId = preActivePanel && preActivePanel.id ? preActivePanel.id.replace('panel-', '') : null;
      if (preActiveId && TOOLS.some(t => t.id === preActiveId)) {
        selectTool(preActiveId, false);
      } else {
        selectTool('hub', false);
      }
    }

    const preset = window.__DA_PRESET__ || null;
    if (preset) {
      if (preset.tsMode && dom.tsMode) dom.tsMode.value = preset.tsMode;
      updateTsLabels();
      if (preset.curlLang && dom.curlTargetLang) dom.curlTargetLang.value = preset.curlLang;
      if (preset.cronExpr && dom.cronInput) dom.cronInput.value = preset.cronExpr;
      if (preset.regexPattern !== undefined && dom.regexPattern) dom.regexPattern.value = preset.regexPattern;
      if (preset.regexFlags !== undefined && dom.regexFlags) dom.regexFlags.value = preset.regexFlags;
      if (preset.regexInput !== undefined && dom.regexInput) dom.regexInput.value = preset.regexInput;
    }

    const loadedShare = checkAndLoadSharedPayload();
    muteStartupToasts = true; // tools fill in sample data on load; don't pop a message for that
    if (!loadedShare) {
      if (dom.jsonInput) { if (!dom.jsonInput.value) loadSampleJson(); else formatJson(); }
      if (dom.diffOriginal) { if (!dom.diffOriginal.value) loadSampleDiff(); else runDiff(); }
      if (dom.curlInput) { if (!dom.curlInput.value) loadSampleCurl(); else convertCurl(); }
      if (dom.sqlInput) { if (!dom.sqlInput.value) loadSampleSql(); else formatSql(); }
      if (dom.markdownInput) { if (!dom.markdownInput.value) loadSampleMarkdown(); else renderMarkdown(); }
      if (dom.tsJsonInput) { if (!dom.tsJsonInput.value) loadSampleTs(true); else generateTypeScript(); }
      if (dom.jwtInput) { if (!dom.jwtInput.value) loadSampleJwt(); else decodeJwt(); }
    }
    if (dom.mockOutput) generateMockData(true);
    if (dom.qrContainer) renderQrCode();
    if (!loadedShare && dom.colorHex) updateColorStudio('#38bdf8');
    if (dom.epochInput) convertEpochToDate();
    if (dom.cronInput) explainCron();
    if (dom.uuidOutput) generateUuids(true);
    if (dom.regexPattern) testRegex();
    muteStartupToasts = false;

    if (dom.dateInput) {
      const now = new Date();
      now.setMinutes(now.getMinutes() - now.getTimezoneOffset());
      dom.dateInput.value = now.toISOString().slice(0, 16);
    }

    initCsvConverter();
    if (preset && preset.csvMode) {
      const mEl = document.getElementById('csvModeSelect');
      const iEl = document.getElementById('csvInput');
      const bEl = document.getElementById('btnConvertCsv');
      if (mEl) mEl.value = preset.csvMode;
      if (preset.csvInput && iEl) iEl.value = preset.csvInput;
      if (bEl) bEl.click();
    }
    initImageCompressor();
    initPasswordGenerator();
  });

  // --- 16. JSON <-> CSV / YAML Converter ---
  function initCsvConverter() {
    const modeEl = document.getElementById('csvModeSelect');
    const delimEl = document.getElementById('csvDelimiterSelect');
    const inEl = document.getElementById('csvInput');
    const outEl = document.getElementById('csvOutput');
    const statusEl = document.getElementById('csvStatus');
    if (!inEl || !outEl) return;

    function parseCsvRows(text, delim) {
      const rows = [];
      let row = [], val = '', inQuotes = false;
      for (let i = 0; i < text.length; i++) {
        const ch = text[i], next = text[i + 1];
        if (inQuotes) {
          if (ch === '"' && next === '"') { val += '"'; i++; }
          else if (ch === '"') inQuotes = false;
          else val += ch;
        } else {
          if (ch === '"') inQuotes = true;
          else if (ch === delim) { row.push(val); val = ''; }
          else if (ch === '\r' && next === '\n') { row.push(val); rows.push(row); row = []; val = ''; i++; }
          else if (ch === '\n' || ch === '\r') { row.push(val); rows.push(row); row = []; val = ''; }
          else val += ch;
        }
      }
      if (val.length > 0 || row.length > 0) { row.push(val); rows.push(row); }
      return rows.filter(r => r.some(c => c.trim() !== ''));
    }

    function toYaml(val, indent = 0) {
      const pad = '  '.repeat(indent);
      if (val === null) return 'null';
      if (typeof val === 'number' || typeof val === 'boolean') return String(val);
      if (typeof val === 'string') {
        if (/[:#\-\n"']|^\s|\s$/.test(val) || val === '') return JSON.stringify(val);
        return val;
      }
      if (Array.isArray(val)) {
        if (!val.length) return '[]';
        return val.map(item => {
          if (item && typeof item === 'object' && !Array.isArray(item)) {
            const entries = Object.entries(item);
            if (!entries.length) return `${pad}- {}`;
            return entries.map(([k, v], idx) => {
              const prefix = idx === 0 ? `${pad}- ` : `${pad}  `;
              const sub = (v && typeof v === 'object') ? `\n${toYaml(v, indent + 2)}` : ` ${toYaml(v, indent + 2)}`;
              return `${prefix}${k}:${sub}`;
            }).join('\n');
          }
          return `${pad}- ${toYaml(item, indent + 1)}`;
        }).join('\n');
      }
      const entries = Object.entries(val);
      if (!entries.length) return '{}';
      return entries.map(([k, v]) => {
        if (v && typeof v === 'object' && ((Array.isArray(v) && v.length) || (!Array.isArray(v) && Object.keys(v).length))) {
          return `${pad}${k}:\n${toYaml(v, indent + 1)}`;
        }
        return `${pad}${k}: ${toYaml(v, indent + 1)}`;
      }).join('\n');
    }

    function parseSimpleYaml(text) {
      const lines = text.split(/\r?\n/).filter(l => l.trim() && !l.trim().startsWith('#'));
      function parseVal(s) {
        const t = s.trim();
        if (t === 'true') return true;
        if (t === 'false') return false;
        if (t === 'null' || t === '~') return null;
        if (/^-?\d+(\.\d+)?$/.test(t)) return Number(t);
        if ((t.startsWith('"') && t.endsWith('"')) || (t.startsWith("'") && t.endsWith("'"))) return t.slice(1, -1);
        return t;
      }
      function parseBlock(idx, minIndent) {
        const first = lines[idx];
        const isArray = first.trim().startsWith('- ');
        const res = isArray ? [] : {};
        while (idx < lines.length) {
          const line = lines[idx];
          const indent = line.search(/\S/);
          if (indent < minIndent) break;
          const trimmed = line.trim();
          if (isArray) {
            if (!trimmed.startsWith('- ')) break;
            const rest = trimmed.slice(2);
            const colon = rest.indexOf(':');
            if (colon !== -1 && !rest.startsWith('"')) {
              const obj = {};
              const k = rest.slice(0, colon).trim();
              const v = rest.slice(colon + 1).trim();
              obj[k] = v ? parseVal(v) : null;
              idx++;
              while (idx < lines.length && lines[idx].search(/\S/) > indent) {
                const sub = lines[idx].trim();
                const sc = sub.indexOf(':');
                if (sc !== -1) { obj[sub.slice(0, sc).trim()] = parseVal(sub.slice(sc + 1)); }
                idx++;
              }
              res.push(obj);
            } else {
              res.push(parseVal(rest));
              idx++;
            }
          } else {
            const colon = trimmed.indexOf(':');
            if (colon === -1) { idx++; continue; }
            const k = trimmed.slice(0, colon).trim();
            const v = trimmed.slice(colon + 1).trim();
            idx++;
            if (v) {
              res[k] = parseVal(v);
            } else if (idx < lines.length && lines[idx].search(/\S/) > indent) {
              const child = parseBlock(idx, lines[idx].search(/\S/));
              res[k] = child.val;
              idx = child.nextIdx;
            } else {
              res[k] = null;
            }
          }
        }
        return { val: res, nextIdx: idx };
      }
      if (!lines.length) return {};
      return parseBlock(0, lines[0].search(/\S/)).val;
    }

    function convertCsv() {
      const mode = modeEl.value;
      const delim = delimEl.value === '\\t' ? '\t' : delimEl.value;
      const raw = inEl.value.trim();
      if (!raw) { outEl.value = ''; statusEl.textContent = ''; return; }
      try {
        if (mode === 'json2csv') {
          let data = JSON.parse(raw);
          if (!Array.isArray(data)) data = [data];
          const headers = Array.from(new Set(data.flatMap(o => (o && typeof o === 'object') ? Object.keys(o) : [])));
          const esc = (v) => {
            const s = v === null || v === undefined ? '' : (typeof v === 'object' ? JSON.stringify(v) : String(v));
            return (s.includes(delim) || s.includes('"') || s.includes('\n')) ? `"${s.replace(/"/g, '""')}"` : s;
          };
          const lines = [headers.map(esc).join(delim), ...data.map(r => headers.map(h => esc(r?.[h])).join(delim))];
          outEl.value = lines.join('\n');
          statusEl.textContent = `Converted ${data.length} row(s) to CSV.`;
          statusEl.style.color = 'var(--accent)';
        } else if (mode === 'csv2json') {
          const rows = parseCsvRows(raw, delim);
          if (rows.length < 2) {
            statusEl.textContent = 'Error: Need a header row and at least one data row.';
            statusEl.style.color = '#f87171';
            return;
          }
          const headers = rows[0].map(h => h.trim());
          /** @type {Array<Record<string, unknown>>} */
          const objs = [];
          for (const r of rows.slice(1)) {
            const obj = {};
            headers.forEach((h, i) => {
              const v = (r[i] ?? '').trim();
              if (v === 'true') obj[h] = true;
              else if (v === 'false') obj[h] = false;
              else if (v !== '' && !Number.isNaN(Number(v))) obj[h] = Number(v);
              else obj[h] = v;
            });
            objs.push(obj);
          }
          outEl.value = JSON.stringify(objs, null, 2);
          statusEl.textContent = `Converted ${objs.length} CSV row(s) to JSON.`;
          statusEl.style.color = 'var(--accent)';
        } else if (mode === 'json2yaml') {
          const data = JSON.parse(raw);
          outEl.value = toYaml(data);
          statusEl.textContent = 'Converted JSON to YAML.';
          statusEl.style.color = 'var(--accent)';
        } else if (mode === 'yaml2json') {
          const data = parseSimpleYaml(raw);
          outEl.value = JSON.stringify(data, null, 2);
          statusEl.textContent = 'Converted YAML to JSON.';
          statusEl.style.color = 'var(--accent)';
        }
      } catch (err) {
        statusEl.textContent = `Error: ${err.message}`;
        statusEl.style.color = '#f87171';
      }
    }

    function loadSample() {
      inEl.value = JSON.stringify([
        { id: 1, name: 'DevArmory', category: 'Developer Tools', free: true },
        { id: 2, name: 'LandlordProof', category: 'Property Inspection', free: true },
        { id: 3, name: 'SubWire Pro', category: 'Car Audio', free: true }
      ], null, 2);
      convertCsv();
    }

    document.getElementById('btnConvertCsv')?.addEventListener('click', convertCsv);
    modeEl?.addEventListener('change', convertCsv);
    delimEl?.addEventListener('change', convertCsv);
    document.getElementById('btnSampleCsv')?.addEventListener('click', loadSample);
    document.getElementById('btnSwapCsv')?.addEventListener('click', () => {
      const swapMap = { json2csv: 'csv2json', csv2json: 'json2csv', json2yaml: 'yaml2json', yaml2json: 'json2yaml' };
      modeEl.value = swapMap[modeEl.value] || 'json2csv';
      if (outEl.value.trim()) inEl.value = outEl.value;
      convertCsv();
    });
    document.getElementById('btnCopyCsv')?.addEventListener('click', () => copyText(outEl.value));
    document.getElementById('btnDownloadCsv')?.addEventListener('click', () => {
      if (!outEl.value) return;
      const extMap = { json2csv: 'csv', csv2json: 'json', json2yaml: 'yaml', yaml2json: 'json' };
      const ext = extMap[modeEl.value] || 'txt';
      const blob = new Blob([outEl.value], { type: 'text/plain' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `devarmory-converted.${ext}`;
      a.click();
    });

    if (!inEl.value) loadSample(); else convertCsv();
  }

  // --- 17. Image Compressor & WebP/PNG Converter ---
  function initImageCompressor() {
    const fileIn = document.getElementById('imgFileInput');
    const dropZone = document.getElementById('imgDropZone');
    const formatEl = document.getElementById('imgFormatSelect');
    const qualEl = document.getElementById('imgQualityRange');
    const qualVal = document.getElementById('imgQualityVal');
    const maxWEl = document.getElementById('imgMaxWidth');
    const statsEl = document.getElementById('imgStats');
    const previewWrap = document.getElementById('imgPreviewWrap');
    const previewImg = document.getElementById('imgPreview');
    const dlBtn = document.getElementById('btnDownloadImg');
    if (!fileIn || !dropZone) return;

    let loadedImg = null;
    let origBytes = 0;
    let origName = 'image';
    let outBlobUrl = null;

    function fmtBytes(b) {
      if (b < 1024) return `${b} B`;
      if (b < 1024 * 1024) return `${(b / 1024).toFixed(1)} KB`;
      return `${(b / (1024 * 1024)).toFixed(2)} MB`;
    }

    function compressCurrent() {
      if (!loadedImg) return;
      const mime = formatEl.value;
      const quality = Number(qualEl.value) / 100;
      const maxW = parseInt(maxWEl.value, 10);
      let w = loadedImg.naturalWidth, h = loadedImg.naturalHeight;
      if (maxW > 0 && w > maxW) {
        h = Math.round(h * (maxW / w));
        w = maxW;
      }
      const canvas = document.createElement('canvas');
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext('2d');
      ctx.drawImage(loadedImg, 0, 0, w, h);
      canvas.toBlob((blob) => {
        if (!blob) return;
        if (outBlobUrl) URL.revokeObjectURL(outBlobUrl);
        outBlobUrl = URL.createObjectURL(blob);
        previewImg.src = outBlobUrl;
        previewWrap.style.display = 'block';
        dlBtn.disabled = false;
        const pct = origBytes > 0 ? Math.round(((origBytes - blob.size) / origBytes) * 100) : 0;
        const sign = pct >= 0 ? `-${pct}% smaller` : `+${Math.abs(pct)}% larger`;
        statsEl.textContent = `${w}×${h}px • Original: ${fmtBytes(origBytes)} → Compressed: ${fmtBytes(blob.size)} (${sign})`;
        statsEl.style.color = 'var(--accent)';
      }, mime, quality);
    }

    function handleFile(file) {
      if (!file || !file.type.startsWith('image/')) return;
      origBytes = file.size;
      origName = file.name.replace(/\.[^.]+$/, '');
      const reader = new FileReader();
      reader.onload = (e) => {
        const img = new Image();
        img.onload = () => {
          loadedImg = img;
          compressCurrent();
        };
        if (typeof e.target?.result === 'string') {
          img.src = e.target.result;
        }
      };
      reader.readAsDataURL(file);
    }

    qualEl?.addEventListener('input', () => { qualVal.textContent = `${qualEl.value}%`; });
    fileIn.addEventListener('change', (e) => handleFile(e.target.files?.[0]));
    dropZone.addEventListener('click', () => fileIn.click());
    dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.style.borderColor = 'var(--accent)'; });
    dropZone.addEventListener('dragleave', () => { dropZone.style.borderColor = 'var(--border)'; });
    dropZone.addEventListener('drop', (e) => {
      e.preventDefault();
      dropZone.style.borderColor = 'var(--border)';
      handleFile(e.dataTransfer?.files?.[0]);
    });
    document.getElementById('btnCompressImg')?.addEventListener('click', compressCurrent);
    formatEl?.addEventListener('change', compressCurrent);
    dlBtn?.addEventListener('click', () => {
      if (!outBlobUrl) return;
      const ext = formatEl.value === 'image/webp' ? 'webp' : (formatEl.value === 'image/png' ? 'png' : 'jpg');
      const a = document.createElement('a');
      a.href = outBlobUrl;
      a.download = `${origName}-compressed.${ext}`;
      a.click();
    });
  }

  // --- 18. Password & API Key Generator ---
  function initPasswordGenerator() {
    const modeEl = document.getElementById('passModeSelect');
    const lenEl = document.getElementById('passLengthRange');
    const lenVal = document.getElementById('passLengthVal');
    const upEl = document.getElementById('passUpper');
    const lowEl = document.getElementById('passLower');
    const numEl = document.getElementById('passNums');
    const symEl = document.getElementById('passSyms');
    const outEl = document.getElementById('passOutput');
    const entEl = document.getElementById('passEntropy');
    if (!outEl || !modeEl) return;

    const WORDS = ['amber','anchor','atlas','beacon','binary','breeze','canyon','cipher','cobalt','comet','copper','crisp','delta','drift','ember','falcon','fjord','forge','frost','galaxy','granite','harbor','horizon','indigo','ionic','jasper','kernel','lantern','lunar','matrix','meadow','meteor','nebula','nimbus','obsidian','orbit','oxygen','pebble','photon','pixel','prism','pulse','quantum','quartz','radar','raven','ridge','ripple','rocket','saffron','signal','silver','solar','spark','sphere','sprint','summit','timber','titan','vector','velvet','vertex','vortex','zenith'];

    function randInt(max) {
      const arr = new Uint32Array(1);
      const limit = Math.floor(0x100000000 / max) * max;
      let r;
      do { crypto.getRandomValues(arr); r = arr[0]; } while (r >= limit);
      return r % max;
    }

    function genOne() {
      const mode = modeEl.value;
      const len = Number(lenEl.value);
      if (mode === 'apikey') {
        const bytes = new Uint8Array(Math.max(16, Math.ceil(len / 2)));
        crypto.getRandomValues(bytes);
        return { val: Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('').slice(0, len * 2), bits: bytes.length * 8 };
      }
      if (mode === 'base64') {
        const bytes = new Uint8Array(Math.max(16, len));
        crypto.getRandomValues(bytes);
        const b64 = btoa(String.fromCharCode(...bytes)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
        return { val: b64.slice(0, len), bits: Math.round(len * 6) };
      }
      if (mode === 'passphrase') {
        const count = Math.max(4, Math.min(8, Math.round(len / 5)));
        const words = Array.from({ length: count }, () => WORDS[randInt(WORDS.length)]);
        return { val: words.join('-'), bits: Math.round(count * Math.log2(WORDS.length)) };
      }
      let pool = '';
      if (upEl.checked) pool += 'ABCDEFGHJKLMNPQRSTUVWXYZ';
      if (lowEl.checked) pool += 'abcdefghijkmnopqrstuvwxyz';
      if (numEl.checked) pool += '23456789';
      if (symEl.checked) pool += '!@#$%^&*()-_=+[]{}';
      if (!pool) pool = 'abcdefghijkmnopqrstuvwxyz23456789';
      const chars = Array.from({ length: len }, () => pool[randInt(pool.length)]);
      return { val: chars.join(''), bits: Math.round(len * Math.log2(pool.length)) };
    }

    function renderBatch(count) {
      const items = Array.from({ length: count }, genOne);
      outEl.value = items.map(i => i.val).join('\n');
      const bits = items[0].bits;
      const rating = bits >= 100 ? 'Very Strong' : (bits >= 70 ? 'Strong' : 'Moderate');
      entEl.textContent = `Entropy: ~${bits} bits (${rating}) • Generated locally via crypto.getRandomValues()`;
      entEl.style.color = 'var(--accent)';
    }

    lenEl?.addEventListener('input', () => { lenVal.textContent = lenEl.value; renderBatch(1); });
    [modeEl, upEl, lowEl, numEl, symEl].forEach(el => el?.addEventListener('change', () => renderBatch(1)));
    document.getElementById('btnGenPass')?.addEventListener('click', () => renderBatch(1));
    document.getElementById('btnGenBatchPass')?.addEventListener('click', () => renderBatch(5));
    document.getElementById('btnCopyPass')?.addEventListener('click', () => copyText(outEl.value));
    renderBatch(1);
  }

  // Subtle in-tool Stripe tip nudge beside Copy Result buttons
  (function injectToolTipNudge() {
    if (typeof document === 'undefined') return;
    var STRIPE_URL = 'https://buy.stripe.com/9B6bIT7iP8ot0bf6c90Fi00';
    var copyBtns = document.querySelectorAll('[id^="btnCopy"], #cssGenCopyBtn');
    copyBtns.forEach(function (btn) {
      var parent = btn.parentElement;
      if (!parent || parent.querySelector('.da-tip-nudge')) return;
      var a = document.createElement('a');
      a.href = STRIPE_URL;
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
      a.className = 'da-tip-nudge';
      a.title = 'Support DevArmory with a voluntary tip';
      a.textContent = 'Saved time? ☕ Tip';
      btn.insertAdjacentElement('afterend', a);
    });
  })();

  // Expose pure converter & sanitizer hooks for zero-dependency automated testing (node --test)
  window.__DA_TEST__ = {
    parseCurl,
    jsonToTypeScript,
    jsonToZod,
    jsonToGoStruct,
    jsonToPydantic,
    jsonToSqlTable,
    matchCronField,
    hexToRgb,
    rgbToHex,
    rgbToHsl,
    renderMarkdown,
    base64Encode,
    base64Decode,
    formatSql,
    dom
  };

})();
