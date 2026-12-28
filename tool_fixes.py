#!/usr/bin/env python3
"""Fixes and samples for the wave 4-6 tools. Run after the generate_tools_wave*.py scripts, build_all_seo.py or
generate_seo_pages.py.

Safe to run more than once: it replaces each page's inline tool script (and a few
bits of markup) with the versions below.
"""
import re
from pathlib import Path

PUBLIC = Path(__file__).parent / "public"
JS, SUB = {}, {}

SAMPLE_PEM = """-----BEGIN CERTIFICATE-----
MIIDiTCCAnGgAwIBAgIUUYI27elnZLCE1z+DApfGPiOppEkwDQYJKoZIhvcNAQEL
BQAwRzELMAkGA1UEBhMCVVMxGTAXBgNVBAoMEERldkFybW9yeSBTYW1wbGUxHTAb
BgNVBAMMFHNhbXBsZS5kZXZhcm1vcnkub3JnMB4XDTI2MTIyODAzMzg0OFoXDTM2
MTIyNTAzMzg0OFowRzELMAkGA1UEBhMCVVMxGTAXBgNVBAoMEERldkFybW9yeSBT
YW1wbGUxHTAbBgNVBAMMFHNhbXBsZS5kZXZhcm1vcnkub3JnMIIBIjANBgkqhkiG
9w0BAQEFAAOCAQ8AMIIBCgKCAQEAsodaTLSGoJqP18p8+9Q2QgP2EsCMBe6sZYkW
M0E8LzK/rlQeO9eezmK2GHs7RAOZzeXzxV0L9ARQbutVx255IgkS8iJ+hmwY4Iyt
k76QxuLubnfaAMen/WsThZOIWgqyAQ/ejN1JAJ+BJR9/MA8pigT1Dtb4X6bX2wS0
cKFObSMHaj0KJ2ttDjtterSDtjm5gNzkJGw2dPFWDT3neoLLmkdVupF5QxA/YGtG
oq94Mi7Ek69FlUPyZdrBtn7y5ZeS+j+0WV11mC8aqU9d8lU9w4xK7BVPuBz0LOxS
JdjbS9fUOFPc8ZmYGyn+KrmljbjyqpRJ8ZNHR2A0ndeaEPh7vQIDAQABo20wazAd
BgNVHQ4EFgQUNYZMNKzNOlHtcXIviHh4F3aikd4wDwYDVR0TAQH/BAUwAwEB/zA5
BgNVHREEMjAwghRzYW1wbGUuZGV2YXJtb3J5Lm9yZ4IYd3d3LnNhbXBsZS5kZXZh
cm1vcnkub3JnMA0GCSqGSIb3DQEBCwUAA4IBAQArb5QK4nP2nnSDlJColGlAGiF6
Qx5U4av3jNy0YSqOm3r8/mZ3A1DGulh+7/IIzMXrxEovNlXA9chJpjD8e01+TY2F
tHZo0wVj8Zh5NrqO6EAA7H8w34vNso0ApZQj/8cDv2ac6LDbVY/dxGJe9r4myOt8
OH5eH9bC2pLVdAVO+UlS1PWTh+43/oMvnoPWDPjZEretmAV15GYBfCrpf2V3W2wo
5eEY4Zbg/Cvt/Zwffd3I/8KSOB6d39CsyKHaaFENf/gi5eAlcbfAeXgbRhRwpnM4
6O3LvjScZeGwEmjUkkruhcegJ4TAGOZc7Ar0AIQzBT3/nVSeIglx4wCueNxV
-----END CERTIFICATE-----"""

JS["html-entity-encoder"] = r"""
const NAMED = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
const box = document.createElement("textarea");
en.onclick = () => { out.value = inp.value.replace(/[&<>"']/g, c => NAMED[c]); };
de.onclick = () => { out.value = inp.value.replace(/&(#x[0-9a-f]+|#\d+|[a-z][a-z0-9]*);/gi, m => { box.innerHTML = m; return box.value; }); };
en.onclick();
"""

