#!/usr/bin/env python3
"""Generate 40 more interactive tools & references so DevArmory has 155+ total."""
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
    <link rel="stylesheet" href="/style.css?v=2.25" />
    <style>
      body {{ display: block !important; height: auto !important; min-height: 100vh; overflow: visible !important; overflow-x: clip !important; }}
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
        <a href="/" class="btn-header" style="text-decoration:none;color:inherit;"><span>🏠 Home</span></a>
        <a href="/" style="font-weight:800;font-size:1.1rem;color:var(--text-main);text-decoration:none;">⚡ DevArmory</a>
        <span class="privacy-badge">100% Client-Side</span>
      </div>
      <div class="top-bar-actions">
        <a href="/tools/" class="btn-header" style="text-decoration:none;color:inherit;"><span>🧰 All Tools</span></a>
        <a href="/cheatsheets/" class="btn-header" style="text-decoration:none;color:inherit;"><span>📘 Cheats</span></a>
        <a href="/extensions/" class="btn-header" style="text-decoration:none;color:inherit;"><span>🧩 Extensions</span></a>
        <a href="/errors/" class="btn-header" style="text-decoration:none;color:inherit;"><span>🔧 Error Fixes</span></a>
        <a href="/about/" class="btn-header" style="text-decoration:none;color:inherit;"><span>ℹ️ About &amp; FAQs</span></a>
      </div>
    </header>
    <main class="da-wrap">
      <div class="tool-header" style="margin-bottom:20px;">
        <h1>{heading}</h1>
        <p style="margin:6px 0 0;color:var(--text-muted);font-size:0.98rem;">{desc}</p>
      </div>
      {body}
      <div class="da-footer-links" style="margin-top:26px;padding-top:16px;border-top:1px solid var(--border-subtle);"><div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:center;"><a href="/about/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">About &amp; FAQs</a><a href="/contact/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">Contact Us</a><a href="/tools/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">All Tools</a><a href="/errors/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">Developer Error Fixes</a><a href="/extensions/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">Extensions &amp; CLI</a><a href="/cheatsheets/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">Cheatsheets</a><a href="/privacy/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">Privacy Policy</a><a href="/terms/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">Terms of Service</a><a href="/cookies/" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">Cookie Policy</a></div></div>
    </main>
    <script>
      {script}
    </script>
  </body>
