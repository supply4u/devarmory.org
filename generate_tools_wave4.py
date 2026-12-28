#!/usr/bin/env python3
"""Generate 35 interactive developer tools and reference pages for DevArmory."""
from pathlib import Path
import html
import json
import re

PUBLIC = Path("/Volumes/AndroidStudio/AndroidWorkspace/Apps/DevArmory/Website/public")

SHELL = """<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{title} — DevArmory</title>
    <meta name="description" content="{desc}" />
    <link rel="canonical" href="https://devarmory.org/{slug}/" />
    <link rel="icon" type="image/svg+xml" href="/favicon.svg" />
    <link rel="stylesheet" href="/style.css?v=2.20" />
    <style>
      body {{ display: block !important; }}
      .top-bar {{ width: 100%; }}
      .da-wrap {{ max-width: 1060px; margin: 0 auto; padding: 24px 20px 64px; }}
      .da-grid {{ display: grid; gap: 14px; }}
      .da-row {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
      .da-area {{ width: 100%; min-height: 150px; padding: 12px; border-radius: 10px; border: 1px solid var(--border-subtle); background: rgba(15, 23, 42, 0.65); color: var(--text-main); font-family: var(--font-mono), monospace; font-size: 0.9rem; }}
      .da-input {{ width: 100%; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--border-subtle); background: rgba(15, 23, 42, 0.65); color: var(--text-main); font-family: var(--font-mono), monospace; font-size: 0.9rem; }}
      table.da-table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
      table.da-table th, table.da-table td {{ padding: 10px 12px; border-bottom: 1px solid var(--border-subtle); text-align: left; vertical-align: top; }}
      table.da-table th {{ color: var(--accent-cyan); font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }}
      code {{ font-family: var(--font-mono), monospace; }}
    </style>
  </head>
  <body>
    <header class="top-bar" style="position:sticky;top:0;z-index:20;">
      <div class="top-bar-left" style="display:flex;align-items:center;gap:12px;">
        <a href="/" style="font-weight:800;font-size:1.1rem;color:var(--text-main);text-decoration:none;">⚡ DevArmory</a>
        <span class="privacy-badge">100% Client-Side</span>
      </div>
      <div class="top-bar-actions">
        <a href="/" class="btn-header" style="text-decoration:none;color:inherit;"><span>🏠 Hub</span></a>
        <a href="/tools/" class="btn-header" style="text-decoration:none;color:inherit;"><span>🧰 All Tools</span></a>
        <a href="/cheatsheets/" class="btn-header" style="text-decoration:none;color:inherit;"><span>📘 Cheats</span></a>
        <a href="/extensions/" class="btn-header" style="text-decoration:none;color:inherit;"><span>🧩 Extensions</span></a>
      </div>
    </header>
    <main class="da-wrap">
      <div class="tool-header" style="margin-bottom:20px;">
        <h1>{heading}</h1>
        <p style="margin:6px 0 0;color:var(--text-muted);font-size:0.98rem;">{desc}</p>
      </div>
      {body}
    </main>
    <script>
      {script}
    </script>
  </body>
</html>
"""