JS["cron-next-runs"] = r"""
const NAMES = { jan:1,feb:2,mar:3,apr:4,may:5,jun:6,jul:7,aug:8,sep:9,oct:10,nov:11,dec:12,sun:0,mon:1,tue:2,wed:3,thu:4,fri:5,sat:6 };
function field(expr, lo, hi) {
  const set = new Set();
  for (const part of expr.toLowerCase().split(",")) {
    const m = part.match(/^(\*|[a-z0-9]+(?:-[a-z0-9]+)?)(?:\/(\d+))?$/);
    if (!m) throw new Error("Cannot read \"" + part + "\"");
    const num = v => /^\d+$/.test(v) ? +v : (v in NAMES ? NAMES[v] : NaN);
    let [a, b] = m[1] === "*" ? [lo, hi] : m[1].split("-").map(num);
    if (b === undefined) b = m[2] ? hi : a;
    const step = +(m[2] || 1);
    if (!(a >= lo && b <= hi && a <= b && step > 0)) throw new Error("\"" + part + "\" is out of range " + lo + "-" + hi);
    for (let v = a; v <= b; v += step) set.add(v);
  }
  return set;
}
function run() {
  const p = inp.value.trim().split(/\s+/);
  if (p.length !== 5) { out.textContent = "Enter 5 fields: minute hour day month weekday"; return; }
  try {
    const mins = field(p[0], 0, 59), hrs = field(p[1], 0, 23), dom = field(p[2], 1, 31), mon = field(p[3], 1, 12), dow = field(p[4], 0, 7);
    if (dow.has(7)) dow.add(0);
    const anyDom = p[2].startsWith("*"), anyDow = p[4].startsWith("*");
    const now = Date.now(), day = new Date(); day.setUTCHours(0, 0, 0, 0);
    const hits = [], sorted = s => [...s].sort((a, b) => a - b);
    for (let i = 0; i < 1830 && hits.length < 5; i++, day.setUTCDate(day.getUTCDate() + 1)) {
      if (!mon.has(day.getUTCMonth() + 1)) continue;
      const d = dom.has(day.getUTCDate()), w = dow.has(day.getUTCDay());
      if (!(anyDom || anyDow ? d && w : d || w)) continue;
      for (const h of sorted(hrs)) for (const m of sorted(mins)) {
        const t = day.getTime() + h * 3600000 + m * 60000;
        if (t > now && hits.length < 5) hits.push(new Date(t).toISOString().replace(":00.000Z", " UTC").replace("T", " "));
      }
    }
    out.textContent = hits.length ? hits.join("\n") : "This schedule has no run in the next 5 years.";
  } catch (e) { out.textContent = e.message; }
}
inp.oninput = run; run();
"""

JS["csv-viewer"] = r"""
function parse(text) {
  const rows = []; let row = [], cell = "", quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c !== '"') cell += c;
      else if (text[i + 1] === '"') { cell += '"'; i++; }
      else quoted = false;
    } else if (c === '"' && !cell.trim()) { quoted = true; cell = ""; }
    else if (c === ",") { row.push(cell.trim()); cell = ""; }
    else if (c === "\n") { row.push(cell.trim()); rows.push(row); row = []; cell = ""; }
    else if (c !== "\r") cell += c;
  }
  row.push(cell.trim()); rows.push(row);
  return rows.filter(r => r.some(Boolean));
}
function run() {
  const rows = parse(inp.value);
  if (!rows.length) { tbl.innerHTML = ""; return; }
  const esc = s => s.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
  tbl.innerHTML = "<thead><tr>" + rows[0].map(h => `<th>${esc(h)}</th>`).join("") + "</tr></thead><tbody>" +
    rows.slice(1).map(r => "<tr>" + r.map(c => `<td>${esc(c)}</td>`).join("") + "</tr>").join("") + "</tbody>";
}
inp.oninput = run; run();
"""

JS["binary-to-text"] = r"""
function run() {
  const v = inp.value.trim();
  if (/[^01\s]/.test(v)) { out.value = "Use only 0, 1 and spaces."; return; }
  const bytes = v.split(/\s+/).flatMap(g => g.match(/.{1,8}/g) || []).map(b => parseInt(b, 2));
  out.value = new TextDecoder().decode(new Uint8Array(bytes));
}
inp.oninput = run; run();
"""

JS["dockerfile-linter"] = r"""
function run() {
  const txt = inp.value.replace(/\\\r?\n/g, " "), warns = [], stages = new Set();
  for (const m of txt.matchAll(/^\s*FROM\s+(?:--\S+\s+)*(\S+)(?:\s+AS\s+(\S+))?/gim)) {
    const image = m[1];
    if (image !== "scratch" && !stages.has(image) && !image.includes("@") && !image.startsWith("$")) {
      const tag = image.split("/").pop().split(":")[1];
      if (!tag || tag === "latest") warns.push("⚠️ Pin an explicit version tag for " + image);
    }
    if (m[2]) stages.add(m[2]);
  }
  if (/apt-get\s+install/i.test(txt)) {
    if (!/--no-install-recommends/.test(txt)) warns.push("⚠️ Add --no-install-recommends to apt-get install");
    if (!/rm\s+-rf\s+\/var\/lib\/apt\/lists/.test(txt)) warns.push("⚠️ Clean up after apt-get: rm -rf /var/lib/apt/lists/*");
  }
  if (!/^\s*USER\s+/im.test(txt)) warns.push("⚠️ Consider adding a non-root USER instruction");
  if (/^\s*ADD\s+/im.test(txt)) warns.push("⚠️ Prefer COPY over ADD for local files");
  out.textContent = warns.length ? warns.join("\n") : "✅ No common Dockerfile issues found.";
}
inp.oninput = run; run();
"""

