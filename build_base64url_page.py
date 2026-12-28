#!/usr/bin/env python3
"""
Builds public/base64url-encoder/index.html from the current public/base64-encoder/index.html,
then links it from the related pages, sitemap.xml and llms.txt. Safe to run again.

It does NOT use build_all_seo.py. That builder predates the pages merged on 2026-12-19 and
would bring back about 150 pages that now redirect (see DA-MERGED-PAGES in public/.htaccess).
"""
import html
import json
import os
import re
from datetime import date

PUBLIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
SLUG = "base64url-encoder"
URL = f"https://devarmory.org/{SLUG}/"
TITLE = "Base64URL Encoder & Decoder: URL-Safe Base64 Online | DevArmory"
H1 = "Base64URL Encoder & Decoder"
DESC = ("Encode text to URL-safe Base64 or decode it back as you type. Uses - and _ instead of + and /, "
        "with optional = padding. Runs in your browser, nothing is uploaded.")


def read(rel):
    with open(os.path.join(PUBLIC, rel), encoding="utf-8") as f:
        return f.read()


def write(rel, text):
    path = os.path.join(PUBLIC, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def once(pattern, repl, doc, flags=0):
    doc, n = re.subn(pattern, lambda _m: repl, doc, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f"Template changed, pattern not found: {pattern}")
    return doc


def code(name, text):
    return f'<pre class="seo-code" data-snippet="{name}">{html.escape(text.strip(chr(10)), quote=False)}</pre>'


def table(head, rows):
    th = "".join(f"<th>{h}</th>" for h in head)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="seo-table-wrap"><table class="seo-table"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


FAQS = [
    ("Is Base64URL the same as Base64?",
     "Almost. The data is encoded the same way, but + becomes - and / becomes _, and the = padding at the end is usually left off. RFC 4648 section 5 defines it."),
    ("Do I need to URL-encode a Base64URL string?",
     "No. Without padding it only contains letters, digits, - and _, which are all safe in a URL path or query string. If you keep the = padding, encode it as %3D in a query value to be safe."),
    ("How do I add the missing padding back?",
     "Add = until the length is a multiple of 4. A remainder of 2 needs two, a remainder of 3 needs one, and a remainder of 1 means the string is broken."),
    ("Can I decode a JWT here?",
     "Yes, one part at a time. The header and payload of a signed JWT are Base64URL text. The signature is binary, so it shows as hex. The JWT Inspector decodes the whole token at once."),
    ("Is Base64URL encryption?",
     "No. Anyone can decode it without a key, so don't use it to hide passwords or tokens."),
    ("Is my text sent anywhere?",
     "No. Encoding and decoding run in your browser, and what you type is not uploaded."),
]

PANEL = """<div class="tool-panel active" id="panel-base64">
          <div class="tool-controls-row">
            <div class="controls-left">
              <button type="button" class="btn-action btn-primary" id="b64uModeEncode" aria-pressed="true">Encode</button>
              <button type="button" class="btn-action" id="b64uModeDecode" aria-pressed="false">Decode</button>
              <label id="b64uPaddingWrap" style="display:inline-flex;align-items:center;gap:6px;font-size:0.85rem;color:var(--text-main);cursor:pointer;"><input type="checkbox" id="b64uPadding"> Keep = padding</label>
            </div>
            <div class="controls-right">
              <button type="button" class="btn-action" id="b64uSwap">⇄ Swap</button>
              <button type="button" class="btn-action" id="b64uClear">Clear</button>
              <button type="button" class="btn-action" id="b64uCopy">📋 Copy Result</button>
            </div>
          </div>

          <div class="editor-split" style="flex:none;min-height:0;">
            <div class="editor-box">
              <div class="editor-header"><label for="b64uInput" id="b64uInLabel">Text</label></div>
              <textarea class="code-textarea" style="flex:none;height:170px;resize:vertical;" id="b64uInput" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="Type or paste text to encode..."></textarea>
            </div>
            <div class="editor-box">
              <div class="editor-header"><label for="b64uOutput" id="b64uOutLabel">Base64URL</label></div>
              <textarea class="code-textarea" style="flex:none;height:170px;resize:vertical;" id="b64uOutput" readonly spellcheck="false" placeholder="Result appears here as you type"></textarea>
            </div>
          </div>
          <input type="text" id="b64uMode" value="encode" hidden aria-hidden="true" tabindex="-1">
          <p id="b64uStatus" role="status" aria-live="polite" style="margin:0;font-size:0.85rem;color:var(--text-dim);min-height:1.4em;"></p>

          <div class="seo-article-card">
            @@ARTICLE@@
          </div>
</div>"""

ARTICLE = "\n".join([
    "<h2>URL-safe Base64, explained</h2>",
    "<p>Standard Base64 uses <code>+</code>, <code>/</code> and <code>=</code>. All three mean something else in a URL: many servers read <code>+</code> as a space, <code>/</code> splits the path, and <code>=</code> separates names from values. <strong>Base64URL</strong> fixes that with two swaps and by dropping the padding.</p>",
    table(["Standard Base64", "Base64URL"], [
        ["<code>+</code>", "<code>-</code> (hyphen)"],
        ["<code>/</code>", "<code>_</code> (underscore)"],
        ["<code>=</code> padding at the end", "Usually removed"],
    ]),
    "<h3>Examples</h3>",
    table(["Text", "Base64", "Base64URL"], [
        ["<code>ok&gt;&gt;?</code>", "<code>b2s+Pj8=</code>", "<code>b2s-Pj8</code>"],
        ["<code>José?</code>", "<code>Sm9zw6k/</code>", "<code>Sm9zw6k_</code>"],
        ["<code>~~~???</code>", "<code>fn5+Pz8/</code>", "<code>fn5-Pz8_</code>"],
    ]),
    "<p>Decode mode accepts both kinds, with or without padding, so you don't need to know which one you have.</p>",
    "<h3>Base64URL in JavaScript (browser)</h3>",
    code("browser", """
function toBase64Url(text) {
  const bytes = new TextEncoder().encode(text);
  const bin = Array.from(bytes, (b) => String.fromCharCode(b)).join('');
  return btoa(bin).replace(/\\+/g, '-').replace(/\\//g, '_').replace(/=+$/, '');
}

function fromBase64Url(str) {
  const b64 = str.replace(/-/g, '+').replace(/_/g, '/');
  const bin = atob(b64.padEnd(Math.ceil(b64.length / 4) * 4, '='));
  return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
}
"""),
    "<p>Calling <code>atob()</code> on the raw string fails with <code>InvalidCharacterError</code> if it contains <code>-</code> or <code>_</code>, which is why the characters are swapped first.</p>",
    "<h3>Node.js</h3>",
    code("node", """
const encoded = Buffer.from('José?', 'utf8').toString('base64url');   // Sm9zw6k_
const decoded = Buffer.from(encoded, 'base64url').toString('utf8');   // José?
"""),
    "<h3>Python</h3>",
    code("python", """
import base64

def to_base64url(text: str) -> str:
    return base64.urlsafe_b64encode(text.encode("utf-8")).rstrip(b"=").decode("ascii")

def from_base64url(value: str) -> str:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)).decode("utf-8")
"""),
    "<p>Python's <code>urlsafe_b64encode</code> keeps the padding, and <code>urlsafe_b64decode</code> raises <code>Incorrect padding</code> without it. Use the <code>urlsafe_</code> version to decode: plain <code>b64decode</code> silently skips <code>-</code> and <code>_</code> by default and returns the wrong bytes.</p>",
    "<h3>Command line (macOS and Linux)</h3>",
    code("shell", """
printf '%s' 'José?' | base64 | tr '+/' '-_' | tr -d '=\\n'
"""),
    "<h3>Where you'll see it</h3>",
    "<ul><li>JSON Web Tokens: the header, payload and signature are each Base64URL. Read a whole token with the <a href=\"/jwt-inspector/\">JWT Inspector</a>.</li>"
    "<li>OAuth PKCE code challenges, and WebAuthn (passkey) credential IDs in JSON.</li>"
    "<li>Anything that puts data in a link or a file name.</li></ul>",
    "<p>For email attachments and <code>data:</code> URIs, use standard Base64 with the <a href=\"/base64-encoder/\">Base64 and URL encoder</a>. The <a href=\"/guides/base64-vs-base64url/\">Base64 vs Base64URL guide</a> compares the two side by side.</p>",
    "<h3>Common questions</h3>",
    '<div class="faq-grid">' + "".join(
        f'<div class="faq-item"><h4>{html.escape(q, quote=False)}</h4><p>{html.escape(a, quote=False)}</p></div>' for q, a in FAQS) + "</div>",
])


def panel_bounds(doc, panel_id):
    start = doc.index(f'<div class="tool-panel active" id="{panel_id}">')
    depth = 0
    for tok in re.finditer(r"<div\b|</div>", doc[start:]):
        depth += 1 if tok.group(0) != "</div>" else -1
        if depth == 0:
            return start, start + tok.end()
    raise SystemExit("Panel end not found")


def json_ld():
    graph = [
        {"@type": "SoftwareApplication", "name": f"DevArmory {H1}", "operatingSystem": "All",
         "applicationCategory": "DeveloperApplication",
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "publisher": {"@type": "Organization", "name": "Supply4u Studio", "url": "https://supply4uapps.com"},
         "url": URL, "description": DESC},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "DevArmory", "item": "https://devarmory.org/"},
            {"@type": "ListItem", "position": 2, "name": H1, "item": URL}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQS]},
    ]
    body = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f'<script type="application/ld+json">\n{body}\n  </script>'