TOOLS = [
    (
        "hmac-generator",
        "HMAC Generator (SHA-256 / SHA-512)",
        "Generate HMAC-SHA256, HMAC-SHA384, and HMAC-SHA512 signatures locally using the Web Crypto API.",
        """<div class="tool-card da-grid">
          <input id="sec" class="da-input" placeholder="Secret key" value="my-secret-key" />
          <textarea id="msg" class="da-area" placeholder="Message payload">{"event":"invoice.paid"}</textarea>
          <div class="da-row">
            <select id="alg" class="da-input" style="width:auto;"><option>SHA-256</option><option>SHA-384</option><option>SHA-512</option></select>
            <button id="go" class="btn-action btn-primary">Compute HMAC</button>
          </div>
          <input id="out" class="da-input" readonly placeholder="Hex signature" />
        </div>""",
        """const enc = new TextEncoder();
        async function run() {
          const key = await crypto.subtle.importKey("raw", enc.encode(sec.value), { name: "HMAC", hash: alg.value }, false, ["sign"]);
          const sig = await crypto.subtle.sign("HMAC", key, enc.encode(msg.value));
          out.value = Array.from(new Uint8Array(sig)).map(b => b.toString(16).padStart(2, "0")).join("");
        }
        go.onclick = run; run();"""
    ),
    (
        "jwt-builder",
        "JWT Builder (HS256)",
        "Create and sign HS256 JSON Web Tokens locally in your browser using the Web Crypto API.",
        """<div class="tool-card da-grid">
          <input id="sec" class="da-input" placeholder="HS256 secret" value="dev-secret" />
          <textarea id="pay" class="da-area">{"sub":"user_123","role":"admin","iat":1735300000}</textarea>
          <div class="da-row"><button id="go" class="btn-action btn-primary">Sign JWT</button></div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """const enc = new TextEncoder();
        const b64u = (buf) => btoa(String.fromCharCode(...new Uint8Array(buf))).replace(/\\+/g,"-").replace(/\\//g,"_").replace(/=+$/,"");
        async function run() {
          try {
            const h = b64u(enc.encode(JSON.stringify({ alg: "HS256", typ: "JWT" })));
            const p = b64u(enc.encode(JSON.stringify(JSON.parse(pay.value))));
            const data = h + "." + p;
            const k = await crypto.subtle.importKey("raw", enc.encode(sec.value), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
            const sig = await crypto.subtle.sign("HMAC", k, enc.encode(data));
            out.value = data + "." + b64u(sig);
          } catch (e) { out.value = "Invalid JSON: " + e.message; }
        }
        go.onclick = run; run();"""
    ),
    (
        "json-diff",
        "JSON Diff Checker",
        "Compare two JSON objects key-by-key in your browser and highlight added, removed, and changed fields.",
        """<div class="tool-card da-grid">
          <textarea id="a" class="da-area">{"id":1,"name":"Alice","plan":"free"}</textarea>
          <textarea id="b" class="da-area">{"id":1,"name":"Alice","plan":"pro","active":true}</textarea>
          <div class="da-row"><button id="go" class="btn-action btn-primary">Compare JSON</button></div>
          <pre id="out" class="da-area" style="white-space:pre-wrap;"></pre>
        </div>""",
        """function diff(o1, o2, p="") {
          const lines = [];
          const keys = new Set([...Object.keys(o1||{}), ...Object.keys(o2||{})]);
          for (const k of keys) {
            const path = p ? p + "." + k : k;
            if (!(k in (o1||{}))) lines.push("+ " + path + ": " + JSON.stringify(o2[k]));
            else if (!(k in (o2||{}))) lines.push("- " + path + ": " + JSON.stringify(o1[k]));
            else if (typeof o1[k]==="object" && o1[k] && typeof o2[k]==="object" && o2[k] && !Array.isArray(o1[k])) lines.push(...diff(o1[k], o2[k], path));
            else if (JSON.stringify(o1[k]) !== JSON.stringify(o2[k])) lines.push("~ " + path + ": " + JSON.stringify(o1[k]) + " -> " + JSON.stringify(o2[k]));
          }
          return lines;
        }
        function run() {
          try {
            const res = diff(JSON.parse(a.value), JSON.parse(b.value));
            out.textContent = res.length ? res.join("\\n") : "No differences found.";
          } catch (e) { out.textContent = "Invalid JSON: " + e.message; }
        }
        go.onclick = run; run();"""
    ),
    (
        "json-to-yaml",
        "JSON to YAML Converter",
        "Convert JSON objects and arrays into clean YAML locally in your browser.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">{"service":"api","port":8080,"features":["auth","logs"]}</textarea>
          <div class="da-row"><button id="go" class="btn-action btn-primary">Convert to YAML</button></div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """function toYaml(v, ind=0) {
          const sp = "  ".repeat(ind);
          if (v === null) return "null";
          if (typeof v !== "object") return typeof v === "string" && /[:#\\n]/.test(v) ? JSON.stringify(v) : String(v);
          if (Array.isArray(v)) return v.map(x => sp + "- " + (typeof x === "object" && x ? "\\n" + toYaml(x, ind+1) : toYaml(x, 0))).join("\\n");
          return Object.entries(v).map(([k, val]) => typeof val === "object" && val ? sp + k + ":\\n" + toYaml(val, ind+1) : sp + k + ": " + toYaml(val, 0)).join("\\n");
        }
        function run() {
          try { out.value = toYaml(JSON.parse(inp.value)); }
          catch (e) { out.value = "Invalid JSON: " + e.message; }
        }
        go.onclick = run; run();"""
    ),
    (
        "slug-generator",
        "URL Slug Generator",
        "Turn any title or heading into a clean, lowercase, SEO-friendly URL slug.",
        """<div class="tool-card da-grid">
          <input id="inp" class="da-input" value="JSON to TypeScript & Zod Generator!" />
          <input id="out" class="da-input" readonly />
        </div>""",
        """function run() {
          out.value = inp.value.toLowerCase().normalize("NFKD").replace(/[\\u0300-\\u036f]/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"");
        }
        inp.oninput = run; run();"""
    ),
    (
        "string-escape",
        "String Escape & Unescape",
        "Escape or unescape JSON and JavaScript strings (newlines, quotes, tabs, backslashes) locally.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">Line 1\n"Quoted"</textarea>
          <div class="da-row">
            <button id="escBtn" class="btn-action btn-primary">Escape</button>
            <button id="unBtn" class="btn-action">Unescape</button>
          </div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """escBtn.onclick = () => { out.value = JSON.stringify(inp.value); };
        unBtn.onclick = () => { try { const s = inp.value.trim(); out.value = JSON.parse(s.startsWith('"') ? s : '"' + s + '"'); } catch (e) { out.value = e.message; } };
        escBtn.onclick();"""
    ),
    (
        "html-entity-encoder",
        "HTML Entity Encoder & Decoder",
        "Encode special characters into HTML entities or decode escaped HTML entities back to plain text.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">&lt;div class="card"&gt;Hello &amp; Welcome&lt;/div&gt;</textarea>
          <div class="da-row">
            <button id="en" class="btn-action btn-primary">Encode</button>
            <button id="de" class="btn-action">Decode</button>
          </div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """en.onclick = () => { const t = document.createElement("textarea"); t.textContent = inp.value; out.value = t.innerHTML; };
        de.onclick = () => { const t = document.createElement("textarea"); t.innerHTML = inp.value; out.value = t.value; };
        de.onclick();"""
    ),
    (
        "env-parser",
        ".env File Parser to JSON & Zod",
        "Parse .env key-value files into JSON or a Zod EnvSchema with zero server uploads.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">PORT=3000\nNODE_ENV=production\nAPI_URL="https://api.example.com"</textarea>
          <div class="da-row"><button id="go" class="btn-action btn-primary">Parse .env</button></div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """function run() {
          const obj = {};
          for (const line of inp.value.split(/\\r?\\n/)) {
            const m = line.match(/^\\s*([A-Za-z_][A-Za-z0-9_]*)\\s*=\\s*(.*)\\s*$/);
            if (m) obj[m[1]] = m[2].replace(/^["']|["']$/g, "");
          }
          const zod = "import { z } from \\"zod\\";\\n\\nexport const EnvSchema = z.object({\\n" + Object.keys(obj).map(k => "  " + k + ": z.string().min(1),").join("\\n") + "\\n});";
          out.value = JSON.stringify(obj, null, 2) + "\\n\\n" + zod;
        }
        go.onclick = run; run();"""
    ),
    (
        "gitignore-generator",
        ".gitignore Generator",
        "Generate clean .gitignore files for Node.js, Python, Swift/Xcode, Android, and Go projects.",
        """<div class="tool-card da-grid">
          <div class="da-row">
            <label><input type="checkbox" class="gi" value="node" checked /> Node.js</label>
            <label><input type="checkbox" class="gi" value="python" /> Python</label>
            <label><input type="checkbox" class="gi" value="swift" /> Swift / Xcode</label>
            <label><input type="checkbox" class="gi" value="android" /> Android / Gradle</label>
            <label><input type="checkbox" class="gi" value="go" /> Go</label>
          </div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """const TEMPLATES = {
          node: "# Node\\nnode_modules/\\ndist/\\n.env*\\nnpm-debug.log*",
          python: "# Python\\n__pycache__/\\n*.pyc\\n.venv/\\nvenv/\\n.env*",
          swift: "# Swift / Xcode\\n.build/\\nDerivedData/\\n*.xcuserstate\\nPods/",
          android: "# Android\\n.gradle/\\nbuild/\\nlocal.properties\\n*.jks\\n*.keystore",
          go: "# Go\\nbin/\\n*.exe\\n*.test\\ncoverage.out"
        };
        function run() {
          const picked = Array.from(document.querySelectorAll(".gi:checked")).map(c => TEMPLATES[c.value]);
          out.value = [".DS_Store", ...picked].join("\\n\\n");
        }
        document.querySelectorAll(".gi").forEach(c => c.onchange = run); run();"""
    ),
    (
        "robots-txt-generator",
        "robots.txt Generator (Search & AI Bots)",
        "Generate a robots.txt file controlling Googlebot, Bingbot, GPTBot, ClaudeBot, and PerplexityBot.",
        """<div class="tool-card da-grid">
          <input id="sm" class="da-input" placeholder="Sitemap URL" value="https://example.com/sitemap.xml" />
          <div class="da-row">
            <label><input type="checkbox" id="ai" checked /> Allow AI bots (GPTBot, ClaudeBot, PerplexityBot)</label>
          </div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """function run() {
          const lines = ["User-agent: *", "Allow: /", ""];
          if (!ai.checked) {
            for (const b of ["GPTBot", "ClaudeBot", "PerplexityBot", "CCBot"]) {
              lines.push("User-agent: " + b, "Disallow: /", "");
            }
          }
          if (sm.value.trim()) lines.push("Sitemap: " + sm.value.trim());
          out.value = lines.join("\\n");
        }
        sm.oninput = run; ai.onchange = run; run();"""
    ),
    (
        "meta-tag-generator",
        "Open Graph & Meta Tag Generator",
        "Generate HTML title, description, canonical, Open Graph, and Twitter Card meta tags.",
        """<div class="tool-card da-grid">
          <input id="t" class="da-input" placeholder="Page title" value="My Developer Tool" />
          <input id="d" class="da-input" placeholder="Description" value="Fast, private browser utility." />
          <input id="u" class="da-input" placeholder="Canonical URL" value="https://example.com/" />
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """const esc = s => s.replace(/"/g, "&quot;");
        function run() {
          out.value = `<title>${t.value}</title>\\n<meta name="description" content="${esc(d.value)}" />\\n<link rel="canonical" href="${esc(u.value)}" />\\n<meta property="og:title" content="${esc(t.value)}" />\\n<meta property="og:description" content="${esc(d.value)}" />\\n<meta property="og:url" content="${esc(u.value)}" />\\n<meta name="twitter:card" content="summary_large_image" />`;
        }
        [t, d, u].forEach(el => el.oninput = run); run();"""
    ),
    (
        "chmod-to-symbolic",
        "chmod Octal to Symbolic Converter",
        "Convert Linux chmod octal permissions (like 755 or 644) to symbolic rwxr-xr-x notation.",
        """<div class="tool-card da-grid">
          <input id="inp" class="da-input" value="755" maxlength="4" />
          <input id="out" class="da-input" readonly />
        </div>""",
        """const map = ["---","--x","-w-","-wx","r--","r-x","rw-","rwx"];
        function run() {
          const s = inp.value.trim().slice(-3);
          if (!/^[0-7]{3}$/.test(s)) { out.value = "Enter 3 octal digits (000-777)"; return; }
          out.value = s.split("").map(d => map[+d]).join("") + "  (chmod " + s + " file)";
        }
        inp.oninput = run; run();"""
    ),
    (
        "port-lookup",
        "Common TCP/UDP Port Lookup",
        "Search common network ports (SSH, HTTP, HTTPS, PostgreSQL, Redis, SMTP, IMAP) and protocols.",
        """<div class="tool-card da-grid">
          <input id="q" class="da-input" placeholder="Filter by port or service (e.g. 5432, postgres, ssh)..." />
          <table class="da-table"><thead><tr><th>Port</th><th>Protocol</th><th>Service</th></tr></thead><tbody id="tb"></tbody></table>
        </div>""",
        """const PORTS = [[20,"TCP","FTP Data"],[21,"TCP","FTP Control"],[22,"TCP","SSH"],[25,"TCP","SMTP"],[53,"TCP/UDP","DNS"],[80,"TCP","HTTP"],[110,"TCP","POP3"],[143,"TCP","IMAP"],[443,"TCP","HTTPS"],[465,"TCP","SMTPS"],[587,"TCP","SMTP Submission"],[993,"TCP","IMAPS"],[3000,"TCP","Node/Dev Server"],[3306,"TCP","MySQL"],[5432,"TCP","PostgreSQL"],[6379,"TCP","Redis"],[8080,"TCP","HTTP Alt"],[27017,"TCP","MongoDB"]];
        function run() {
          const f = q.value.toLowerCase();
          tb.innerHTML = PORTS.filter(r => r.join(" ").toLowerCase().includes(f)).map(([p,pr,s]) => `<tr><td><code>${p}</code></td><td>${pr}</td><td>${s}</td></tr>`).join("");
        }
        q.oninput = run; run();"""
    ),
    (
        "mime-type-lookup",
        "MIME Type & Extension Lookup",
        "Search standard MIME types by file extension (.json, .webp, .wasm, .svg, .pdf).",
        """<div class="tool-card da-grid">
          <input id="q" class="da-input" placeholder="Filter by extension or MIME type..." />
          <table class="da-table"><thead><tr><th>Extension</th><th>MIME Type</th></tr></thead><tbody id="tb"></tbody></table>
        </div>""",
        """const MIMES = [[".html","text/html"],[".css","text/css"],[".js","text/javascript"],[".json","application/json"],[".xml","application/xml"],[".svg","image/svg+xml"],[".png","image/png"],[".jpg","image/jpeg"],[".webp","image/webp"],[".pdf","application/pdf"],[".wasm","application/wasm"],[".woff2","font/woff2"],[".csv","text/csv"],[".txt","text/plain"],[".zip","application/zip"]];
        function run() {
          const f = q.value.toLowerCase();
          tb.innerHTML = MIMES.filter(r => r.join(" ").toLowerCase().includes(f)).map(([e,m]) => `<tr><td><code>${e}</code></td><td><code>${m}</code></td></tr>`).join("");
        }
        q.oninput = run; run();"""
    ),
    (
        "http-header-inspector",
        "HTTP Header Parser & Security Audit",
        "Paste raw HTTP response headers to parse them into a table and check security headers.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">content-type: application/json\nstrict-transport-security: max-age=31536000\nx-content-type-options: nosniff</textarea>
          <div id="audit" style="font-size:0.9rem;"></div>
        </div>""",
        """const SEC = ["strict-transport-security","content-security-policy","x-content-type-options","x-frame-options","referrer-policy"];
        function run() {
          const map = new Map();
          for (const line of inp.value.split(/\\r?\\n/)) {
            const idx = line.indexOf(":");
            if (idx > 0) map.set(line.slice(0, idx).trim().toLowerCase(), line.slice(idx+1).trim());
          }
          audit.innerHTML = SEC.map(h => `<div>${map.has(h) ? "✅" : "⚠️"} <code>${h}</code>: ${map.get(h) || "missing"}</div>`).join("");
        }
        inp.oninput = run; run();"""
    ),
    (
        "svg-previewer",
        "SVG Previewer & Data URI Generator",
        "Paste inline SVG code to preview it live and generate an encoded CSS/HTML data URI.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">&lt;svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="64" height="64" fill="none" stroke="#38bdf8" stroke-width="2"&gt;&lt;polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/&gt;&lt;/svg&gt;</textarea>
          <div id="prev" style="padding:16px;background:#fff;border-radius:10px;width:fit-content;"></div>
          <input id="out" class="da-input" readonly />
        </div>""",
        """function run() {
          prev.innerHTML = inp.value;
          out.value = "data:image/svg+xml;utf8," + encodeURIComponent(inp.value.trim());
        }
        inp.oninput = run; run();"""
    ),
    (
        "markdown-table-generator",
        "CSV to Markdown Table Generator",
        "Convert CSV or comma-separated rows into a formatted Markdown table.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">Tool,Category,Offline\nJSON Formatter,JSON,Yes\nJWT Inspector,Security,Yes</textarea>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """function run() {
          const rows = inp.value.trim().split(/\\r?\\n/).filter(Boolean).map(r => r.split(",").map(c => c.trim()));
          if (!rows.length) { out.value = ""; return; }
          const head = "| " + rows[0].join(" | ") + " |";
          const sep = "| " + rows[0].map(() => "---").join(" | ") + " |";
          const body = rows.slice(1).map(r => "| " + r.join(" | ") + " |").join("\\n");
          out.value = [head, sep, body].filter(Boolean).join("\\n");
        }
        inp.oninput = run; run();"""
    ),
    (
        "random-string-generator",
        "Random Token & API Secret Generator",
        "Generate cryptographically random hex keys, URL-safe tokens, and API secrets in your browser.",
        """<div class="tool-card da-grid">
          <div class="da-row">
            <input id="len" type="number" class="da-input" style="width:110px;" value="32" min="8" max="128" />
            <button id="go" class="btn-action btn-primary">Generate Secret</button>
          </div>
          <input id="hex" class="da-input" readonly />
          <input id="b64" class="da-input" readonly />
        </div>""",
        """function run() {
          const n = Math.max(8, Math.min(128, +len.value || 32));
          const bytes = crypto.getRandomValues(new Uint8Array(n));
          hex.value = Array.from(bytes).map(b => b.toString(16).padStart(2,"0")).join("");
          b64.value = btoa(String.fromCharCode(...bytes)).replace(/\\+/g,"-").replace(/\\//g,"_").replace(/=+$/,"");
        }
        go.onclick = run; run();"""
    ),
    (
        "uuid-v7-generator",
        "UUID v7 Generator (Time-Ordered)",
        "Generate sortable RFC 9562 UUID v7 identifiers locally in your browser.",
        """<div class="tool-card da-grid">
          <div class="da-row"><button id="go" class="btn-action btn-primary">Generate 5 UUID v7s</button></div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """function uuidv7() {
          const ms = BigInt(Date.now());
          const b = crypto.getRandomValues(new Uint8Array(16));
          for (let i = 0; i < 6; i++) b[i] = Number((ms >> BigInt((5 - i) * 8)) & 0xffn);
          b[6] = (b[6] & 0x0f) | 0x70;
          b[8] = (b[8] & 0x3f) | 0x80;
          const h = Array.from(b).map(x => x.toString(16).padStart(2, "0")).join("");
          return `${h.slice(0,8)}-${h.slice(8,12)}-${h.slice(12,16)}-${h.slice(16,20)}-${h.slice(20)}`;
        }
        function run() { out.value = Array.from({length:5}, uuidv7).join("\\n"); }
        go.onclick = run; run();"""
    ),
    (
        "bcrypt-hash-inspector",
        "bcrypt Hash Inspector",
        "Inspect a bcrypt hash string to view its algorithm version, cost factor, salt, and checksum.",
        """<div class="tool-card da-grid">
          <input id="inp" class="da-input" value="$2b$12$R9h/cIPz0gi.URNNX3kh2OPST9/PgBkqquzi.Ss7KIUgO2t0jWMUW" />
          <pre id="out" class="da-area"></pre>
        </div>""",
        """function run() {
          const m = inp.value.trim().match(/^\\$(2[aby])\\$(\\d{2})\\$(.{22})(.{31})$/);
          out.textContent = m ? `Version: $${m[1]}\\nCost: ${m[2]} (${2**+m[2]} rounds)\\nSalt: ${m[3]}\\nHash: ${m[4]}` : "Not a valid bcrypt hash";
        }
        inp.oninput = run; run();"""
    ),
    (
        "json-minify",
        "JSON Minifier & Size Checker",
        "Minify formatted JSON to a single line and measure exact byte savings locally.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">{\n  "id": 1,\n  "name": "DevArmory",\n  "offline": true\n}</textarea>
          <div id="stat" style="font-size:0.88rem;color:var(--accent-cyan);"></div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """function run() {
          try {
            const min = JSON.stringify(JSON.parse(inp.value));
            out.value = min;
            stat.textContent = `Original: ${inp.value.length} bytes -> Minified: ${min.length} bytes`;
          } catch (e) { out.value = "Invalid JSON: " + e.message; stat.textContent = ""; }
        }
        inp.oninput = run; run();"""
    ),
    (
        "hex-rgb-converter",
        "Hex to RGB & HSL Color Converter",
        "Convert CSS hex colors (#2563eb) to RGB and HSL values locally.",
        """<div class="tool-card da-grid">
          <input id="inp" class="da-input" value="#2563eb" />
          <div id="swatch" style="height:44px;border-radius:10px;border:1px solid var(--border-subtle);"></div>
          <pre id="out" class="da-area"></pre>
        </div>""",
        """function run() {
          const m = inp.value.trim().replace(/^#/,"").match(/^([0-9a-f]{6})$/i);
          if (!m) { out.textContent = "Enter 6-digit hex (e.g. #2563eb)"; return; }
          const n = parseInt(m[1], 16), r = (n>>16)&255, g = (n>>8)&255, b = n&255;
          swatch.style.background = "#" + m[1];
          out.textContent = `HEX: #${m[1].toLowerCase()}\\nRGB: rgb(${r}, ${g}, ${b})`;
        }
        inp.oninput = run; run();"""
    ),
    (
        "px-rem-converter",
        "CSS px to rem Converter",
        "Convert pixel values to rem (and rem to px) with a configurable root font size.",
        """<div class="tool-card da-grid">
          <div class="da-row">
            <label>Base (px) <input id="base" type="number" class="da-input" style="width:90px;" value="16" /></label>
            <label>Value (px) <input id="px" type="number" class="da-input" style="width:110px;" value="24" /></label>
          </div>
          <input id="out" class="da-input" readonly />
        </div>""",
        """function run() {
          const b = +base.value || 16, p = +px.value || 0;
          out.value = `${p}px = ${(p / b).toFixed(4).replace(/\\.?0+$/,"")}rem`;
        }
        base.oninput = run; px.oninput = run; run();"""
    ),
    (
        "line-sorter-deduper",
        "Line Sorter & Deduplicator",
        "Sort lines alphabetically, remove duplicate lines, and strip empty lines in your browser.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">banana\napple\nbanana\ncherry</textarea>
          <div class="da-row"><button id="go" class="btn-action btn-primary">Sort &amp; Dedupe</button></div>
          <textarea id="out" class="da-area" readonly></textarea>
        </div>""",
        """function run() {
          const uniq = Array.from(new Set(inp.value.split(/\\r?\\n/).map(s => s.trim()).filter(Boolean))).sort();
          out.value = uniq.join("\\n");
        }
        go.onclick = run; run();"""
    ),
    (
        "word-byte-counter",
        "Text, Line & UTF-8 Byte Counter",
        "Count characters, words, lines, and exact UTF-8 byte length locally.",
        """<div class="tool-card da-grid">
          <textarea id="inp" class="da-area">Paste text or JSON here to count UTF-8 bytes, lines, and words.</textarea>
          <div id="out" style="font-family:var(--font-mono),monospace;font-size:0.95rem;"></div>
        </div>""",
        """const enc = new TextEncoder();
        function run() {
          const v = inp.value;
          const words = v.trim() ? v.trim().split(/\\s+/).length : 0;
          const lines = v ? v.split(/\\r?\\n/).length : 0;
          out.textContent = `Chars: ${v.length} | Words: ${words} | Lines: ${lines} | UTF-8 Bytes: ${enc.encode(v).length}`;
        }
        inp.oninput = run; run();"""
    ),
    (
        "url-query-builder",
        "URL Query String Builder",
        "Build and encode URLs with query parameters (like UTM tags) locally in your browser.",
        """<div class="tool-card da-grid">
          <input id="base" class="da-input" value="https://devarmory.org/json-to-typescript/" />
          <textarea id="params" class="da-area">utm_source=reddit\nutm_medium=social</textarea>
          <input id="out" class="da-input" readonly />
        </div>""",
        """function run() {
          try {
            const u = new URL(base.value.trim());
            for (const line of params.value.split(/\\r?\\n/)) {
              const i = line.indexOf("=");
              if (i > 0) u.searchParams.set(line.slice(0,i).trim(), line.slice(i+1).trim());
            }
            out.value = u.toString();
          } catch (e) { out.value = "Invalid base URL"; }
        }
        base.oninput = run; params.oninput = run; run();"""
    ),
]

REFS = [
    ("ref-http-security-headers", "HTTP Security Headers Reference", "Quick reference for HSTS, CSP, X-Content-Type-Options, and Referrer-Policy headers.", [("Strict-Transport-Security", "max-age=31536000; includeSubDomains"), ("Content-Security-Policy", "default-src 'self'"), ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY"), ("Referrer-Policy", "strict-origin-when-cross-origin")]),
    ("ref-csp-directives", "CSP Directives Reference", "Content-Security-Policy directives for scripts, styles, images, frames, and connections.", [("default-src", "Fallback for fetch directives"), ("script-src", "Valid sources for JavaScript"), ("style-src", "Valid sources for stylesheets"), ("img-src", "Valid sources for images and favicons"), ("connect-src", "URLs allowed for fetch/XHR/WebSocket"), ("frame-ancestors", "Parents allowed to embed this page")]),
    ("ref-cache-control", "Cache-Control Directives Reference", "HTTP caching directives for browsers, CDNs, and immutable static assets.", [("no-store", "Never cache anywhere"), ("no-cache", "Revalidate with origin before using"), ("public, max-age=31536000, immutable", "Long-lived hashed static assets"), ("private, max-age=0", "Browser-only cache with revalidation"), ("s-maxage=3600", "Shared CDN cache TTL in seconds")]),
    ("ref-cors-headers", "CORS Headers Reference", "Cross-Origin Resource Sharing request and response headers.", [("Access-Control-Allow-Origin", "Allowed origin or *"), ("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS"), ("Access-Control-Allow-Headers", "Authorization, Content-Type"), ("Access-Control-Allow-Credentials", "true (requires explicit origin)"), ("Access-Control-Max-Age", "Preflight cache duration in seconds")]),
    ("ref-cookie-attributes", "HTTP Cookie Attributes Reference", "Security and lifetime attributes for Set-Cookie headers.", [("HttpOnly", "Blocks document.cookie JS access"), ("Secure", "Sent only over HTTPS"), ("SameSite=Lax", "Default CSRF protection for top-level nav"), ("SameSite=Strict", "Never sent on cross-site requests"), ("Max-Age", "Lifetime in seconds")]),
    ("ref-dns-record-types", "DNS Record Types Reference", "Common DNS record types for domains, email routing, and verification.", [("A", "Maps domain to IPv4 address"), ("AAAA", "Maps domain to IPv6 address"), ("CNAME", "Alias to another hostname"), ("MX", "Mail exchange server + priority"), ("TXT", "SPF, DKIM, DMARC, and domain verification"), ("NS", "Authoritative nameservers")]),
    ("ref-linux-exit-codes", "Linux Exit Codes Reference", "Standard POSIX and Bash process exit status codes.", [("0", "Success"), ("1", "General error"), ("2", "Misuse of shell builtins"), ("126", "Command invoked cannot execute"), ("127", "Command not found"), ("130", "Terminated by Ctrl+C (SIGINT)"), ("137", "Killed via SIGKILL (128 + 9)")]),
    ("ref-linux-signals", "Linux Signals Reference", "Common POSIX process signals for kill and process management.", [("SIGHUP (1)", "Hangup / reload config"), ("SIGINT (2)", "Interrupt (Ctrl+C)"), ("SIGKILL (9)", "Force kill immediately (uncatchable)"), ("SIGTERM (15)", "Graceful termination request"), ("SIGUSR1 (10)", "User-defined signal 1")]),
    ("ref-sql-data-types", "PostgreSQL & SQL Data Types Reference", "Common SQL column types for TypeScript/Zod and database schemas.", [("INTEGER / BIGINT", "32-bit and 64-bit signed integers"), ("TEXT / VARCHAR(n)", "Variable-length UTF-8 strings"), ("BOOLEAN", "true / false"), ("TIMESTAMPTZ", "Timezone-aware timestamp"), ("UUID", "128-bit universally unique identifier"), ("JSONB", "Binary-indexed JSON document")]),
    ("ref-ascii-table", "ASCII Control & Printable Characters", "Key ASCII decimal and hex character codes used in parsing and escaping.", [("10 (0x0A)", "\\n Line Feed (LF)"), ("13 (0x0D)", "\\r Carriage Return (CR)"), ("32 (0x20)", "Space"), ("48-57 (0x30-0x39)", "Digits 0-9"), ("65-90 (0x41-0x5A)", "Uppercase A-Z"), ("97-122 (0x61-0x7A)", "Lowercase a-z")]),
    ("ref-regex-tokens", "RegEx Tokens & Quantifiers Reference", "Regular expression character classes, anchors, and quantifiers.", [("\\d / \\w / \\s", "Digit, word char, whitespace"), ("^ / $", "Start / end of string or line"), ("* / + / ?", "0+, 1+, or 0/1 occurrences"), ("{n,m}", "Between n and m repetitions"), ("(?=...) / (?!...)", "Positive / negative lookahead")]),
    ("ref-cron-syntax", "Cron Expression Syntax Reference", "Standard 5-field cron schedule syntax and examples.", [("* * * * *", "Every minute"), ("*/5 * * * *", "Every 5 minutes"), ("0 * * * *", "Every hour at minute 0"), ("0 9 * * 1-5", "9:00 AM Monday through Friday"), ("0 0 1 * *", "Midnight on the 1st of each month")]),
    ("ref-git-commands", "Git Recovery & Branch Commands", "Everyday Git commands for undoing, rebasing, and inspecting history.", [("git status -sb", "Compact working tree status"), ("git reset HEAD~1", "Undo last commit, keep changes"), ("git reflog", "Recover lost commits or branches"), ("git switch -c feat", "Create and switch to new branch"), ("git cherry-pick <sha>", "Apply single commit onto current branch")]),
    ("ref-docker-commands", "Docker CLI Commands Reference", "Essential Docker commands for containers, images, and logs.", [("docker ps -a", "List all containers"), ("docker logs -f <id>", "Follow container stdout/stderr"), ("docker exec -it <id> sh", "Open shell in running container"), ("docker build -t app .", "Build image from Dockerfile"), ("docker system prune -f", "Clean unused images/containers")]),
    ("ref-owasp-top-10", "OWASP Top 10 Security Checklist", "Core web application security risks and mitigations.", [("Broken Access Control", "Enforce server-side authz on every route"), ("Cryptographic Failures", "Use TLS + strong password hashing (Argon2/bcrypt)"), ("Injection", "Use parameterized SQL queries and schema validation"), ("XSS", "Escape untrusted HTML and enforce CSP"), ("Security Misconfiguration", "Disable debug endpoints and set security headers")]),
    ("ref-tls-versions", "TLS Versions & Cipher Reference", "Transport Layer Security protocol versions and recommendations.", [("TLS 1.3", "Recommended — fastest handshake, modern AEAD ciphers"), ("TLS 1.2", "Acceptable legacy fallback with AEAD ciphers"), ("TLS 1.0 / 1.1", "Deprecated — disable on all public servers"), ("HSTS", "Enforces HTTPS via Strict-Transport-Security")]),
    ("ref-css-units", "CSS Units & Breakpoints Reference", "Responsive CSS units and common viewport breakpoints.", [("rem", "Relative to root <html> font-size"), ("em", "Relative to parent element font-size"), ("dvh / svh", "Dynamic / small mobile viewport height"), ("clamp(min, pref, max)", "Fluid responsive typography/spacing"), ("768px / 1024px / 1280px", "Tablet, laptop, and desktop breakpoints")]),
    ("ref-jwt-claims", "JWT Registered Claims Reference", "Standard RFC 7519 JWT payload claims.", [("iss", "Issuer of the token"), ("sub", "Subject (user ID)"), ("aud", "Intended audience"), ("exp", "Expiration time (Unix seconds)"), ("nbf", "Not valid before (Unix seconds)"), ("iat", "Issued at (Unix seconds)"), ("jti", "Unique JWT ID")]),
    ("ref-http-methods", "HTTP Request Methods Reference", "Idempotency and semantics of standard HTTP methods.", [("GET", "Safe, idempotent read"), ("HEAD", "Headers only, no body"), ("POST", "Create resource or trigger action"), ("PUT", "Idempotent full replacement"), ("PATCH", "Partial resource update"), ("DELETE", "Remove resource")]),
    ("ref-http-redirect-codes", "HTTP Redirect Status Codes", "3xx redirect codes and whether browsers preserve the HTTP method.", [("301 Moved Permanently", "Permanent redirect (may change POST to GET)"), ("302 Found", "Temporary redirect (may change POST to GET)"), ("307 Temporary Redirect", "Temporary, preserves method & body"), ("308 Permanent Redirect", "Permanent, preserves method & body")]),
    ("ref-open-graph-tags", "Open Graph & Social Card Tags", "Essential og:* and twitter:* meta tags for link previews.", [("og:title", "Title shown in link preview"), ("og:description", "Summary text"), ("og:image", "1200x630 preview image URL"), ("og:url", "Canonical page URL"), ("twitter:card", "summary_large_image or summary")]),
    ("ref-robots-directives", "Meta Robots & Indexing Directives", "Control search engine and AI crawler indexing per page.", [("index, follow", "Default — index page and follow links"), ("noindex", "Exclude page from search results"), ("nofollow", "Do not pass link equity"), ("noarchive", "Prevent cached copy")]),
    ("ref-core-web-vitals", "Core Web Vitals Thresholds", "Google Core Web Vitals good / needs improvement / poor targets.", [("LCP (Largest Contentful Paint)", "Good <= 2.5s"), ("INP (Interaction to Next Paint)", "Good <= 200ms"), ("CLS (Cumulative Layout Shift)", "Good <= 0.1")]),
    ("ref-iso-date-formats", "ISO 8601 & Timestamp Formats", "Standard date/time string formats in APIs and logs.", [("ISO 8601 / RFC 3339", "2026-12-27T21:00:00Z"), ("Unix Epoch (s)", "10-digit seconds since 1970-01-01"), ("Unix Epoch (ms)", "13-digit milliseconds (JS Date.now())"), ("HTTP Date (RFC 7231)", "Sun, 27 Dec 2026 21:00:00 GMT")]),
    ("ref-utf8-whitespace", "Special Unicode & Whitespace Characters", "Common invisible characters that break parsers and JSON.", [("U+00A0 (NBSP)", "Non-breaking space"), ("U+200B (ZWSP)", "Zero-width space"), ("U+FEFF (BOM)", "UTF-8 Byte Order Mark"), ("U+000D / U+000A", "CR / LF line endings")]),
]

generated = []

for slug, title, desc, body, script in TOOLS:
    d = PUBLIC / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(
        SHELL.format(title=html.escape(title), heading=html.escape(title), desc=html.escape(desc), slug=slug, body=body, script=script),
        encoding="utf-8",
    )
    generated.append((slug, title, "Tool"))

for slug, title, desc, rows in REFS:
    d = PUBLIC / slug
    d.mkdir(parents=True, exist_ok=True)
    rows_json = json.dumps(rows)
    body = """<div class="tool-card da-grid">
      <input id="q" class="da-input" placeholder="Filter entries..." />
      <table class="da-table"><thead><tr><th>Item</th><th>Details</th></tr></thead><tbody id="tb"></tbody></table>
    </div>"""
    script = f"""const ROWS = {rows_json};
    function run() {{
      const f = q.value.toLowerCase();
      tb.innerHTML = ROWS.filter(r => r.join(" ").toLowerCase().includes(f)).map(([k,v]) => `<tr><td><code>${{k}}</code></td><td>${{v}}</td></tr>`).join("");
    }}
    q.oninput = run; run();"""
    (d / "index.html").write_text(
        SHELL.format(title=html.escape(title), heading=html.escape(title), desc=html.escape(desc), slug=slug, body=body, script=script),
        encoding="utf-8",
    )
    generated.append((slug, title, "Reference"))

# Build /tools/ directory index listing all tool & reference directories
skip = {"about", "contact", "cookies", "privacy", "s4u-apps", "tools"}
all_dirs = sorted([p.name for p in PUBLIC.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name not in skip])
tools_dir = PUBLIC / "tools"
tools_dir.mkdir(parents=True, exist_ok=True)
cards_html = "\n".join(
    f'<a class="tool-card" href="/{html.escape(name)}/" style="text-decoration:none;color:inherit;display:block;"><div class="card-title">{html.escape(name.replace("-", " ").title())}</div><div style="color:var(--text-muted);font-size:0.85rem;margin-top:6px;">/{html.escape(name)}/ →</div></a>'
    for name in all_dirs
)
(tools_dir / "index.html").write_text(
    SHELL.format(
        title=f"All {len(all_dirs)} Developer Tools & References",
        heading=f"All {len(all_dirs)} Developer Tools & References",
        desc="Browse every offline-ready developer tool, converter, and reference sheet on DevArmory.",
        slug="tools",
        body=f'''<section class="tool-card" style="margin-bottom:20px;">
          <div class="card-title">About DevArmory &amp; Privacy</div>
          <p style="margin:8px 0 0;color:var(--text-muted);line-height:1.6;">DevArmory is a suite of {len(all_dirs)} free developer utilities and reference sheets built for everyday coding workflows—formatting, converting, validating, debugging, and encoding data in seconds. Every tool runs 100% locally in your browser memory, so your JSON, JWTs, keys, and configs stay on your device and are never uploaded to external servers.</p>
        </section>
        <div class="grid-cards">{cards_html}</div>''',
        script="",
    ),
    encoding="utf-8",
)

# Update sitemap.xml
sm_path = PUBLIC / "sitemap.xml"
sm_text = sm_path.read_text(encoding="utf-8")
existing = set(re.findall(r"<loc>([^<]+)</loc>", sm_text))
new_entries = []
for name in [*all_dirs, "tools", "extensions"]:
    url = f"https://devarmory.org/{name}/"
    if url not in existing:
        new_entries.append(f"  <url><loc>{url}</loc></url>")
if new_entries:
    sm_text = sm_text.replace("</urlset>", "\n".join(new_entries) + "\n</urlset>")
    sm_path.write_text(sm_text, encoding="utf-8")

print(f"Generated {len(generated)} new pages. Total tool/ref dirs: {len(all_dirs)}. Added {len(new_entries)} sitemap URLs.")