JS["env-parser"] = r"""
function run() {
  const obj = {};
  for (const line of inp.value.split(/\r?\n/)) {
    const m = line.match(/^\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$/);
    if (m) obj[m[1]] = m[2].replace(/^(["'])(.*)\1$/, "$2");
  }
  const zod = "import { z } from \"zod\";\n\nexport const EnvSchema = z.object({\n" + Object.keys(obj).map(k => "  " + k + ": z.string().min(1),").join("\n") + "\n});";
  out.value = JSON.stringify(obj, null, 2) + "\n\n" + zod;
}
go.onclick = run; inp.oninput = run; run();
"""

JS["graphql-formatter"] = r'''
function run() {
  const tokens = inp.value.match(/"""[\s\S]*?"""|"(?:\\.|[^"\\])*"|#[^\n]*|\.\.\.|-?\d[\w.+-]*|\w+|[^\s\w,]/g) || [];
  let res = "", depth = 0, paren = 0, prev = "";
  const nl = () => { res = res.replace(/\s+$/, "") + "\n" + "  ".repeat(depth); };
  const word = t => /^[\w"-]/.test(t);
  for (const t of tokens) {
    if (t.startsWith("#")) { nl(); res += t; nl(); prev = "\n"; continue; }
    if (t === "{" && !paren) { res = res.replace(/\s+$/, ""); res += (res ? " " : "") + "{"; depth++; nl(); }
    else if (t === "}" && !paren) { depth = Math.max(0, depth - 1); nl(); res += "}"; if (!depth) res += "\n\n"; }
    else {
      if (t === "(" || t === "[" || (t === "{" && paren)) paren++;
      if (t === ")" || t === "]" || (t === "}" && paren)) paren--;
      const newField = depth && !paren && (word(t) || t === "...") && (word(prev) || prev === ")" || prev === "}") && prev !== "on" && t !== "on";
      if (newField) nl();
      else if (res && !/\s$/.test(res) && (
        (word(t) && (word(prev) || /^[:)\]!}|&=]$/.test(prev))) || (t === "$" && /^[\w:}]/.test(prev)) ||
        t === "@" || t === "=" || (prev === "..." && t === "on") || (prev === "=") || (t === "{" && prev === ":") || (t === "..." && paren))) res += " ";
      res += t;
    }
    prev = t;
  }
  out.value = res.trim();
}
inp.oninput = run; run();
'''

JS["html-to-markdown"] = r"""
function md(node, list) {
  if (node.nodeType === 3) return node.nodeValue.replace(/\s+/g, " ");
  if (node.nodeType !== 1) return "";
  const tag = node.tagName.toLowerCase();
  if (tag === "script" || tag === "style") return "";
  if (tag === "pre") return "\n\n```\n" + node.textContent.replace(/\n$/, "") + "\n```\n\n";
  const inner = [...node.childNodes].map(c => md(c, tag === "ul" || tag === "ol" ? tag : list)).join("");
  if (/^h[1-6]$/.test(tag)) return "\n\n" + "#".repeat(+tag[1]) + " " + inner.trim() + "\n\n";
  if (tag === "strong" || tag === "b") return "**" + inner + "**";
  if (tag === "em" || tag === "i") return "*" + inner + "*";
  if (tag === "code") return "`" + inner + "`";
  if (tag === "a") return node.getAttribute("href") ? "[" + inner + "](" + node.getAttribute("href") + ")" : inner;
  if (tag === "img") return "![" + (node.getAttribute("alt") || "") + "](" + (node.getAttribute("src") || "") + ")";
  if (tag === "br") return "\n";
  if (tag === "li") {
    const n = list === "ol" ? [...node.parentNode.children].indexOf(node) + 1 + "." : "-";
    return "\n" + n + " " + inner.trim().replace(/\n+/g, "\n  ");
  }
  if (tag === "blockquote") return "\n\n> " + inner.trim().replace(/\n/g, "\n> ") + "\n\n";
  if (/^(p|div|ul|ol|section|article|table|tr)$/.test(tag)) return "\n\n" + inner.trim() + "\n\n";
  return inner;
}
function run() {
  const doc = new DOMParser().parseFromString(inp.value, "text/html");
  out.value = md(doc.body).replace(/[ \t]+\n/g, "\n").replace(/\n{3,}/g, "\n\n").trim();
}
inp.oninput = run; run();
"""

