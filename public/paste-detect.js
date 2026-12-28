(() => {
  const input = document.getElementById("daPasteDetectInput");
  const out = document.getElementById("daPasteDetectResult");
  if (!input || !out) return;

  function detect(raw) {
    const s = (raw || "").trim();
    if (!s) return [];
    const hits = [];
    if (/^eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*$/.test(s)) {
      hits.push({ label: "JWT Inspector", url: "/jwt-inspector/" });
    }
    if (/^curl\s+/i.test(s)) {
      hits.push({ label: "cURL to Code", url: "/curl-to-code/" });
    }
    if (
      (s.startsWith("{") || s.startsWith("[")) &&
      (() => {
        try {
          JSON.parse(s);
          return true;
        } catch {
          return false;
        }
      })()
    ) {
      hits.push({ label: "JSON Formatter", url: "/json-formatter/" });
      hits.push({ label: "JSON to TypeScript", url: "/json-to-typescript/" });
      hits.push({ label: "JSON to Zod", url: "/json-to-zod/" });
    }
    if (
      /^(\*|[0-9,-/]+)\s+(\*|[0-9,-/]+)\s+(\*|[0-9,-/]+)\s+(\*|[0-9,-/]+)\s+(\*|[0-9,-/]+)$/.test(
        s,
      )
    ) {
      hits.push({ label: "Cron Explainer", url: "/cron-explainer/" });
    }
    if (
      /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(s)
    ) {
      hits.push({ label: "UUID & Hash Generator", url: "/uuid-hash-generator/" });
    }
    if (/^\d{10}(\d{3})?$/.test(s)) {
      hits.push({ label: "Unix Timestamp Converter", url: "/timestamp-converter/" });
    }
    if (/^#([0-9a-f]{3}|[0-9a-f]{6}|[0-9a-f]{8})$/i.test(s) || /^rgb\(/i.test(s)) {
      hits.push({ label: "Color Contrast Checker", url: "/color-contrast-checker/" });
    }
    if (/^https?:\/\/\S+$/i.test(s)) {
      hits.push({ label: "URL Parser", url: "/url-parser/" });
    }
    if (/^\s*(SELECT|INSERT|UPDATE|DELETE|CREATE\s+TABLE|WITH)\b/i.test(s)) {
      hits.push({ label: "SQL Formatter", url: "/sql-formatter/" });
    }
    if (!hits.length && /^[A-Za-z0-9+/]{12,}={0,2}$/.test(s) && s.length % 4 === 0) {
      hits.push({ label: "Base64 Decoder", url: "/base64-to-text/" });
    }
    return hits;
  }

  function render() {
    const hits = detect(input.value);
    if (!hits.length) {
      out.innerHTML = input.value.trim()
        ? '<span style="color:var(--text-dim);font-size:0.85rem;">No auto-match — try searching below or pressing ⌘K.</span>'
        : "";
      return;
    }
    out.innerHTML = hits
      .map(
        (h, idx) =>
          '<a href="' +
          h.url +
          '" class="btn-action' +
          (idx === 0 ? " btn-primary" : "") +
          '" style="text-decoration:none;font-size:0.84rem;padding:6px 12px;">Open ' +
          h.label +
          " →</a>",
      )
      .join("");
  }

  input.addEventListener("input", render);
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      const hits = detect(input.value);
      if (hits.length) {
        e.preventDefault();
        window.location.href = hits[0].url;
      }
    }
  });
})();