def build_page():
    doc = read("base64-encoder/index.html")
    t, d = html.escape(TITLE), html.escape(DESC, quote=True)
    doc = once(r"<title>.*?</title>", f"<title>{t}</title>", doc)
    doc = once(r'<meta name="description" content=".*?">', f'<meta name="description" content="{d}">', doc)
    doc = once(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{URL}">', doc)
    for prop, val in (("og:title", t), ("og:description", d), ("og:url", URL)):
        doc = once(rf'<meta property="{prop}" content=".*?">', f'<meta property="{prop}" content="{val}">', doc)
    for name, val in (("twitter:title", t), ("twitter:description", d)):
        doc = once(rf'<meta name="{name}" content=".*?">', f'<meta name="{name}" content="{val}">', doc)
    doc = once(r'<script type="application/ld\+json">.*?</script>', json_ld(), doc, re.S)
    doc = once(r'<h1 class="current-tool-title" id="activeToolHeading">.*?</h1>',
               f'<h1 class="current-tool-title" id="activeToolHeading">{html.escape(H1)}</h1>', doc)
    start, end = panel_bounds(doc, "panel-base64")
    doc = doc[:start] + PANEL.replace("@@ARTICLE@@", ARTICLE) + doc[end:]
    doc = once(r'(?=\n</body>)', '\n  <script src="/base64url.js?v=1"></script>', doc)
    write(f"{SLUG}/index.html", doc)


def add_after(rel, anchor, addition):
    doc = read(rel)
    if f'href="/{SLUG}/"' in doc:
        return False
    if doc.count(anchor) != 1:
        raise SystemExit(f"{rel}: expected the anchor once, found {doc.count(anchor)}")
    write(rel, doc.replace(anchor, anchor + addition))
    return True


def link_related():
    link = f'href="/{SLUG}/"'
    changed = []
    spots = {
        "base64-encoder": ("in browser memory without exposing credentials to external servers.</p>",
            f'\n          <p>Putting the result in a link, file name or JWT? Use the <a {link}>Base64URL encoder and decoder</a>, which swaps <code>+</code> and <code>/</code> for <code>-</code> and <code>_</code>.</p>'),
        "guides/base64-vs-base64url": ("and omits trailing = padding (used in JWTs).</p>\n              \n",
            f'              <p><strong>Need to convert something?</strong> Open the <a {link}>Base64URL encoder and decoder</a>.</p>\n'),
        "jwt-inspector": ("<li><strong>Zero Network Calls:</strong> Inspect auth tokens with complete peace of mind.</li>\n          </ul>",
            f'\n          <p>To encode or decode a single part of a token, use the <a {link}>Base64URL encoder and decoder</a>.</p>'),
    }
    for slug, (anchor, extra) in spots.items():
        if add_after(f"{slug}/index.html", anchor, extra):
            changed.append(slug)
    return changed


def update_sitemap(changed):
    today = date.today().isoformat()
    xml = read("sitemap.xml")
    if f"<loc>{URL}</loc>" not in xml:
        m = re.search(r"  <url><loc>https://devarmory\.org/base64-encoder/</loc>.*?</url>\n", xml)
        xml = xml[:m.end()] + f"  <url><loc>{URL}</loc><lastmod>{today}</lastmod><changefreq>weekly</changefreq><priority>0.8</priority></url>\n" + xml[m.end():]
    for slug in changed:
        xml = once(rf"<loc>https://devarmory\.org/{re.escape(slug)}/</loc><lastmod>[^<]+</lastmod>",
                   f"<loc>https://devarmory.org/{slug}/</loc><lastmod>{today}</lastmod>", xml)
    write("sitemap.xml", xml)
    txt = read("llms.txt")
    if URL not in txt:
        a = "[Base64 & URL Encoder](https://devarmory.org/base64-encoder/), "
        assert txt.count(a) == 1
        txt = txt.replace(a, a + f"[Base64URL Encoder]({URL}), ")
    newest = max(re.findall(r"<lastmod>([^<]+)</lastmod>", xml))
    txt = once(r"\(\d+ (?:indexed )?URLs, updated [\d-]+\)", f"({xml.count('<loc>')} URLs, updated {newest})", txt)
    write("llms.txt", txt)


build_page()
changed = link_related()
update_sitemap(changed)
print("Built", SLUG, "| linked from:", ", ".join(changed) or "already linked")