JS["markdown-to-html"] = r"""
function inline(s) {
  const code = [];
  s = s.replace(/`([^`]+)`/g, (m, c) => "\u0000" + (code.push(c.replace(/&/g, "&amp;").replace(/</g, "&lt;")) - 1) + "\u0000");
  return s.replace(/!\[([^\]]*)\]\(([^)]+)\)/g, '<img src="$2" alt="$1">')
    .replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2">$1</a>')
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/\*([^*\n]+)\*/g, "<em>$1</em>")
    .replace(/\u0000(\d+)\u0000/g, (m, i) => "<code>" + code[i] + "</code>");
}
function run() {
  const out_ = [], lines = inp.value.split(/\r?\n/);
  for (let i = 0; i < lines.length; ) {
    const l = lines[i];
    let m;
    if (!l.trim()) { i++; continue; }
    if (l.startsWith("```")) {
      const body = [];
      for (i++; i < lines.length && !lines[i].startsWith("```"); i++) body.push(lines[i]);
      i++; out_.push("<pre><code>" + body.join("\n").replace(/&/g, "&amp;").replace(/</g, "&lt;") + "</code></pre>");
    } else if ((m = l.match(/^(#{1,6})\s+(.*)$/))) { out_.push(`<h${m[1].length}>${inline(m[2])}</h${m[1].length}>`); i++; }
    else if (/^\s*([-*+]|\d+\.)\s+/.test(l)) {
      const tag = /^\s*\d/.test(l) ? "ol" : "ul", items = [];
      for (; i < lines.length && /^\s*([-*+]|\d+\.)\s+/.test(lines[i]); i++) items.push("  <li>" + inline(lines[i].replace(/^\s*([-*+]|\d+\.)\s+/, "")) + "</li>");
      out_.push(`<${tag}>\n${items.join("\n")}\n</${tag}>`);
    } else if (l.startsWith(">")) {
      const q = [];
      for (; i < lines.length && lines[i].startsWith(">"); i++) q.push(lines[i].replace(/^>\s?/, ""));
      out_.push("<blockquote>" + inline(q.join(" ")) + "</blockquote>");
    } else {
      const p = [l];
      for (i++; i < lines.length && lines[i].trim() && !/^(#{1,6}\s|```|>|\s*([-*+]|\d+\.)\s)/.test(lines[i]); i++) p.push(lines[i]);
      out_.push("<p>" + inline(p.join("\n")) + "</p>");
    }
  }
  out.value = out_.join("\n");
}
inp.oninput = run; run();
"""

JS["ip-cidr-contains"] = r"""
function toInt(s) {
  const p = s.split(".");
  if (p.length !== 4 || p.some(o => !/^\d{1,3}$/.test(o) || +o > 255)) return null;
  return p.reduce((a, o) => ((a << 8) | +o) >>> 0, 0);
}
function run() {
  const [net, bits] = cidr.value.trim().split("/");
  const a = toInt(ip.value.trim()), n = toInt(net);
  if (a === null) { out.value = "Enter a valid IPv4 address"; return; }
  if (n === null || !/^\d{1,2}$/.test(bits || "") || +bits > 32) { out.value = "Enter a CIDR block such as 10.0.0.0/16"; return; }
  const mask = +bits === 0 ? 0 : (~0 << (32 - +bits)) >>> 0;
  out.value = ((a & mask) >>> 0) === ((n & mask) >>> 0) ? "✅ IP is inside CIDR range" : "❌ IP is outside CIDR range";
}
ip.oninput = run; cidr.oninput = run; run();
"""

JS["json-diff"] = r"""
const kind = v => Array.isArray(v) ? "array" : v === null ? "null" : typeof v;
function diff(a, b, p) {
  if (kind(a) === kind(b) && (kind(a) === "object" || kind(a) === "array")) {
    const lines = [];
    for (const k of new Set([...Object.keys(a), ...Object.keys(b)])) {
      const path = p ? p + "." + k : k;
      if (!Object.prototype.hasOwnProperty.call(a, k)) lines.push("+ " + path + ": " + JSON.stringify(b[k]));
      else if (!Object.prototype.hasOwnProperty.call(b, k)) lines.push("- " + path + ": " + JSON.stringify(a[k]));
      else lines.push(...diff(a[k], b[k], path));
    }
    return lines;
  }
  return JSON.stringify(a) === JSON.stringify(b) ? [] : ["~ " + (p || "(root)") + ": " + JSON.stringify(a) + " -> " + JSON.stringify(b)];
}
function run() {
  try {
    const res = diff(JSON.parse(a.value), JSON.parse(b.value), "");
    out.textContent = res.length ? res.join("\n") : "No differences found.";
  } catch (e) { out.textContent = "Invalid JSON: " + e.message; }
}
go.onclick = run; run();
"""

JS["json-minify"] = r"""
function run() {
  try {
    const min = JSON.stringify(JSON.parse(inp.value)), size = s => new TextEncoder().encode(s).length;
    out.value = min;
    stat.textContent = `Original: ${size(inp.value)} bytes -> Minified: ${size(min)} bytes`;
  } catch (e) { out.value = "Invalid JSON: " + e.message; stat.textContent = ""; }
}
inp.oninput = run; run();
"""

