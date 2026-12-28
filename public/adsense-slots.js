/* Supply4u: adds up to three Google AdSense units (top, middle, bottom) inside the main
   text of content pages. Auto ads still run as well. Empty units stay hidden until Google fills them. */
(function () {
  const win = /** @type {Window & { __s4uAdSlots?: boolean, adsbygoogle?: unknown[] }} */ (window);
  if (win.__s4uAdSlots) return;
  win.__s4uAdSlots = true;

  const CLIENT = 'ca-pub-5958114804850433';
  /** @type {Record<string, string>} */
  const SLOTS = { top: '9095040083', mid: '9027204431', bottom: '5547832264' };
  const TEXT = /^(P|H2|H3|UL|OL|SECTION|TABLE|FIGURE|BLOCKQUOTE|DETAILS)$/;

  // No manual units on app screens, download pages, or legal pages.
  const SKIP = /(^|\/)(app|get|privacy|terms|cookies|delete-account)(\.html|\/|$)/i;

  function css() {
    const s = document.createElement('style');
    s.textContent =
      '.s4u-ad{margin:28px auto;max-width:980px;width:100%;clear:both;text-align:center}' +
      '.s4u-ad-label{display:none;font:600 10px/1.4 system-ui,-apple-system,sans-serif;letter-spacing:.08em;text-transform:uppercase;opacity:.5;margin-bottom:6px}' +
      '.s4u-ad:has(ins[data-ad-status="filled"]) .s4u-ad-label{display:block}' +
      '.s4u-ad:has(ins[data-ad-status="unfilled"]){display:none}';
    document.head.appendChild(s);
  }

  /** @param {string} name */
  function unit(name) {
    const box = document.createElement('div');
    box.className = 's4u-ad s4u-ad-' + name;
    const label = document.createElement('div');
    label.className = 's4u-ad-label';
    label.textContent = 'Advertisement';
    const ins = document.createElement('ins');
    ins.className = 'adsbygoogle';
    ins.style.display = 'block';
    ins.setAttribute('data-ad-client', CLIENT);
    ins.setAttribute('data-ad-slot', SLOTS[name]);
    ins.setAttribute('data-ad-format', 'auto');
    ins.setAttribute('data-full-width-responsive', 'true');
    box.appendChild(label);
    box.appendChild(ins);
    return box;
  }

  /** @param {Element} el */
  function blocksOf(el) {
    return Array.from(el.children).filter((c) => TEXT.test(c.tagName));
  }

  // The element that holds most of the page's text, skipping headers, nav, footers and forms.
  function textBody() {
    const scope = document.querySelector('main') || document.querySelector('article') || document.body;
    const list = [scope, ...Array.from(scope.querySelectorAll('div,section,article'))];
    /** @type {Element | null} */
    let best = null;
    let bestCount = 0;
    for (let i = 0; i < list.length; i++) {
      const el = list[i];
      if (el.closest('header,nav,footer,aside,form,[role=navigation]')) continue;
      const n = blocksOf(el).length;
      if (n > bestCount) { best = el; bestCount = n; }
    }
    return bestCount >= 2 ? best : null;
  }

  function run() {
    // Units with an invalid "auto" slot ID never fill; take them out.
    const bad = document.querySelectorAll('ins.adsbygoogle[data-ad-slot="auto"]');
    for (let b = 0; b < bad.length; b++) {
      bad[b].parentNode?.removeChild(bad[b]);
    }

    if (SKIP.test(location.pathname)) return;
    // Pages that already carry these units keep their own layout.
    if (document.querySelector('ins.adsbygoogle[data-ad-slot]')) return;

    const el = textBody();
    if (!el) return;
    css();
    const blocks = blocksOf(el);
    let added = 0;

    // Top: after the opening paragraph.
    let firstP = null;
    for (let i = 0; i < blocks.length && i < 4; i++) {
      if (blocks[i].tagName === 'P') { firstP = blocks[i]; break; }
    }
    const anchor = firstP || blocks[0];
    el.insertBefore(unit('top'), anchor.nextSibling);
    added++;

    // Middle: halfway through, only on longer pages.
    // Placed before a section heading, so a heading is never split from its text.
    if (blocks.length >= 6) {
      const half = Math.floor(blocks.length / 2);
      let at = -1;
      for (let j = half; j < blocks.length - 1; j++) {
        if (/^H[23]$/.test(blocks[j].tagName)) { at = j; break; }
      }
      if (at < 0) {
        at = half;
        while (at > 1 && /^H[23]$/.test(blocks[at - 1].tagName)) at--;
      }
      const mid = blocks[at];
      if (mid && mid !== anchor && blocks.indexOf(anchor) < at) {
        el.insertBefore(unit('mid'), mid);
        added++;
      }
    }

    // Bottom: at the end of the text.
    if (blocks.length >= 3) {
      el.appendChild(unit('bottom'));
      added++;
    }

    for (let p = 0; p < added; p++) {
      try { (win.adsbygoogle = win.adsbygoogle || []).push({}); } catch {}
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run);
  else run();
})();