</html>
"""

TOOLS = [
    ("jsonpath-tester", "JSONPath Tester", "Query and filter JSON objects using JSONPath expressions like $.items[*].name locally.",
     """<div class="tool-card da-grid"><input id="jp" class="da-input" value="$.items[*].name" /><textarea id="inp" class="da-area">{"items":[{"id":1,"name":"Alpha"},{"id":2,"name":"Beta"}]}</textarea><pre id="out" class="da-area"></pre></div>""",
     """function evalPath(obj, expr) {
       const parts = expr.replace(/^\\$\\.?/, "").split(".").filter(Boolean);
       let cur = [obj];
       for (const part of parts) {
         const m = part.match(/^([^\\[]+)\\[(\\*|\\d+)\\]$/);
         if (m) {
           cur = cur.flatMap(x => Array.isArray(x?.[m[1]]) ? (m[2]==="*" ? x[m[1]] : [x[m[1]][+m[2]]]) : []);
         } else {
           cur = cur.map(x => x?.[part]).filter(v => v !== undefined);
         }
       }
       return cur;
     }
     function run() { try { out.textContent = JSON.stringify(evalPath(JSON.parse(inp.value), jp.value.trim()), null, 2); } catch (e) { out.textContent = e.message; } }
     jp.oninput = run; inp.oninput = run; run();"""),

    ("xml-formatter", "XML Formatter & Pretty Printer", "Format and indent XML documents cleanly in your browser.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">&lt;root&gt;&lt;user id="1"&gt;&lt;name&gt;Ada&lt;/name&gt;&lt;/user&gt;&lt;/root&gt;</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function fmt(xml) {
       let pad = 0;
       return xml.replace(/>(\\s*)</g, ">\\n<").split("\\n").map(line => {
         line = line.trim();
         if (!line) return "";
         if (/^<\\//.test(line)) pad = Math.max(0, pad - 1);
         const res = "  ".repeat(pad) + line;
         if (/^<[^!?/][^>]*[^/]>$/.test(line) && !/<\\/[^>]+>$/.test(line)) pad++;
         return res;
       }).filter(Boolean).join("\\n");
     }
     function run() { out.value = fmt(inp.value); }
     inp.oninput = run; run();"""),

    ("xml-to-json", "XML to JSON Converter", "Parse XML strings into structured JSON using your browser's native DOMParser.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">&lt;order id="42"&gt;&lt;item&gt;Keyboard&lt;/item&gt;&lt;qty&gt;2&lt;/qty&gt;&lt;/order&gt;</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function nodeToJson(n) {
       if (n.nodeType === 3) return n.nodeValue.trim();
       const obj = {};
       if (n.attributes) for (const a of n.attributes) obj["@" + a.name] = a.value;
       const kids = Array.from(n.childNodes).filter(c => c.nodeType !== 3 || c.nodeValue.trim());
       if (kids.length === 1 && kids[0].nodeType === 3 && !Object.keys(obj).length) return kids[0].nodeValue.trim();
       for (const c of kids) {
         if (c.nodeType === 3) { obj["#text"] = c.nodeValue.trim(); continue; }
         const v = nodeToJson(c);
         if (c.nodeName in obj) {
           if (!Array.isArray(obj[c.nodeName])) obj[c.nodeName] = [obj[c.nodeName]];
           obj[c.nodeName].push(v);
         } else obj[c.nodeName] = v;
       }
       return obj;
     }
     function run() {
       const doc = new DOMParser().parseFromString(inp.value, "application/xml");
       const err = doc.querySelector("parsererror");
       out.value = err ? "Invalid XML" : JSON.stringify({ [doc.documentElement.nodeName]: nodeToJson(doc.documentElement) }, null, 2);
     }
     inp.oninput = run; run();"""),

    ("graphql-formatter", "GraphQL Query Formatter", "Format and indent GraphQL queries, mutations, and fragments locally.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">query GetUser($id: ID!) { user(id: $id) { id name email posts { title } } }</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function run() {
       let ind = 0, res = "";
       for (const ch of inp.value.replace(/\\s+/g, " ").trim()) {
         if (ch === "{") { res += " {\\n" + "  ".repeat(++ind); }
         else if (ch === "}") { res = res.trimEnd() + "\\n" + "  ".repeat(Math.max(0, --ind)) + "}\\n" + "  ".repeat(ind); }
         else res += ch;
       }
       out.value = res.replace(/\\n\\s*\\n/g, "\\n").trim();
     }
     inp.oninput = run; run();"""),

    ("csv-viewer", "CSV Table Viewer & Cleaner", "Paste CSV data to preview it as a clean table and trim whitespace.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">name,role,status\nAlice,Engineer,active\nBob,Designer,pending</textarea><div style="overflow-x:auto;"><table class="da-table" id="tbl"></table></div></div>""",
     """function run() {
       const rows = inp.value.trim().split(/\\r?\\n/).filter(Boolean).map(r => r.split(",").map(c => c.trim()));
       if (!rows.length) { tbl.innerHTML = ""; return; }
       const esc = s => s.replace(/[&<>]/g, c => ({ "&":"&amp;","<":"&lt;",">":"&gt;" }[c]));
       tbl.innerHTML = "<thead><tr>" + rows[0].map(h => `<th>${esc(h)}</th>`).join("") + "</tr></thead><tbody>" +
         rows.slice(1).map(r => "<tr>" + r.map(c => `<td>${esc(c)}</td>`).join("") + "</tr>").join("") + "</tbody>";
     }
     inp.oninput = run; run();"""),

    ("invisible-char-inspector", "Invisible Character Inspector", "Detect hidden zero-width spaces (ZWSP), NBSP, BOM, and smart quotes in pasted text.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">const s = "hello\u200Bworld";</textarea><pre id="out" class="da-area"></pre></div>""",
     """const NAMES = { 0x00a0: "NBSP", 0x200b: "ZWSP", 0x200c: "ZWNJ", 0x200d: "ZWJ", 0xfeff: "BOM", 0x201c: "LEFT_QUOTE", 0x201d: "RIGHT_QUOTE", 0x2018: "LEFT_SQUOTE", 0x2019: "RIGHT_SQUOTE" };
     function run() {
       const found = [];
       [...inp.value].forEach((ch, idx) => {
         const cp = ch.codePointAt(0);
         if (cp in NAMES || (cp < 32 && cp !== 10 && cp !== 9 && cp !== 13)) {
           found.push(`Index ${idx}: U+${cp.toString(16).toUpperCase().padStart(4,"0")} (${NAMES[cp] || "CTRL"})`);
         }
       });
       out.textContent = found.length ? found.join("\\n") : "No hidden/special characters found.";
     }
     inp.oninput = run; run();"""),

    ("ssl-cert-decoder", "PEM / X.509 Certificate Inspector", "Inspect a Base64 PEM certificate block's byte size, SHA-256 fingerprint, and readable fields locally.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area" placeholder="Paste -----BEGIN CERTIFICATE----- ... -----END CERTIFICATE-----"></textarea><pre id="out" class="da-area"></pre></div>""",
     """async function run() {
       const b64 = inp.value.replace(/-----[^-]+-----/g, "").replace(/\\s+/g, "");
       if (!b64) { out.textContent = "Paste a PEM certificate above."; return; }
       try {
         const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
         const dig = await crypto.subtle.digest("SHA-256", bin);
         const fp = Array.from(new Uint8Array(dig)).map(b => b.toString(16).padStart(2,"0").toUpperCase()).join(":");
         const ascii = new TextDecoder("latin1").decode(bin).match(/[A-Za-z0-9.*-]{4,}/g) || [];
         out.textContent = `DER Bytes: ${bin.length}\\nSHA-256: ${fp}\\nExtracted Strings: ${ascii.slice(0, 18).join(", ")}`;
       } catch (e) { out.textContent = "Invalid PEM/Base64"; }
     }
     inp.oninput = run; run();"""),

    ("ssh-key-inspector", "SSH Public Key Inspector", "Inspect ssh-ed25519 or ssh-rsa public keys and compute their SHA-256 fingerprint locally.",
     """<div class="tool-card da-grid"><input id="inp" class="da-input" value="ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl demo@devarmory" /><pre id="out" class="da-area"></pre></div>""",
     """async function run() {
       const parts = inp.value.trim().split(/\\s+/);
       if (parts.length < 2) { out.textContent = "Paste an SSH public key."; return; }
       try {
         const bin = Uint8Array.from(atob(parts[1]), c => c.charCodeAt(0));
         const dig = await crypto.subtle.digest("SHA-256", bin);
         const fp = btoa(String.fromCharCode(...new Uint8Array(dig))).replace(/=+$/,"");
         out.textContent = `Type: ${parts[0]}\\nKey Bytes: ${bin.length}\\nSHA256:${fp}\\nComment: ${parts.slice(2).join(" ") || "(none)"}`;
       } catch (e) { out.textContent = "Invalid SSH key"; }
     }
     inp.oninput = run; run();"""),

    ("data-anonymizer", "Log & PII Data Anonymizer", "Redact emails, IPv4 addresses, and Bearer tokens from logs before sharing.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">User alice@example.com from 192.168.1.45 used Authorization: Bearer sk_live_123456789</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function run() {
       out.value = inp.value
         .replace(/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}/g, "[EMAIL]")
         .replace(/\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b/g, "[IP]")
         .replace(/Bearer\\s+[A-Za-z0-9._-]+/gi, "Bearer [TOKEN]");
     }
     inp.oninput = run; run();"""),

    ("dockerfile-linter", "Dockerfile Best-Practice Linter", "Check Dockerfiles for :latest tags, missing USER, and uncleaned apt-get installs.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">FROM node:latest\nRUN apt-get update && apt-get install -y curl\nCOPY . .\nCMD ["node","index.js"]</textarea><pre id="out" class="da-area"></pre></div>""",
     """function run() {
       const txt = inp.value, warns = [];
       if (/^FROM\\s+[^\\s:]+(:latest)?\\s*$/im.test(txt)) warns.push("⚠️ Pin an explicit base image tag instead of :latest");
       if (/apt-get install/i.test(txt) && !/--no-install-recommends/.test(txt)) warns.push("⚠️ Add --no-install-recommends to apt-get install");
       if (!/^USER\\s+/im.test(txt)) warns.push("⚠️ Consider adding a non-root USER instruction");
       if (/^ADD\\s+/im.test(txt)) warns.push("⚠️ Prefer COPY over ADD for local files");
       out.textContent = warns.length ? warns.join("\\n") : "✅ No common Dockerfile issues found.";
     }
     inp.oninput = run; run();"""),

    ("k8s-yaml-validator", "Kubernetes Manifest Linter", "Check Kubernetes YAML manifests for apiVersion, kind, metadata.name, and resource limits.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: web</textarea><pre id="out" class="da-area"></pre></div>""",
     """function run() {
       const s = inp.value, issues = [];
       for (const req of ["apiVersion:", "kind:", "metadata:"]) if (!s.includes(req)) issues.push("❌ Missing " + req);
       if (!/resources:/i.test(s)) issues.push("⚠️ Consider setting resources.requests and resources.limits");
       out.textContent = issues.length ? issues.join("\\n") : "✅ Core Kubernetes fields present.";
     }
     inp.oninput = run; run();"""),

    ("favicon-generator", "Favicon & App Icon Resizer", "Load any image or SVG and export 16x16, 32x32, 180x180, and 512x512 PNGs locally.",
     """<div class="tool-card da-grid"><input id="file" type="file" accept="image/*" class="da-input" /><div id="links" class="da-row"></div></div>""",
     """file.onchange = () => {
       const f = file.files[0]; if (!f) return;
       const img = new Image();
       img.onload = () => {
         links.innerHTML = "";
         for (const sz of [16, 32, 180, 512]) {
           const c = document.createElement("canvas"); c.width = c.height = sz;
           c.getContext("2d").drawImage(img, 0, 0, sz, sz);
           const a = document.createElement("a"); a.href = c.toDataURL("image/png"); a.download = `icon-${sz}.png`;
           a.className = "btn-action btn-primary"; a.style.textDecoration = "none"; a.textContent = `Download ${sz}x${sz}`;
           links.appendChild(a);
         }
       };
       img.src = URL.createObjectURL(f);
     };"""),

    ("lorem-ipsum-generator", "Lorem Ipsum Generator", "Generate placeholder paragraphs for UI mockups and layouts locally.",
     """<div class="tool-card da-grid"><div class="da-row"><input id="cnt" type="number" class="da-input" style="width:90px;" value="3" min="1" max="10" /><button id="go" class="btn-action btn-primary">Generate</button></div><textarea id="out" class="da-area" readonly></textarea></div>""",
     """const P = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. Sed do eiusmod tempor incididunt ut labore et dolore magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo consequat.";
     function run() { out.value = Array.from({length: Math.max(1, Math.min(10, +cnt.value||3))}, () => P).join("\\n\\n"); }
     go.onclick = run; run();"""),

    ("rot13-caesar-cipher", "ROT13 & Caesar Cipher Tool", "Encode or decode text using ROT13 or any custom alphabet shift (1-25).",
     """<div class="tool-card da-grid"><div class="da-row"><input id="shift" type="number" class="da-input" style="width:90px;" value="13" min="1" max="25" /></div><textarea id="inp" class="da-area">Hello DevArmory</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function run() {
       const k = ((+shift.value || 13) % 26 + 26) % 26;
       out.value = inp.value.replace(/[a-z]/gi, c => {
         const b = c <= "Z" ? 65 : 97;
         return String.fromCharCode(((c.charCodeAt(0) - b + k) % 26) + b);
       });
     }
     shift.oninput = run; inp.oninput = run; run();"""),

    ("morse-code-converter", "Text to Morse Code Converter", "Convert plain text into Morse code dots and dashes locally.",
     """<div class="tool-card da-grid"><input id="inp" class="da-input" value="SOS DEV" /><input id="out" class="da-input" readonly /></div>""",
     """const M = {A:".-",B:"-...",C:"-.-.",D:"-..",E:".",F:"..-.",G:"--.",H:"....",I:"..",J:".---",K:"-.-",L:".-..",M:"--",N:"-.",O:"---",P:".--.",Q:"--.-",R:".-.",S:"...",T:"-",U:"..-",V:"...-",W:".--",X:"-..-",Y:"-.--",Z:"--..",0:"-----",1:".----",2:"..---",3:"...--",4:"....-",5:".....",6:"-....",7:"--...",8:"---..",9:"----."};
     function run() { out.value = inp.value.toUpperCase().split("").map(c => c===" " ? "/" : (M[c] || "")).filter(Boolean).join(" "); }
     inp.oninput = run; run();"""),

    ("hex-to-ascii", "Hex to ASCII / UTF-8 Converter", "Convert hexadecimal byte strings to UTF-8 text and back.",
     """<div class="tool-card da-grid"><input id="inp" class="da-input" value="44 65 76 41 72 6d 6f 72 79" /><input id="out" class="da-input" readonly /></div>""",
     """function run() {
       const hex = inp.value.replace(/[^0-9a-f]/gi, "");
       const bytes = new Uint8Array((hex.match(/.{1,2}/g) || []).map(h => parseInt(h, 16)));
       out.value = new TextDecoder().decode(bytes);
     }
     inp.oninput = run; run();"""),

    ("binary-to-text", "Binary to Text Converter", "Convert 8-bit binary strings into UTF-8 text locally.",
     """<div class="tool-card da-grid"><input id="inp" class="da-input" value="01001000 01101001" /><input id="out" class="da-input" readonly /></div>""",
     """function run() {
       const bits = inp.value.trim().split(/\\s+/).filter(Boolean);
       out.value = bits.map(b => String.fromCharCode(parseInt(b, 2) || 0)).join("");
     }
     inp.oninput = run; run();"""),

    ("json-escape-unescape", "JSON String Escape / Unescape", "Safely escape multiline text for embedding inside a JSON string.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">Line 1\nLine "2"</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function run() { out.value = JSON.stringify(inp.value); }
     inp.oninput = run; run();"""),

    ("sql-to-json", "SQL INSERT to JSON Converter", "Convert simple SQL INSERT INTO statements into JSON object arrays.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">INSERT INTO users (id, name) VALUES (1, 'Ada'), (2, 'Linus');</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function run() {
       const m = inp.value.match(/\\(([^)]+)\\)\\s*VALUES\\s*([\\s\\S]+);?/i);
       if (!m) { out.value = "Expected INSERT INTO tbl (col1, col2) VALUES (...)"; return; }
       const cols = m[1].split(",").map(s => s.trim().replace(/["`]/g,""));
       const tuples = [...m[2].matchAll(/\\(([^)]+)\\)/g)].map(t => {
         const vals = t[1].split(",").map(v => v.trim().replace(/^'|'$/g,""));
         return Object.fromEntries(cols.map((c, i) => [c, isNaN(vals[i]) ? vals[i] : Number(vals[i])]));
       });
       out.value = JSON.stringify(tuples, null, 2);
     }
     inp.oninput = run; run();"""),

    ("html-to-markdown", "HTML to Markdown Converter", "Convert basic HTML headings, links, bold/italic tags, and paragraphs to Markdown.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">&lt;h1&gt;Hello&lt;/h1&gt;&lt;p&gt;Visit &lt;a href="https://devarmory.org"&gt;DevArmory&lt;/a&gt;.&lt;/p&gt;</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function run() {
       out.value = inp.value
         .replace(/<h1[^>]*>(.*?)<\\/h1>/gi, "# $1\\n\\n")
         .replace(/<h2[^>]*>(.*?)<\\/h2>/gi, "## $1\\n\\n")
         .replace(/<strong[^>]*>(.*?)<\\/strong>/gi, "**$1**")
         .replace(/<a[^>]*href=["']([^"']+)["'][^>]*>(.*?)<\\/a>/gi, "[$2]($1)")
         .replace(/<p[^>]*>(.*?)<\\/p>/gi, "$1\\n\\n")
         .replace(/<[^>]+>/g, "").trim();
     }
     inp.oninput = run; run();"""),

    ("markdown-to-html", "Markdown to HTML Converter", "Convert Markdown headings, bold/italic text, inline code, and links to clean HTML.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area"># Title\n\nCheck **DevArmory** at [devarmory.org](https://devarmory.org).</textarea><textarea id="out" class="da-area" readonly></textarea></div>""",
     """function run() {
       out.value = inp.value
         .replace(/^## (.+)$/gm, "<h2>$1</h2>")
         .replace(/^# (.+)$/gm, "<h1>$1</h1>")
         .replace(/\\*\\*(.+?)\\*\\*/g, "<strong>$1</strong>")
         .replace(/`([^`]+)`/g, "<code>$1</code>")
         .replace(/\\[([^\\]]+)\\]\\(([^)]+)\\)/g, '<a href="$2">$1</a>');
     }
     inp.oninput = run; run();"""),

    ("jwt-expiration-checker", "JWT Expiration (exp) Checker", "Decode a JWT payload locally and see its exact issued/expiration dates and remaining time.",
     """<div class="tool-card da-grid"><textarea id="inp" class="da-area">eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjMiLCJleHAiOjE4OTM0NTYwMDB9.sig</textarea><pre id="out" class="da-area"></pre></div>""",
     """function run() {
       try {
         const p = JSON.parse(atob(inp.value.trim().split(".")[1].replace(/-/g,"+").replace(/_/g,"/")));
         if (!p.exp) { out.textContent = "No exp claim in token."; return; }
         const ms = p.exp * 1000, diff = Math.round((ms - Date.now()) / 1000);
         out.textContent = `Expires: ${new Date(ms).toISOString()}\\nStatus: ${diff > 0 ? "Valid (" + diff + "s left)" : "Expired (" + Math.abs(diff) + "s ago)"}`;
       } catch (e) { out.textContent = "Invalid JWT"; }
     }
     inp.oninput = run; run();"""),

    ("cron-next-runs", "Cron Schedule Previewer", "Preview upcoming UTC run times for hourly, daily, or interval cron expressions.",
     """<div class="tool-card da-grid"><input id="inp" class="da-input" value="*/15 * * * *" /><pre id="out" class="da-area"></pre></div>""",
     """function matchField(expr, val) {
       if (expr === "*") return true;
       if (expr.startsWith("*/")) return val % (+expr.slice(2) || 1) === 0;
       return expr.split(",").map(Number).includes(val);
     }
     function run() {
       const [min, hr] = inp.value.trim().split(/\\s+/);
       if (!min || !hr) { out.textContent = "Enter 5-field cron"; return; }
       const d = new Date(); d.setUTCSeconds(0, 0);
       const hits = [];
       for (let i = 0; i < 2880 && hits.length < 5; i++) {
         d.setUTCMinutes(d.getUTCMinutes() + 1);
         if (matchField(min, d.getUTCMinutes()) && matchField(hr, d.getUTCHours())) hits.push(d.toISOString());
       }
       out.textContent = hits.length ? hits.join("\\n") : "No matches in next 48h";
     }
     inp.oninput = run; run();"""),

    ("semver-comparator", "SemVer Version Comparator", "Compare two semantic versions (major.minor.patch) locally.",
     """<div class="tool-card da-grid"><div class="da-row"><input id="a" class="da-input" style="width:160px;" value="2.1.4" /><input id="b" class="da-input" style="width:160px;" value="2.2.0" /></div><input id="out" class="da-input" readonly /></div>""",
     """function cmp(x, y) {
       const pa = x.split(".").map(Number), pb = y.split(".").map(Number);
       for (let i = 0; i < 3; i++) { if ((pa[i]||0) !== (pb[i]||0)) return (pa[i]||0) > (pb[i]||0) ? 1 : -1; }
       return 0;
     }
     function run() { const r = cmp(a.value.trim(), b.value.trim()); out.value = r === 0 ? "Equal" : r > 0 ? `${a.value} > ${b.value}` : `${a.value} < ${b.value}`; }
     a.oninput = run; b.oninput = run; run();"""),

    ("ip-cidr-contains", "IPv4 CIDR Membership Checker", "Check whether an IPv4 address belongs inside a CIDR subnet block.",
     """<div class="tool-card da-grid"><div class="da-row"><input id="ip" class="da-input" style="width:200px;" value="10.0.1.42" /><input id="cidr" class="da-input" style="width:200px;" value="10.0.0.0/16" /></div><input id="out" class="da-input" readonly /></div>""",
     """const toInt = s => s.split(".").reduce((a,o) => (a<<8) + (+o&255), 0) >>> 0;
     function run() {
       const [net, bits] = cidr.value.trim().split("/");
       const mask = bits === "0" ? 0 : (~0 << (32 - (+bits||0))) >>> 0;
       const ok = (toInt(ip.value.trim()) & mask) === (toInt(net) & mask);
       out.value = ok ? "✅ IP is inside CIDR range" : "❌ IP is outside CIDR range";
     }
     ip.oninput = run; cidr.oninput = run; run();"""),

    ("aspect-ratio-calculator", "Aspect Ratio & Image Dimension Calculator", "Calculate scaled dimensions and simplified aspect ratios (16:9, 4:3, 1:1).",
     """<div class="tool-card da-grid"><div class="da-row"><input id="w" type="number" class="da-input" style="width:120px;" value="1920" /> × <input id="h" type="number" class="da-input" style="width:120px;" value="1080" /></div><input id="out" class="da-input" readonly /></div>""",
     """const gcd = (a,b) => b ? gcd(b, a % b) : a;
     function run() { const W = +w.value||1, H = +h.value||1, g = gcd(W, H); out.value = `Ratio: ${W/g}:${H/g} (640px wide -> ${Math.round(640*H/W)}px high)`; }
     w.oninput = run; h.oninput = run; run();"""),

    ("bcrypt-cost-calculator", "bcrypt Cost Factor & Rounds Calculator", "Calculate exact iteration counts (2^cost) for bcrypt cost factors.",
     """<div class="tool-card da-grid"><input id="c" type="number" class="da-input" value="12" min="4" max="16" /><input id="out" class="da-input" readonly /></div>""",
     """function run() { const cost = Math.max(4, Math.min(16, +c.value||12)); out.value = `Cost ${cost} = ${(2**cost).toLocaleString()} iterations (2^${cost})`; }
     c.oninput = run; run();"""),
]