JS["jsonpath-tester"] = r"""
function evalPath(root, expr) {
  if (!expr.startsWith("$")) throw new Error("A path starts with $");
  const re = /(\.\.)?(?:\.?\[\s*(\*|-?\d+|'[^']*'|"[^"]*")\s*\]|\.?(\*|[^.\[\]]+))/y;
  re.lastIndex = 1;
  let cur = [root], end = 1, m;
  const kids = x => x && typeof x === "object" ? Object.values(x) : [];
  const all = x => [x, ...kids(x).flatMap(all)];
  while ((m = re.exec(expr))) {
    end = re.lastIndex;
    if (m[1]) cur = cur.flatMap(all);
    const key = m[2] !== undefined ? m[2] : m[3];
    cur = cur.flatMap(x => {
      if (key === "*") return kids(x);
      if (Array.isArray(x) && /^-?\d+$/.test(key)) return x.at(+key) === undefined ? [] : [x.at(+key)];
      const k = key.replace(/^(['"])(.*)\1$/, "$2");
      return x && typeof x === "object" && Object.prototype.hasOwnProperty.call(x, k) ? [x[k]] : [];
    });
  }
  if (end !== expr.length) throw new Error("This part is not supported: " + expr.slice(end));
  return cur;
}
function run() { try { out.textContent = JSON.stringify(evalPath(JSON.parse(inp.value), jp.value.trim()), null, 2); } catch (e) { out.textContent = e.message; } }
jp.oninput = run; inp.oninput = run; run();
"""

JS["jwt-expiration-checker"] = r"""
function run() {
  try {
    const p = JSON.parse(atob(inp.value.trim().split(".")[1].replace(/-/g, "+").replace(/_/g, "/")));
    const when = s => new Date(s * 1000).toISOString();
    const lines = [];
    if (p.iat) lines.push("Issued: " + when(p.iat));
    if (!p.exp) lines.push("No exp claim in token.");
    else {
      const left = Math.round(p.exp - Date.now() / 1000);
      lines.push("Expires: " + when(p.exp), "Status: " + (left > 0 ? "Valid (" + left + "s left)" : "Expired (" + -left + "s ago)"));
    }
    out.textContent = lines.join("\n");
  } catch (e) { out.textContent = "Invalid JWT"; }
}
inp.oninput = run; run();
"""
SUB["xml-formatter"] = [(r"/^<[^!?/][^>]*[^/]>$/.test(line)", r"/^<[^!?\/](?:[^>]*[^\/>])?>$/.test(line)")]

SUB["jwt-expiration-checker"] = [("eyJzdWIiOiIxMjMiLCJleHAiOjE4OTM0NTYwMDB9", "eyJzdWIiOiIxMjMiLCJpYXQiOjE3OTgzMjk2MDAsImV4cCI6MTg5MzQ1NjAwMH0")]

JS["k8s-yaml-validator"] = r"""
function run() {
  const s = inp.value, issues = [];
  for (const req of ["apiVersion", "kind", "metadata"]) if (!new RegExp("^" + req + ":", "m").test(s)) issues.push("❌ Missing " + req + ":");
  if (/^metadata:/m.test(s) && !/^metadata:[^\n]*\n(?:[ \t]+[^\n]*\n|\s*\n)*?[ \t]+(name|generateName):\s*\S/m.test(s + "\n") && !/^metadata:\s*\{[^}]*name:/m.test(s))
    issues.push("❌ Missing metadata.name");
  if (/^kind:\s*(Deployment|StatefulSet|DaemonSet|Pod|Job|CronJob|ReplicaSet)\b/m.test(s) && !/^\s*limits:/m.test(s)) issues.push("⚠️ Consider setting resources.requests and resources.limits");
  out.textContent = issues.length ? issues.join("\n") : "✅ Core Kubernetes fields present.";
}
inp.oninput = run; run();
"""

JS["meta-tag-generator"] = r"""
const esc = s => s.replace(/&/g, "&amp;").replace(/"/g, "&quot;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
function run() {
  out.value = `<title>${esc(t.value)}</title>\n<meta name="description" content="${esc(d.value)}" />\n<link rel="canonical" href="${esc(u.value)}" />\n<meta property="og:title" content="${esc(t.value)}" />\n<meta property="og:description" content="${esc(d.value)}" />\n<meta property="og:url" content="${esc(u.value)}" />\n<meta name="twitter:card" content="summary_large_image" />`;
}
[t, d, u].forEach(el => el.oninput = run); run();
"""

JS["rot13-caesar-cipher"] = r"""
function run() {
  const n = parseInt(shift.value, 10), k = ((Number.isNaN(n) ? 13 : n) % 26 + 26) % 26;
  out.value = inp.value.replace(/[a-z]/gi, c => {
    const b = c <= "Z" ? 65 : 97;
    return String.fromCharCode(((c.charCodeAt(0) - b + k) % 26) + b);
  });
}
shift.oninput = run; inp.oninput = run; run();
"""

JS["semver-comparator"] = r"""
function parse(v) {
  const m = v.match(/^v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$/);
  return m && { core: [+m[1], +m[2], +m[3]], pre: m[4] ? m[4].split(".") : [] };
}
function cmp(x, y) {
  for (let i = 0; i < 3; i++) if (x.core[i] !== y.core[i]) return x.core[i] > y.core[i] ? 1 : -1;
  if (!x.pre.length || !y.pre.length) return x.pre.length ? -1 : y.pre.length ? 1 : 0;
  for (let i = 0; i < Math.max(x.pre.length, y.pre.length); i++) {
    const p = x.pre[i], q = y.pre[i];
    if (p === undefined) return -1;
    if (q === undefined) return 1;
    if (p === q) continue;
    const pn = /^\d+$/.test(p), qn = /^\d+$/.test(q);
    if (pn && qn) return +p > +q ? 1 : -1;
    if (pn !== qn) return pn ? -1 : 1;
    return p > q ? 1 : -1;
  }
  return 0;
}
function run() {
  const x = parse(a.value.trim()), y = parse(b.value.trim());
  if (!x || !y) { out.value = "Enter versions like 2.1.4 or 2.2.0-beta.1"; return; }
  const r = cmp(x, y);
  out.value = r === 0 ? "Equal" : a.value.trim() + (r > 0 ? " > " : " < ") + b.value.trim();
}
a.oninput = run; b.oninput = run; run();
"""

JS["sql-to-json"] = r"""
function values(text) {
  const rows = []; let row = null, cell = "", quoted = false, wasStr = false, depth = 0;
  const done = () => {
    const v = cell.trim();
    row.push(wasStr ? cell : /^null$/i.test(v) ? null : /^(true|false)$/i.test(v) ? v.toLowerCase() === "true" : /^-?(\d+\.?\d*|\.\d+)(e[+-]?\d+)?$/i.test(v) ? Number(v) : v);
    cell = ""; wasStr = false;
  };
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === "'" && text[i + 1] === "'") { cell += "'"; i++; }
      else if (c === "'") quoted = false;
      else cell += c;
    } else if (!row) { if (c === "(") row = []; else if (c === ";") break; }
    else if (c === "'" && !cell.trim()) { quoted = wasStr = true; cell = ""; }
    else if (c === "(") { depth++; cell += c; }
    else if (c === ")" && depth) { depth--; cell += c; }
    else if (c === ")") { done(); rows.push(row); row = null; }
    else if (c === "," && !depth) done();
    else if (!wasStr) cell += c;
  }
  return rows;
}
function run() {
  const all = [];
  for (const m of inp.value.matchAll(/INSERT\s+INTO\s+[^(]+\(([^)]*)\)\s*VALUES\s*/gi)) {
    const cols = m[1].split(",").map(s => s.trim().replace(/["`\[\]]/g, ""));
    for (const r of values(inp.value.slice(m.index + m[0].length))) all.push(Object.fromEntries(cols.map((c, i) => [c, r[i] === undefined ? null : r[i]])));
  }
  out.value = all.length ? JSON.stringify(all, null, 2) : "Expected INSERT INTO tbl (col1, col2) VALUES (...)";
}
inp.oninput = run; run();
"""

JS["svg-previewer"] = r"""
function run() {
  const svg = new DOMParser().parseFromString(inp.value, "text/html").querySelector("svg");
  if (svg) {
    svg.querySelectorAll("script,foreignObject").forEach(n => n.remove());
    for (const el of [svg, ...svg.querySelectorAll("*")])
      for (const a of [...el.attributes]) if (/^on/i.test(a.name) || /^\s*javascript:/i.test(a.value)) el.removeAttribute(a.name);
    prev.replaceChildren(document.importNode(svg, true));
  } else prev.textContent = "No <svg> element found.";
  out.value = "data:image/svg+xml;utf8," + encodeURIComponent(inp.value.trim());
}
inp.oninput = run; run();
"""

JS["url-query-builder"] = r"""
function run() {
  try {
    const u = new URL(base.value.trim());
    const pairs = params.value.split(/\r?\n/).map(l => [l.indexOf("="), l]).filter(([i]) => i > 0).map(([i, l]) => [l.slice(0, i).trim(), l.slice(i + 1).trim()]);
    pairs.forEach(([k]) => u.searchParams.delete(k));
    pairs.forEach(([k, v]) => u.searchParams.append(k, v));
    out.value = u.toString();
  } catch (e) { out.value = "Invalid base URL"; }
}
base.oninput = run; params.oninput = run; run();
"""