REFS = [
    ("ref-mime-media-types", "Audio & Video MIME Types Reference", "Standard MIME types for web audio, video, and streaming manifests.", [("video/mp4", ".mp4"), ("video/webm", ".webm"), ("audio/mpeg", ".mp3"), ("audio/wav", ".wav"), ("application/vnd.apple.mpegurl", ".m3u8 (HLS)")]),
    ("ref-http-status-4xx", "HTTP 4xx Client Error Codes", "Common 4xx client error status codes and when to return them.", [("400 Bad Request", "Malformed syntax or validation error"), ("401 Unauthorized", "Missing or invalid authentication"), ("403 Forbidden", "Authenticated but lacks permission"), ("404 Not Found", "Resource does not exist"), ("409 Conflict", "Version/revision or unique constraint conflict"), ("429 Too Many Requests", "Rate limit exceeded")]),
    ("ref-http-status-5xx", "HTTP 5xx Server Error Codes", "Common 5xx server error status codes for APIs and proxies.", [("500 Internal Server Error", "Unhandled server exception"), ("502 Bad Gateway", "Invalid response from upstream server"), ("503 Service Unavailable", "Server overloaded or in maintenance"), ("504 Gateway Timeout", "Upstream server timed out")]),
    ("ref-sql-joins", "SQL JOIN Types Reference", "Differences between INNER, LEFT, RIGHT, and FULL OUTER JOINs.", [("INNER JOIN", "Only rows matching in both tables"), ("LEFT JOIN", "All left rows + matching right rows"), ("RIGHT JOIN", "All right rows + matching left rows"), ("FULL OUTER JOIN", "All rows from both tables")]),
    ("ref-git-stash-rebase", "Git Stash & Interactive Rebase", "Quick reference for stashing work and squashing commits.", [("git stash push -m 'wip'", "Save uncommitted changes with a note"), ("git stash pop", "Reapply latest stash and drop it"), ("git rebase -i HEAD~3", "Squash, reword, or reorder last 3 commits")]),
    ("ref-bash-shortcuts", "Bash & Zsh Keyboard Shortcuts", "Terminal navigation and editing shortcuts.", [("Ctrl + A / Ctrl + E", "Jump to start / end of line"), ("Ctrl + R", "Reverse search command history"), ("Ctrl + U / Ctrl + K", "Delete before / after cursor"), ("Ctrl + L", "Clear terminal screen")]),
    ("ref-vim-cheatsheet", "Vim Essential Commands", "Modes, navigation, search, and save/quit commands in Vim.", [(":wq / :x", "Save and quit"), (":q!", "Quit without saving"), ("/pattern + n", "Search forward and jump to next match"), ("dd / yy / p", "Delete line, yank line, paste")]),
    ("ref-tmux-cheatsheet", "tmux Session & Pane Shortcuts", "Prefix (Ctrl+B) shortcuts for tmux sessions, windows, and panes.", [("Ctrl+B %", "Split pane vertically"), ("Ctrl+B \"", "Split pane horizontally"), ("Ctrl+B d", "Detach from session"), ("tmux attach -t 0", "Reattach to session 0")]),
    ("ref-typescript-utility-types", "TypeScript Built-In Utility Types", "Reference for Partial, Required, Pick, Omit, Record, and Awaited.", [("Partial<T>", "All properties optional"), ("Required<T>", "All properties required"), ("Pick<T, K>", "Subset of keys K"), ("Omit<T, K>", "Exclude keys K"), ("Awaited<T>", "Unwrap Promise return type")]),
    ("ref-zod-methods", "Zod Schema Methods Reference", "Common Zod v3/v4 validators and TypeScript inference helpers.", [("z.object({...})", "Object schema"), ("z.infer<typeof S>", "Extract TypeScript type"), (".optional() / .nullable()", "Allow undefined / allow null"), (".safeParse(data)", "Validate without throwing")]),
    ("ref-tailwind-breakpoints", "Tailwind CSS Responsive Breakpoints", "Default min-width media query breakpoints in Tailwind CSS.", [("sm", "640px"), ("md", "768px"), ("lg", "1024px"), ("xl", "1280px"), ("2xl", "1536px")]),
    ("ref-oauth2-grant-types", "OAuth 2.0 Grant Types Reference", "Standard OAuth 2.0 / OIDC authorization flows.", [("Authorization Code + PKCE", "Recommended for web, mobile, and SPA apps"), ("Client Credentials", "Machine-to-machine backend API auth"), ("Refresh Token", "Obtain new access token without re-login")]),
    ("ref-webhook-security", "Webhook Signature Verification Checklist", "Best practices for securing Stripe, GitHub, and Twilio webhooks.", [("Verify HMAC signature", "Compare constant-time HMAC-SHA256 against raw body"), ("Check timestamp", "Reject payloads older than 5 minutes (replay protection)"), ("Idempotency key", "Deduplicate repeated event IDs")]),
]