JS["xml-to-json"] = r"""
function nodeToJson(n) {
  const obj = {};
  for (const a of n.attributes) obj["@" + a.name] = a.value;
  const kids = Array.from(n.childNodes).filter(c => c.nodeType === 1 || ((c.nodeType === 3 || c.nodeType === 4) && c.nodeValue.trim()));
  if (!kids.some(c => c.nodeType === 1)) {
    const text = kids.map(c => c.nodeValue).join("").trim();
    if (!Object.keys(obj).length) return text;
    if (text) obj["#text"] = text;
    return obj;
  }
  for (const c of kids) {
    if (c.nodeType !== 1) { obj["#text"] = ((obj["#text"] || "") + " " + c.nodeValue.trim()).trim(); continue; }
    const v = nodeToJson(c);
    if (Object.prototype.hasOwnProperty.call(obj, c.nodeName)) {
      if (!Array.isArray(obj[c.nodeName])) obj[c.nodeName] = [obj[c.nodeName]];
      obj[c.nodeName].push(v);
    } else obj[c.nodeName] = v;
  }
  return obj;
}
function run() {
  const doc = new DOMParser().parseFromString(inp.value, "application/xml");
  out.value = doc.querySelector("parsererror") ? "Invalid XML" : JSON.stringify({ [doc.documentElement.nodeName]: nodeToJson(doc.documentElement) }, null, 2);
}
inp.oninput = run; run();
"""

JS["hex-to-ascii"] = r"""
function toText() {
  const hex = inp.value.replace(/0x/gi, "").replace(/[^0-9a-f]/gi, "");
  out.value = new TextDecoder().decode(new Uint8Array((hex.match(/.{1,2}/g) || []).map(h => parseInt(h, 16))));
}
function toHex() { inp.value = Array.from(new TextEncoder().encode(out.value), b => b.toString(16).padStart(2, "0")).join(" "); }
inp.oninput = toText; out.oninput = toHex; toText();
"""
SUB["hex-to-ascii"] = [('<input id="out" class="da-input" readonly />', '<input id="out" class="da-input" aria-label="Text (edit to get hex)" placeholder="Text" />')]

JS["hex-rgb-converter"] = r"""
function hsl(r, g, b) {
  r /= 255; g /= 255; b /= 255;
  const max = Math.max(r, g, b), min = Math.min(r, g, b), d = max - min, l = (max + min) / 2;
  const s = d ? d / (1 - Math.abs(2 * l - 1)) : 0;
  let h = !d ? 0 : max === r ? ((g - b) / d) % 6 : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  h = Math.round(h * 60); if (h < 0) h += 360;
  return `hsl(${h}, ${Math.round(s * 100)}%, ${Math.round(l * 100)}%)`;
}
function run() {
  let v = inp.value.trim().replace(/^#/, "");
  if (/^[0-9a-f]{3}$/i.test(v)) v = v.replace(/./g, "$&$&");
  if (!/^[0-9a-f]{6}$/i.test(v)) { out.textContent = "Enter a 3 or 6 digit hex color (e.g. #2563eb)"; return; }
  const n = parseInt(v, 16), r = (n >> 16) & 255, g = (n >> 8) & 255, b = n & 255;
  swatch.style.background = "#" + v;
  out.textContent = `HEX: #${v.toLowerCase()}\nRGB: rgb(${r}, ${g}, ${b})\nHSL: ${hsl(r, g, b)}`;
}
inp.oninput = run; run();
"""

JS["px-rem-converter"] = r"""
const round = n => +n.toFixed(4);
function fromPx() { const b = +base.value || 16, p = +px.value || 0; rem.value = round(p / b); out.value = `${p}px = ${round(p / b)}rem`; }
function fromRem() { const b = +base.value || 16, r = +rem.value || 0; px.value = round(r * b); out.value = `${r}rem = ${round(r * b)}px`; }
base.oninput = fromPx; px.oninput = fromPx; rem.oninput = fromRem; fromPx();
"""

JS["http-header-inspector"] = r"""
const SEC = ["strict-transport-security", "content-security-policy", "x-content-type-options", "x-frame-options", "referrer-policy"];
const esc = s => s.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
function run() {
  const map = new Map(), rows = [];
  for (const line of inp.value.split(/\r?\n/)) {
    const i = line.indexOf(":");
    if (i > 0) {
      const k = line.slice(0, i).trim(), v = line.slice(i + 1).trim();
      map.set(k.toLowerCase(), v); rows.push(`<tr><td><code>${esc(k)}</code></td><td>${esc(v)}</td></tr>`);
    }
  }
  parsed.innerHTML = rows.length ? "<thead><tr><th>Header</th><th>Value</th></tr></thead><tbody>" + rows.join("") + "</tbody>" : "";
  audit.innerHTML = SEC.map(h => `<div>${map.has(h) ? "✅" : "⚠️"} <code>${h}</code>: ${map.has(h) ? esc(map.get(h)) : "missing"}</div>`).join("");
}
inp.oninput = run; run();
"""

JS["ssl-cert-decoder"] = None  # script unchanged, only a sample is added
SUB["ssl-cert-decoder"] = [('-----END CERTIFICATE-----"></textarea>', '-----END CERTIFICATE-----">' + SAMPLE_PEM + '</textarea>')]

FAVICON_SAMPLE = r"""
(() => {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const x = c.getContext("2d"); x.fillStyle = "#1d4ed8"; x.fillRect(0, 0, 512, 512);
  x.fillStyle = "#fff"; x.font = "bold 320px sans-serif"; x.textAlign = "center"; x.textBaseline = "middle"; x.fillText("D", 256, 276);
  const img = new Image(); img.onload = () => make(img); img.src = c.toDataURL();
})();
"""
JS["favicon-generator"] = r"""
function make(img) {
  links.innerHTML = "";
  for (const sz of [16, 32, 180, 512]) {
    const c = document.createElement("canvas"); c.width = c.height = sz;
    c.getContext("2d").drawImage(img, 0, 0, sz, sz);
    const a = document.createElement("a"); a.href = c.toDataURL("image/png"); a.download = `icon-${sz}.png`;
    a.className = "btn-action btn-primary"; a.style.textDecoration = "none"; a.textContent = `Download ${sz}x${sz}`;
    links.appendChild(a);
  }
}
file.onchange = () => {
  const f = file.files[0]; if (!f) return;
  const img = new Image(); img.onload = () => make(img); img.src = URL.createObjectURL(f);
};
""" + FAVICON_SAMPLE

OWASP = """[["A01 Broken Access Control", "Enforce server-side authorization on every route"],
["A02 Security Misconfiguration", "Disable debug endpoints and set security headers"],
["A03 Software Supply Chain Failures", "Pin, audit and verify dependencies and build pipelines"],
["A04 Cryptographic Failures", "Use TLS and strong password hashing (Argon2 or bcrypt)"],
["A05 Injection", "Use parameterized queries and escape output (includes XSS)"],
["A06 Insecure Design", "Threat-model features before building them"],
["A07 Authentication Failures", "Use MFA, rate limits and secure session handling"],
["A08 Software or Data Integrity Failures", "Verify signatures on updates and serialized data"],
["A09 Security Logging and Alerting Failures", "Log security events and alert on them"],
["A10 Mishandling of Exceptional Conditions", "Fail closed and handle errors without leaking details"]]"""


def apply():
    changed = 0
    for slug in sorted(set(JS) | set(SUB)):
        page = PUBLIC / slug / "index.html"
        html = before = page.read_text()
        for old, new in SUB.get(slug, []):
            if new not in html:
                assert old in html, (slug, old)
                html = html.replace(old, new, 1)
        if JS.get(slug):
            code = JS[slug].strip("\n")
            html, n = re.subn(r'(</main>\s*<script>).*?((?:\n[ \t]*\(function\(\)\{\s*var card = document\.querySelector\("\.tool-card"\).*?)?</script>)', lambda m: m[1] + "\n" + code + "\n    " + m[2], html, count=1, flags=re.S)
            assert n == 1, slug
        if slug == "px-rem-converter" and 'id="rem"' not in html:
            html, n = re.subn(r'<input id="px"[^>]*/></label>', lambda m: m[0] + '\n<label>Value (rem) <input id="rem" type="number" step="0.0625" class="da-input" style="width:110px;" /></label>', html, count=1)
            assert n == 1, slug
        if slug == "http-header-inspector" and 'id="parsed"' not in html:
            html, n = re.subn(r'(<div[^>]*id="audit")', r'<div style="overflow-x:auto"><table id="parsed" class="da-table"></table></div>\1', html, count=1)
            assert n == 1, slug
        if html != before:
            page.write_text(html); changed += 1

    page = PUBLIC / "ref-owasp-top-10" / "index.html"
    html = before = page.read_text()
    if "A10 Mishandling" not in html:
        html, n = re.subn(r'\[\s*\["Broken Access Control".*?\]\s*\]', lambda m: OWASP, html, count=1, flags=re.S)
        assert n == 1, "owasp"
        html = html.replace("OWASP Top 10 Security Checklist</h1>", "OWASP Top 10 (2025) Security Checklist</h1>")
    if html != before:
        page.write_text(html); changed += 1
    print("pages changed:", changed)


def fix_seo():
    """Point the HEX alias at the HEX tool, and keep only main pages in the sitemap."""
    page = PUBLIC / "hex-to-rgb-converter" / "index.html"
    html = page.read_text()
    new = html.replace("https://devarmory.org/color-contrast-checker/", "https://devarmory.org/hex-rgb-converter/")
    if new != html:
        page.write_text(new)

    def keep(m):
        loc = re.search(r"<loc>https://devarmory\.org/(.*?)</loc>", m[0])
        f = PUBLIC / loc[1] / "index.html" if loc else None
        if not f or not f.is_file():
            return m[0]
        c = re.search(r'<link rel="canonical" href="([^"]+)"', f.read_text())
        return "" if c and c[1] != "https://devarmory.org/" + loc[1] else m[0]

    sm = PUBLIC / "sitemap.xml"
    xml = sm.read_text()
    new, _ = re.subn(r"[ \t]*<url>.*?</url>\n?", keep, xml, flags=re.S)
    if new != xml:
        sm.write_text(new)
    print("sitemap URLs:", new.count("<loc>"))


if __name__ == "__main__":
    apply()
    fix_seo()