for slug, title, desc, body, script in TOOLS:
    d = PUBLIC / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(
        SHELL.format(title=html.escape(title), heading=html.escape(title), desc=html.escape(desc), slug=slug, body=body, script=script),
        encoding="utf-8",
    )

for slug, title, desc, rows in REFS:
    d = PUBLIC / slug
    d.mkdir(parents=True, exist_ok=True)
    rows_json = json.dumps(rows)
    body = """<div class="tool-card da-grid"><input id="q" class="da-input" placeholder="Filter entries..." /><table class="da-table"><thead><tr><th>Item</th><th>Details</th></tr></thead><tbody id="tb"></tbody></table></div>"""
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

skip = {"about", "contact", "cookies", "privacy", "s4u-apps", "tools"}
all_dirs = sorted([p.name for p in PUBLIC.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name not in skip])
cards_html = "\n".join(
    f'<a class="tool-card" href="/{html.escape(name)}/" style="text-decoration:none;color:inherit;display:block;"><div class="card-title">{html.escape(name.replace("-", " ").title())}</div><div style="color:var(--text-muted);font-size:0.85rem;margin-top:6px;">/{html.escape(name)}/ →</div></a>'
    for name in all_dirs
)
(PUBLIC / "tools" / "index.html").write_text(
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

sm_path = PUBLIC / "sitemap.xml"
sm_text = sm_path.read_text(encoding="utf-8")
existing = set(re.findall(r"<loc>([^<]+)</loc>", sm_text))
new_entries = [f"  <url><loc>https://devarmory.org/{name}/</loc></url>" for name in [*all_dirs, "tools", "extensions"] if f"https://devarmory.org/{name}/" not in existing]
if new_entries:
    sm_text = sm_text.replace("</urlset>", "\n".join(new_entries) + "\n</urlset>")
    sm_path.write_text(sm_text, encoding="utf-8")

print(f"Wave 5 complete. Total tool/ref dirs: {len(all_dirs)}. Added {len(new_entries)} sitemap URLs.")
