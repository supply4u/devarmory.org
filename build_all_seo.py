#!/usr/bin/env python3
"""
DevArmory Full SEO & Programmatic Page Builder (v3.0)
- Eliminates 100 KB duplicate-HTML bloat by stripping inactive .tool-panel blocks on every subpage.
- Fixes og:description / twitter:description per page.
- Adds SoftwareApplication + BreadcrumbList + FAQPage JSON-LD structured data.
- Generates 179 live, pre-loaded interactive pages (31 core + 9 converters + 40 cron + 24 chmod + 30 regex + 45 HTTP status).
- Updates public/sitemap.xml (with lastmod) and public/llms.txt.
"""

import html as html_lib
import json
import os
import re
from datetime import date

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(ROOT_DIR, "public")
BASE_HTML_PATH = os.path.join(PUBLIC_DIR, "index.html")
TODAY = date.today().isoformat()

# Remember each page's content and its sitemap date before rebuilding, so the sitemap only
# moves <lastmod> for pages whose HTML actually changed (Google distrusts dates that always move).
import hashlib
def _page_hash(path):
    try:
        with open(path, "rb") as _f:
            return hashlib.md5(_f.read()).hexdigest()
    except FileNotFoundError:
        return None
_OLD_HASH = {}
for _dir, _subdirs, _files in os.walk(PUBLIC_DIR):
    if "index.html" in _files:
        _OLD_HASH[os.path.join(_dir, "index.html")] = _page_hash(os.path.join(_dir, "index.html"))
_OLD_LASTMOD = {}
try:
    with open(os.path.join(PUBLIC_DIR, "sitemap.xml"), "r", encoding="utf-8") as _sf:
        _OLD_LASTMOD = dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", _sf.read()))
except FileNotFoundError:
    pass

# Load base index.html
with open(BASE_HTML_PATH, "r", encoding="utf-8") as f:
    BASE_HTML = f.read()

# Load TOOLS_SEO from existing generate_seo_pages.py without executing its file-write loop
with open(os.path.join(ROOT_DIR, "generate_seo_pages.py"), "r", encoding="utf-8") as f:
    gen_src = f.read()
tools_seo_src = gen_src.split("for tool in TOOLS_SEO:")[0]
ns = {"__file__": os.path.join(ROOT_DIR, "generate_seo_pages.py")}
exec(tools_seo_src, ns)
CORE_TOOLS = ns["TOOLS_SEO"]


def find_panel_bounds(doc: str):
    """Return list of (start_idx, end_idx, panel_id) for every <div class="tool-panel..." id="panel-..."> block."""
    pattern = re.compile(r'<div class="tool-panel(?:\s+active)?" id="panel-([^"]+)">')
    matches = list(pattern.finditer(doc))
    bounds = []
    for m in matches:
        start = m.start()
        panel_id = m.group(1)
        depth = 0
        pos = start
        token_re = re.compile(r'<div\b|</div>')
        end = -1
        for tok in token_re.finditer(doc, pos):
            if tok.group(0).startswith('<div'):
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    end = tok.end()
                    break
        if end != -1:
            bounds.append((start, end, panel_id))
    return bounds


H1_OVERRIDES_PATH = os.path.join(ROOT_DIR, "h1_overrides.json")
H1_OVERRIDES = json.load(open(H1_OVERRIDES_PATH, encoding="utf-8")) if os.path.exists(H1_OVERRIDES_PATH) else {}

PANEL_BOUNDS = find_panel_bounds(BASE_HTML)
assert len(PANEL_BOUNDS) >= 25, f"Expected >=25 tool panels, found {len(PANEL_BOUNDS)}"


def strip_inactive_panels(doc: str, keep_panel_id: str) -> str:
    """Remove all .tool-panel blocks except keep_panel_id, reducing subpages from ~100KB to ~28KB."""
    bounds = find_panel_bounds(doc)
    out = []
    last = 0
    for start, end, pid in bounds:
        out.append(doc[last:start])
        if pid == keep_panel_id:
            panel_html = doc[start:end]
            panel_html = re.sub(
                r'^<div class="tool-panel(?:\s+active)?" id="panel-' + re.escape(pid) + r'">',
                f'<div class="tool-panel active" id="panel-{pid}">',
                panel_html,
                count=1,
            )
            out.append(panel_html)
        last = end
    out.append(doc[last:])
    return "".join(out)


def extract_faqs(article_body: str):
    faqs = []
    for m in re.finditer(r'<h4>(.*?)</h4>\s*<p>(.*?)</p>', article_body, flags=re.DOTALL):
        q = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        a = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        if q and a:
            faqs.append((html_lib.unescape(q), html_lib.unescape(a)))
    return faqs


def build_json_ld(page: dict, canonical_url: str, faqs: list) -> str:
    graph = []
    if page.get("is_info"):
        graph.append({
            "@type": "WebPage",
            "name": page["title"],
            "url": canonical_url,
            "description": page["meta_desc"],
        })
    else:
        graph.append({
            "@type": "SoftwareApplication",
            "name": f"DevArmory {page['h1']}",
            "operatingSystem": "All",
            "applicationCategory": "DeveloperApplication",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "publisher": {
                "@type": "Organization",
                "name": "Supply4u Studio",
                "url": "https://supply4uapps.com",
            },
            "url": canonical_url,
            "description": page["meta_desc"],
        })

    # BreadcrumbList
    crumbs = [{"@type": "ListItem", "position": 1, "name": "DevArmory", "item": "https://devarmory.org/"}]
    if page.get("parent_name") and page.get("parent_url"):
        crumbs.append({
            "@type": "ListItem",
            "position": 2,
            "name": page["parent_name"],
            "item": page["parent_url"],
        })
        crumbs.append({
            "@type": "ListItem",
            "position": 3,
            "name": page["h1"],
            "item": canonical_url,
        })
    else:
        crumbs.append({
            "@type": "ListItem",
            "position": 2,
            "name": page["h1"],
            "item": canonical_url,
        })
    graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})

    # FAQPage
    if faqs:
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
                for q, a in faqs
            ],
        })

    payload = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=2)
    return f'  <script type="application/ld+json">\n{payload}\n  </script>'


def render_related_links(title: str, links: list) -> str:
    if not links:
        return ""
    items = "".join(
        f'<a href="{href}" style="display:inline-flex;align-items:center;padding:6px 12px;border-radius:8px;background:rgba(56,189,248,0.09);border:1px solid rgba(56,189,248,0.22);color:var(--accent-cyan);font-size:0.82rem;font-weight:600;text-decoration:none;">{html_lib.escape(label)}</a>'
        for label, href in links
    )
    return f'''
          <div style="margin-top:20px;padding-top:16px;border-top:1px solid var(--border-subtle);">
            <h3 style="margin-bottom:10px;">{html_lib.escape(title)}</h3>
            <div style="display:flex;flex-wrap:wrap;gap:8px;">{items}</div>
          </div>'''


def build_page(page: dict):
    slug = page["slug"]
    tool_id = page["id"]
    canonical_url = page.get("canonical_override", f"https://devarmory.org/{slug}/")

    doc = strip_inactive_panels(BASE_HTML, tool_id)

    # The template (public/index.html) only holds a one-line link card for the legal panels.
    # The full Privacy Policy and Terms text lives in legal/<id>_panel.html; put it back here so
    # a rebuild never replaces /privacy/, /cookies/ or /terms/ with the placeholder.
    legal_file = os.path.join(ROOT_DIR, "legal", f"{tool_id}_panel.html")
    if page.get("is_info") and os.path.exists(legal_file):
        placeholder = re.search(rf'<div class="legal-card"><p><a href="/{tool_id}/">[^<]*</a></p></div>', doc)
        if not placeholder:
            raise SystemExit(f"Legal placeholder for {tool_id} not found in the template; not building {slug}.")
        with open(legal_file, "r", encoding="utf-8") as lf:
            legal_html = lf.read().strip()
        doc = doc[:placeholder.start()] + legal_html + doc[placeholder.end():]

    esc_title = html_lib.escape(page["title"])
    esc_desc = html_lib.escape(page["meta_desc"], quote=True)

    # Meta tags (including og:description & twitter:description!)
    doc = re.sub(r'<title>.*?</title>', f'<title>{esc_title}</title>', doc, count=1)
    doc = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{esc_desc}">', doc, count=1)
    doc = re.sub(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{canonical_url}">', doc, count=1)
    doc = re.sub(r'<meta property="og:url" content=".*?">', f'<meta property="og:url" content="{canonical_url}">', doc, count=1)
    doc = re.sub(r'<meta property="og:title" content=".*?">', f'<meta property="og:title" content="{esc_title}">', doc, count=1)
    doc = re.sub(r'<meta property="og:description" content=".*?">', f'<meta property="og:description" content="{esc_desc}">', doc, count=1)
    doc = re.sub(r'<meta name="twitter:title" content=".*?">', f'<meta name="twitter:title" content="{esc_title}">', doc, count=1)
    doc = re.sub(r'<meta name="twitter:description" content=".*?">', f'<meta name="twitter:description" content="{esc_desc}">', doc, count=1)

    # Sidebar active state
    doc = doc.replace('class="nav-item active" data-tool="hub"', 'class="nav-item" data-tool="hub"')
    doc = doc.replace(f'class="nav-item" data-tool="{tool_id}"', f'class="nav-item active" data-tool="{tool_id}"')

    # Heading: use real H1 on tool pages for stronger on-page SEO
    # h1_overrides.json keeps the keyword-tuned H1s that were hand-edited on the live site.
    visible_h1 = H1_OVERRIDES.get(slug, page["h1"])
    doc = re.sub(
        r'<h[12] class="current-tool-title" id="activeToolHeading">.*?</h[12]>',
        f'<h1 class="current-tool-title" id="activeToolHeading">{html_lib.escape(visible_h1)}</h1>',
        doc,
        count=1,
    )

    # Inject preset script if present
    if page.get("preset"):
        preset_js = f'  <script>window.__DA_PRESET__ = {json.dumps(page["preset"], ensure_ascii=False)};</script>\n</head>'
        doc = doc.replace('</head>', preset_js, 1)

    # Article + related links + FAQ extraction
    article_body = page.get("article_body", "")
    faqs = extract_faqs(article_body)
    related_html = render_related_links(page.get("related_title", "Related Developer Tools & Guides"), page.get("related_links", []))

    schema_block = build_json_ld(page, canonical_url, faqs)
    doc = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', lambda _m: "\n" + schema_block, doc, count=1, flags=re.DOTALL)

    if page.get("article_title") or related_html:
        breadcrumb_ui = ""
        if page.get("parent_name") and page.get("parent_url"):
            p_href = page["parent_url"].replace("https://devarmory.org", "")
            breadcrumb_ui = (
                f'<nav aria-label="Breadcrumb" style="font-size:0.8rem;color:var(--text-dim);margin-bottom:10px;">'
                f'<a href="/" style="color:var(--accent-cyan);text-decoration:none;">DevArmory</a> &rsaquo; '
                f'<a href="{p_href}" style="color:var(--accent-cyan);text-decoration:none;">{html_lib.escape(page["parent_name"])}</a> &rsaquo; '
                f'<span>{html_lib.escape(page["h1"])}</span></nav>'
            )
        article_html = f'''
          <div class="seo-article-card">
            {breadcrumb_ui}
            <h2>{html_lib.escape(page.get("article_title") or page["h1"])}</h2>
            {article_body}
            {related_html}
          </div>
'''
        bounds = find_panel_bounds(doc)
        for start, end, pid in bounds:
            if pid == tool_id:
                close_div = doc.rfind('</div>', start, end)
                if close_div != -1:
                    doc = doc[:close_div] + article_html + doc[close_div:]
                break

    out_dir = os.path.join(PUBLIC_DIR, slug)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as out_f:
        out_f.write(doc)


# ==============================================================================
# 1. NEW HIGH-VOLUME CONVERTER PAGES (9 PAGES)
# ==============================================================================
CONVERTER_PAGES = [
    {
        "id": "ts",
        "slug": "json-to-zod",
        "priority": "0.9",
        "title": "JSON to Zod Schema Generator Online — 100% Client-Side | DevArmory",
        "meta_desc": "Convert JSON objects and API responses into strict Zod (z.object) runtime validation schemas and inferred TypeScript types locally in your browser. Zero server uploads.",
        "h1": "JSON to Zod Schema Generator",
        "parent_name": "JSON to TypeScript",
        "parent_url": "https://devarmory.org/json-to-typescript/",
        "preset": {"tool": "ts", "tsMode": "zod"},
        "article_title": "Generate Type-Safe Zod Schemas from JSON Without Uploading Data",
        "article_body": """
          <p>Manually writing <code>z.object()</code> validators for large REST or GraphQL JSON payloads is tedious. DevArmory's <strong>JSON to Zod Generator</strong> recursively inspects your JSON and emits a clean <code>zod</code> schema plus <code>z.infer&lt;typeof Schema&gt;</code> TypeScript type—100% locally in browser memory.</p>
          <h3>Smart Zod Refinements Built In</h3>
          <ul>
            <li><strong>Automatic String Refinements:</strong> Detects emails (<code>z.string().email()</code>), URLs (<code>z.string().url()</code>), and UUIDs (<code>z.string().uuid()</code>).</li>
            <li><strong>Integer vs Float Detection:</strong> Emits <code>z.number().int()</code> for integers and <code>z.number()</code> for decimals.</li>
            <li><strong>Zero Data Leakage:</strong> Safe for production customer payloads and proprietary API contracts.</li>
          </ul>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Does it generate z.infer TypeScript types too?</h4>
              <p>Yes! Every generated Zod schema automatically includes an exported <code>z.infer&lt;typeof ...Schema&gt;</code> TypeScript type alias.</p>
            </div>
            <div class="faq-item">
              <h4>Is my JSON sent to any backend server?</h4>
              <p>No. Parsing and Zod code generation run 100% in your browser with zero network calls.</p>
            </div>
          </div>
        """,
    },
    {
        "id": "csv",
        "slug": "yaml-to-json",
        "priority": "0.9",
        "title": "YAML to JSON Converter Online — Offline & Private | DevArmory",
        "meta_desc": "Convert YAML files (Kubernetes manifests, GitHub Actions, Docker Compose) into clean formatted JSON online. 100% client-side with zero server uploads.",
        "h1": "YAML to JSON Converter",
        "parent_name": "JSON ↔ CSV / YAML",
        "parent_url": "https://devarmory.org/json-csv-converter/",
        "preset": {
            "tool": "csv",
            "csvMode": "yaml2json",
            "csvInput": "service: devarmory-api\nversion: 2.0\nreplicas: 3\npublic: true\nenv:\n  NODE_ENV: production\n  PORT: 8080\ntags:\n  - offline\n  - privacy-first",
        },
        "article_title": "Convert YAML Configs to JSON Privately in Browser Memory",
        "article_body": """
          <p>Paste Kubernetes manifests, Docker Compose configs, or GitHub Actions workflows to convert <strong>YAML to JSON</strong> instantly. Unlike server-backed converters that risk exposing secrets, DevArmory parses everything locally in JavaScript.</p>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Can I swap back from JSON to YAML?</h4>
              <p>Yes! Click the Swap button at any time to convert JSON back into clean 2-space indented YAML.</p>
            </div>
            <div class="faq-item">
              <h4>Is it safe for Kubernetes secrets or CI configs?</h4>
              <p>Yes. Zero data leaves your browser—all parsing happens client-side even when offline.</p>
            </div>
          </div>
        """,
    },
    {
        "id": "csv",
        "slug": "json-to-yaml",
        "priority": "0.9",
        "title": "JSON to YAML Converter Online — Free & Offline | DevArmory",
        "meta_desc": "Convert JSON objects and arrays into clean, properly indented YAML configs online. 100% client-side, instant copy & download.",
        "h1": "JSON to YAML Converter",
        "parent_name": "JSON ↔ CSV / YAML",
        "parent_url": "https://devarmory.org/json-csv-converter/",
        "preset": {"tool": "csv", "csvMode": "json2yaml"},
        "article_title": "Convert JSON Payloads to Clean YAML Instantly",
        "article_body": """
          <p>Transform API responses, Swagger specs, or package configuration files from <strong>JSON to YAML</strong> with clean indentation and automatic quoting for special characters.</p>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Does JSON to YAML preserve nested objects and arrays?</h4>
              <p>Yes. Nested maps, lists of objects, booleans, numbers, and null values are cleanly serialized to valid YAML.</p>
            </div>
          </div>
        """,
    },
]

CURL_LANGS = [
    ("curl-to-python", "python", "Python (requests)", "Convert cURL to Python Requests Online", "Turn Chrome DevTools cURL commands into clean Python requests code with headers, auth tokens, and JSON bodies—100% locally in your browser."),
    ("curl-to-fetch", "fetch", "JavaScript (fetch)", "Convert cURL to JavaScript Fetch Online", "Convert cURL commands into modern async/await JavaScript Fetch API code for browsers and Node 18+ with zero server uploads."),
    ("curl-to-axios", "node", "Node.js (Axios)", "Convert cURL to Node.js Axios Online", "Translate raw cURL requests into clean Node.js Axios config objects with headers and request payloads offline."),
    ("curl-to-go", "go", "Go (net/http)", "Convert cURL to Go net/http Online", "Convert cURL commands into idiomatic Go net/http client code with proper headers and io.ReadAll handling."),
    ("curl-to-rust", "rust", "Rust (reqwest)", "Convert cURL to Rust reqwest Online", "Transform cURL commands into async Rust reqwest client code with #[tokio::main], headers, and bodies locally."),
    ("curl-to-php", "php", "PHP (cURL)", "Convert cURL to PHP curl_init Online", "Convert terminal cURL commands into ready-to-run PHP curl_init / curl_setopt code with zero server tracking."),
]

for slug, lang_key, lang_label, headline, desc in CURL_LANGS:
    CONVERTER_PAGES.append({
        "id": "curl",
        "slug": slug,
        "priority": "0.85",
        "title": f"{headline} — Free & Private | DevArmory",
        "meta_desc": desc,
        "h1": f"cURL to {lang_label} Converter",
        "parent_name": "cURL to Code",
        "parent_url": "https://devarmory.org/curl-to-code/",
        "preset": {"tool": "curl", "curlLang": lang_key},
        "article_title": f"Translate cURL Commands to {lang_label} Locally",
        "article_body": f"""
          <p>{desc}</p>
          <h3>Why Convert cURL to {lang_label} in DevArmory?</h3>
          <ul>
            <li><strong>Safe for Bearer Tokens &amp; API Keys:</strong> Your <code>Authorization</code> headers never leave browser memory.</li>
            <li><strong>Instant Share Links:</strong> Copy a compressed client-side link to share a working request snippet with teammates.</li>
            <li><strong>One-Click Language Switching:</strong> Switch between Fetch, Python, Axios, Go, Rust, and PHP anytime.</li>
          </ul>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Does DevArmory log my Authorization headers or cookies?</h4>
              <p>Never. All cURL parsing and {lang_label} code generation happen locally inside your browser tab.</p>
            </div>
            <div class="faq-item">
              <h4>Can I paste multi-line cURL commands from Chrome DevTools?</h4>
              <p>Yes! Right-click any request in Chrome DevTools, choose Copy as cURL (bash), and paste it directly above.</p>
            </div>
          </div>
        """,
        "related_title": "Other cURL Converters",
        "related_links": [(lbl, f"/{s}/") for s, _, lbl, _, _ in CURL_LANGS if s != slug],
    })


# ==============================================================================
# 2. CRON EXPRESSION DIRECTORY (40 PAGES)
# ==============================================================================
CRON_SPECS = [
    ("every-minute", "* * * * *", "Every Minute", "Runs once every 60 seconds, 1,440 times per day."),
    ("every-2-minutes", "*/2 * * * *", "Every 2 Minutes", "Runs at minutes 0, 2, 4, ..., 58 of every hour."),
    ("every-5-minutes", "*/5 * * * *", "Every 5 Minutes", "Ideal for lightweight health checks, queue workers, and metric polling."),
    ("every-10-minutes", "*/10 * * * *", "Every 10 Minutes", "Runs 6 times per hour at :00, :10, :20, :30, :40, and :50."),
    ("every-15-minutes", "*/15 * * * *", "Every 15 Minutes", "Runs 4 times per hour on the quarter-hour (:00, :15, :30, :45)."),
    ("every-20-minutes", "*/20 * * * *", "Every 20 Minutes", "Runs 3 times per hour at :00, :20, and :40."),
    ("every-30-minutes", "*/30 * * * *", "Every 30 Minutes", "Runs twice an hour at :00 and :30."),
    ("every-hour", "0 * * * *", "Every Hour (On the Hour)", "Runs at minute 0 of every hour (00:00, 01:00, 02:00, ...)."),
    ("every-2-hours", "0 */2 * * *", "Every 2 Hours", "Runs at 00:00, 02:00, 04:00, ..., 22:00 every day."),
    ("every-3-hours", "0 */3 * * *", "Every 3 Hours", "Runs 8 times per day starting at midnight."),
    ("every-4-hours", "0 */4 * * *", "Every 4 Hours", "Runs 6 times per day at 00:00, 04:00, 08:00, 12:00, 16:00, and 20:00."),
    ("every-6-hours", "0 */6 * * *", "Every 6 Hours", "Common for database snapshots, SSL renewal checks, and feed syncs."),
    ("every-12-hours", "0 */12 * * *", "Every 12 Hours", "Runs twice daily at 00:00 (midnight) and 12:00 (noon)."),
    ("every-day-at-midnight", "0 0 * * *", "Every Day at Midnight (00:00)", "Classic nightly batch job schedule for backups, rollups, and log rotation."),
    ("every-day-at-1am", "0 1 * * *", "Every Day at 1:00 AM", "Off-peak nightly schedule after midnight UTC rollovers."),
    ("every-day-at-2am", "0 2 * * *", "Every Day at 2:00 AM", "Popular low-traffic window for database backups and vacuuming."),
    ("every-day-at-3am", "0 3 * * *", "Every Day at 3:00 AM", "Safe nightly maintenance window avoiding most daylight-saving transitions."),
    ("every-day-at-6am", "0 6 * * *", "Every Day at 6:00 AM", "Early morning schedule for daily digests and cache warmers."),
    ("every-day-at-8am", "0 8 * * *", "Every Day at 8:00 AM", "Start-of-business daily reporting and alert summaries."),
    ("every-day-at-9am", "0 9 * * *", "Every Day at 9:00 AM", "Standard morning business-hours trigger every day of the week."),
    ("every-day-at-noon", "0 12 * * *", "Every Day at Noon (12:00)", "Runs once daily at midday."),
    ("every-day-at-5pm", "0 17 * * *", "Every Day at 5:00 PM", "End-of-workday daily summary and export trigger."),
    ("every-day-at-6pm", "0 18 * * *", "Every Day at 6:00 PM", "Early evening sync or report schedule."),
    ("every-day-at-11pm", "0 23 * * *", "Every Day at 11:00 PM", "Late-evening pre-midnight reconciliation job."),
    ("twice-a-day", "0 9,17 * * *", "Twice a Day (9:00 AM & 5:00 PM)", "Runs at 09:00 and 17:00 every day."),
    ("weekdays-at-8am", "0 8 * * 1-5", "Every Weekday at 8:00 AM", "Monday through Friday at 08:00, skipping Saturday and Sunday."),
    ("weekdays-at-9am", "0 9 * * 1-5", "Every Weekday at 9:00 AM", "Monday through Friday at 09:00 for standup bots and business reports."),
    ("weekdays-at-5pm", "0 17 * * 1-5", "Every Weekday at 5:00 PM", "Monday through Friday at 17:00 for end-of-day summaries."),
    ("weekdays-every-hour", "0 * * * 1-5", "Every Hour on Weekdays", "Runs at the top of every hour Monday through Friday."),
    ("every-weekday-every-15-minutes", "*/15 * * * 1-5", "Every 15 Minutes on Weekdays", "High-frequency business-day polling Monday through Friday."),
    ("weekends-at-midnight", "0 0 * * 0,6", "Weekends at Midnight", "Runs at 00:00 on Saturday and Sunday only."),
    ("every-sunday-at-midnight", "0 0 * * 0", "Every Sunday at Midnight", "Weekly maintenance, full backups, and weekly analytics rollups."),
    ("every-monday-at-8am", "0 8 * * 1", "Every Monday at 8:00 AM", "Weekly kickoff digest and KPI email schedule."),
    ("every-monday-at-9am", "0 9 * * 1", "Every Monday at 9:00 AM", "Weekly Monday morning team reminder or billing run."),
    ("every-friday-at-5pm", "0 17 * * 5", "Every Friday at 5:00 PM", "Weekly wrap-up report and archive job."),
    ("first-day-of-month", "0 0 1 * *", "First Day of Every Month at Midnight", "Monthly billing, invoicing, and log archival schedule."),
    ("15th-of-every-month", "0 0 15 * *", "15th of Every Month at Midnight", "Mid-month payroll, billing, or compliance check."),
    ("every-quarter", "0 0 1 1,4,7,10 *", "Quarterly (1st of Jan, Apr, Jul, Oct)", "Runs at midnight on the first day of each calendar quarter."),
    ("every-6-months", "0 0 1 1,7 *", "Every 6 Months (Jan 1 & Jul 1)", "Semi-annual audit, certificate check, or archive schedule."),
    ("once-a-year", "0 0 1 1 *", "Once a Year (January 1st at Midnight)", "Annual rollover job executed on New Year's Day at 00:00."),
]

CRON_PAGES = []
for idx, (cslug, expr, label, summary) in enumerate(CRON_SPECS):
    neighbors = [
        (f"Cron: {lbl}", f"/cron-explainer/{s}/")
        for s, _, lbl, _ in (CRON_SPECS[max(0, idx - 3):idx] + CRON_SPECS[idx + 1:idx + 5])
    ]
    CRON_PAGES.append({
        "id": "cron",
        "slug": f"cron-explainer/{cslug}",
        "priority": "0.75",
        "title": f"Cron Expression for {label} ({expr}) — Live Explainer | DevArmory",
        "meta_desc": f"Use cron expression `{expr}` to run a job {label.lower()}. {summary} Verify upcoming run timestamps offline in DevArmory.",
        "h1": f"Cron Expression: {label} ({expr})",
        "parent_name": "Cron Explainer",
        "parent_url": "https://devarmory.org/cron-explainer/",
        "preset": {"tool": "cron", "cronExpr": expr},
        "article_title": f"How `{expr}` Works ({label})",
        "article_body": f"""
          <p>The 5-field cron expression <code>{expr}</code> schedules a recurring task <strong>{label.lower()}</strong>. {summary}</p>
          <h3>Crontab &amp; GitHub Actions Usage</h3>
          <pre style="background:rgba(15,23,42,0.85);padding:14px;border-radius:10px;overflow-x:auto;font-family:var(--font-mono);font-size:0.86rem;color:#38bdf8;"># Linux crontab (crontab -e)
{expr} /usr/local/bin/my-job.sh &gt;&gt; /var/log/my-job.log 2&gt;&amp;1

# GitHub Actions (.github/workflows/schedule.yml)
on:
  schedule:
    - cron: '{expr}'</pre>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>What timezone does `{expr}` run in?</h4>
              <p>Linux crontab uses the server's local system timezone (check with <code>timedatectl</code>), while GitHub Actions and Kubernetes CronJobs default to UTC unless configured otherwise.</p>
            </div>
            <div class="faq-item">
              <h4>Can I test variations of `{expr}` right here?</h4>
              <p>Yes! Edit the cron field above to see plain-English explanations and upcoming execution timestamps instantly, 100% offline.</p>
            </div>
          </div>
        """,
        "related_title": "Popular Cron Schedules",
        "related_links": neighbors,
    })


# ==============================================================================
# 3. CHMOD PERMISSION PAGES (24 PAGES)
# ==============================================================================
CHMOD_SPECS = [
    ("777", "rwxrwxrwx", "Full read, write, and execute for everyone", "Avoid in production! Any local user or compromised process can modify or execute the file."),
    ("775", "rwxrwxr-x", "Owner & group full access; others read & execute", "Common for shared team project directories where a deployment group needs write access."),
    ("755", "rwxr-xr-x", "Owner full access; group & others read & execute", "Standard safe default for web directories, executables, and shell scripts."),
    ("750", "rwxr-x---", "Owner full access; group read & execute; others none", "Great for private application folders shared only with the web server group (e.g. www-data)."),
    ("744", "rwxr--r--", "Owner full access; group & others read-only", "Allows owner execution while letting others inspect the script without executing it."),
    ("700", "rwx------", "Owner full access; no access for group or others", "Required for private directories such as ~/.ssh and personal script folders."),
    ("666", "rw-rw-rw-", "Read & write for everyone; no execute", "Insecure on multi-user servers; anyone can overwrite the file."),
    ("664", "rw-rw-r--", "Owner & group read/write; others read-only", "Useful for group-collaborative config or content files."),
    ("660", "rw-rw----", "Owner & group read/write; others none", "Good for shared log files or Unix sockets restricted to an app group."),
    ("644", "rw-r--r--", "Owner read/write; group & others read-only", "Standard safe default for HTML, CSS, JS, images, and public config files."),
    ("640", "rw-r-----", "Owner read/write; group read-only; others none", "Recommended for .env files and app configs readable by a service group."),
    ("600", "rw-------", "Owner read/write only; zero access for everyone else", "Mandatory for SSH private keys (~/.ssh/id_ed25519), TLS private keys, and .env secrets."),
    ("555", "r-xr-xr-x", "Read & execute for everyone; no write", "Protects shared scripts or directories from accidental modification."),
    ("550", "r-xr-x---", "Owner & group read/execute; others none", "Read-only executable directory restricted to owner and service group."),
    ("500", "r-x------", "Owner read & execute only", "Locks down personal scripts so even the owner cannot accidentally overwrite them."),
    ("444", "r--r--r--", "Read-only for everyone", "Prevents accidental edits to immutable templates or reference files."),
    ("440", "r--r-----", "Owner & group read-only; others none", "Standard permission for /etc/sudoers and sensitive read-only configs."),
    ("400", "r--------", "Owner read-only; no write or execute", "Strictest common mode for AWS .pem private keys (chmod 400 key.pem)."),
    ("711", "rwx--x--x", "Owner full access; group & others traverse-only", "Used on home directories so web servers can traverse into public_html without listing files."),
    ("751", "rwxr-x--x", "Owner full; group read/execute; others traverse-only", "Lets group list files while others can only traverse known paths."),
    ("655", "rw-r-xr-x", "Owner read/write; group & others read/execute", "Rarely needed; usually 755 or 644 is intended instead."),
    ("642", "rw-r---w-", "Owner read/write; group read; others write-only", "Unusual permission; avoid giving world-writable access."),
    ("622", "rw--w--w-", "Owner read/write; group & others write-only", "Historical terminal write permission; rarely used on regular files."),
    ("000", "---------", "No permissions for anyone (except root)", "Completely locks a file from non-root users."),
]

CHMOD_PAGES = []
for idx, (octal, sym, meaning, advice) in enumerate(CHMOD_SPECS):
    neighbors = [
        (f"chmod {o} ({s})", f"/chmod-calculator/{o}/")
        for o, s, _, _ in (CHMOD_SPECS[max(0, idx - 3):idx] + CHMOD_SPECS[idx + 1:idx + 5])
    ]
    CHMOD_PAGES.append({
        "id": "chmod",
        "slug": f"chmod-calculator/{octal}",
        "priority": "0.8",
        "title": f"chmod {octal} ({sym}) Permissions Explained & Calculator | DevArmory",
        "meta_desc": f"chmod {octal} sets {sym} ({meaning}). {advice} Toggle owner, group, and public permissions interactively in DevArmory.",
        "h1": f"chmod {octal} ({sym}) Permissions",
        "parent_name": "Linux chmod Calculator",
        "parent_url": "https://devarmory.org/chmod-calculator/",
        "preset": {"tool": "chmod", "chmodOctal": octal},
        "article_title": f"What Does `chmod {octal}` Mean?",
        "article_body": f"""
          <p><code>chmod {octal}</code> corresponds to symbolic mode <code>{sym}</code>: <strong>{meaning}</strong>. {advice}</p>
          <h3>Quick Terminal Commands</h3>
          <pre style="background:rgba(15,23,42,0.85);padding:14px;border-radius:10px;overflow-x:auto;font-family:var(--font-mono);font-size:0.86rem;color:#00e599;"># Apply to a single file
chmod {octal} filename

# Apply recursively to a directory
chmod -R {octal} /path/to/directory</pre>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>How is {octal} calculated in binary/octal?</h4>
              <p>Each digit sums Read (4) + Write (2) + Execute (1) for Owner ({octal[0]}), Group ({octal[1]}), and Public/Others ({octal[2]}), giving <code>{sym}</code>.</p>
            </div>
            <div class="faq-item">
              <h4>Is chmod {octal} safe for production servers?</h4>
              <p>{advice}</p>
            </div>
          </div>
        """,
        "related_title": "Common chmod Permissions",
        "related_links": neighbors,
    })


# ==============================================================================
# 4. REGEX PATTERN LIBRARY (30 PAGES)
# ==============================================================================
REGEX_SPECS = [
    ("email-validation", "Email Address Regex", r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", "gi", "Contact jane.doe@company.org or dev+alerts@sub.example.io (invalid: user@localhost).", "Matches standard RFC-friendly email addresses for forms and log extraction."),
    ("url-matching", "HTTP / HTTPS URL Regex", r"https?:\/\/[^\s/$.?#].[^\s]*", "gi", "Docs: https://devarmory.org/regex-tester/ and http://example.com:8080/api?v=2.", "Extracts HTTP and HTTPS URLs with ports, paths, and query strings."),
    ("ipv4-address", "IPv4 Address Regex", r"\b(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\b", "g", "Valid: 192.168.1.1, 10.0.0.255, 8.8.8.8. Invalid: 999.10.0.1.", "Strictly validates each IPv4 octet from 0 to 255."),
    ("ipv6-address", "IPv6 Address Regex", r"\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b", "g", "Host: 2001:0db8:85a3:0000:0000:8a2e:0370:7334", "Matches full 8-group hexadecimal IPv6 addresses."),
    ("uuid-v4", "UUID v4 Regex", r"\b[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}\b", "gi", "Order ID: 550e8400-e29b-41d4-a716-446655440000", "Validates RFC 4122 Version 4 UUIDs including version and variant nibbles."),
    ("phone-number-us", "US Phone Number Regex", r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b", "g", "Call (555) 234-5678, 555-876-5432, or +1 800.555.0199.", "Matches US/NANP phone numbers with optional +1 country code, parentheses, dots, or hyphens."),
    ("strong-password", "Strong Password Regex", r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&#]).{8,}$", "gm", "Passw0rd!2026\nweakpass\nDevArmory#99", "Requires 8+ chars with at least one lowercase, uppercase, digit, and special character."),
    ("iso-date-yyyy-mm-dd", "ISO-8601 Date (YYYY-MM-DD) Regex", r"\b\d{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b", "g", "Release: 2026-12-07, invalid: 2026-13-45.", "Matches valid calendar months (01-12) and days (01-31) in YYYY-MM-DD format."),
    ("us-date-mm-dd-yyyy", "US Date (MM/DD/YYYY) Regex", r"\b(?:0[1-9]|1[0-2])\/(?:0[1-9]|[12]\d|3[01])\/\d{4}\b", "g", "Invoice dates: 12/07/2026 and 01/15/2027.", "Matches MM/DD/YYYY formatted dates."),
    ("time-24-hour", "24-Hour Time (HH:MM) Regex", r"\b(?:[01]\d|2[0-3]):[0-5]\d(?::[0-5]\d)?\b", "g", "Logs at 08:30, 14:45:09, 23:59 (invalid 25:99).", "Matches 24-hour clock timestamps with optional seconds."),
    ("hex-color-code", "Hex Color Code Regex", r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b", "g", "Palette: #38BDF8, #00E599, #fff, #0f1b2ecc.", "Extracts 3-, 6-, and 8-digit CSS hexadecimal color codes."),
    ("credit-card-number", "Credit Card Format Regex", r"\b(?:\d{4}[-\s]?){3}\d{4}\b", "g", "Test card: 4111-1111-1111-1111 (always verify with Luhn check).", "Matches 16-digit card number formatting for masking or redaction."),
    ("us-zip-code", "US ZIP Code Regex", r"\b\d{5}(?:-\d{4})?\b", "g", "Shipping to 10001 or 94107-1234.", "Matches 5-digit US ZIP codes and ZIP+4 extensions."),
    ("slug-url-friendly", "URL Slug Regex", r"^[a-z0-9]+(?:-[a-z0-9]+)*$", "gm", "json-to-zod\nvalid-slug-2026\nInvalid_Slug!", "Validates lowercase hyphen-separated URL slugs."),
    ("username-alphanumeric", "Username Regex (3-20 chars)", r"^[a-zA-Z][a-zA-Z0-9_-]{2,19}$", "gm", "jarrod_dev\ndev-armory\n1invalid", "Matches usernames starting with a letter, 3-20 characters long."),
    ("html-tag", "HTML Tag Regex", r"<\/?[a-zA-Z][a-zA-Z0-9-]*(?:\s+[^>]*)?>", "g", "<div class=\"card\"><span>Hello</span></div>", "Finds opening and closing HTML tags in raw markup."),
    ("markdown-link", "Markdown Link Regex", r"\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)", "g", "Visit [DevArmory](https://devarmory.org) and [Supply4u](https://supply4uapps.com).", "Captures link text and URLs from Markdown documents."),
    ("jwt-token", "JWT Token Regex", r"\beyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b", "g", "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.abc123_XYZ", "Detects three-segment Base64URL JSON Web Tokens in logs for secret scanning."),
    ("semver-version", "Semantic Version (SemVer) Regex", r"\bv?(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?\b", "g", "Releases: v2.1.7, 1.0.0-beta.1, 3.4.2+build.42.", "Matches SemVer 2.0.0 version tags with prerelease and build metadata."),
    ("mac-address", "MAC Address Regex", r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b", "g", "NIC eth0: 00:1A:2B:3C:4D:5E or 00-1A-2B-3C-4D-5F.", "Matches colon- or hyphen-delimited 48-bit hardware MAC addresses."),
    ("file-extension", "File Extension Regex", r"\.[a-zA-Z0-9]{1,8}$", "gm", "archive.zip\nhero-banner.webp\nindex.html", "Extracts file extensions from filenames or paths."),
    ("whitespace-trim", "Leading & Trailing Whitespace Regex", r"^\s+|\s+$", "gm", "   padded line   \n\ttabbed\t", "Matches leading and trailing spaces/tabs per line for cleanup."),
    ("digits-only", "Digits Only (Integer) Regex", r"^\d+$", "gm", "4200\n007\n12.34\nabc", "Validates strings containing strictly unsigned decimal digits."),
    ("floating-point-number", "Floating-Point Number Regex", r"[-+]?\b\d+\.\d+\b", "g", "Temp: -4.25, latency: 12.8ms, whole: 42.", "Extracts signed or unsigned decimal numbers."),
    ("currency-usd", "USD Currency Amount Regex", r"\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?", "g", "Invoice subtotal: $1,250.00 + $49.99 tax.", "Matches US dollar amounts with optional thousands commas and cents."),
    ("social-security-number-format", "US SSN Format Regex (Redaction)", r"\b(?!000|666|9\d\d)\d{3}-(?!00)\d{2}-(?!0000)\d{4}\b", "g", "Log scrub test: 123-45-6789 (invalid: 000-12-3456).", "Useful for PII log redaction and DLP scanning locally."),
    ("hashtag-extractor", "Hashtag Extractor Regex", r"#[a-zA-Z0-9_]+", "g", "Launching #DevArmory #webdev #TypeScript #privacy!", "Extracts social media hashtags from text."),
    ("mention-handle", "@Mention Handle Regex", r"(?<![a-zA-Z0-9_])@[a-zA-Z0-9_]{1,30}", "g", "Shoutout to @devarmory and @supply4u (skip email@test.com).", "Extracts @mentions while ignoring email addresses."),
    ("base64-string", "Base64 String Regex", r"\b(?:[A-Za-z0-9+/]{4}){2,}(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?\b", "g", "Payload: SGVsbG8gRGV2QXJtb3J5IQ==", "Detects padded Base64 encoded blocks in text or logs."),
    ("youtube-video-id", "YouTube Video ID Regex", r"(?:youtube\.com\/(?:watch\?v=|embed\/|shorts\/)|youtu\.be\/)([A-Za-z0-9_-]{11})", "gi", "Watch https://youtu.be/dQw4w9WgXcQ or https://www.youtube.com/watch?v=dQw4w9WgXcQ", "Extracts 11-character YouTube video IDs from watch, embed, shorts, and youtu.be URLs."),
]

REGEX_PAGES = []
for idx, (rslug, rname, rpat, rflags, rsample, rdesc) in enumerate(REGEX_SPECS):
    neighbors = [
        (nm, f"/regex-tester/{s}/")
        for s, nm, _, _, _, _ in (REGEX_SPECS[max(0, idx - 3):idx] + REGEX_SPECS[idx + 1:idx + 5])
    ]
    REGEX_PAGES.append({
        "id": "regex",
        "slug": f"regex-tester/{rslug}",
        "priority": "0.75",
        "title": f"{rname} — Live Interactive Pattern & Tester | DevArmory",
        "meta_desc": f"Copy and test this {rname.lower()} live in your browser: {rdesc} 100% client-side with instant match highlighting.",
        "h1": rname,
        "parent_name": "RegEx Sandbox",
        "parent_url": "https://devarmory.org/regex-tester/",
        "preset": {"tool": "regex", "regexPattern": rpat, "regexFlags": rflags, "regexInput": rsample},
        "article_title": f"How This {rname} Works",
        "article_body": f"""
          <p>{rdesc}</p>
          <h3>Copy-Ready Pattern</h3>
          <pre style="background:rgba(15,23,42,0.85);padding:14px;border-radius:10px;overflow-x:auto;font-family:var(--font-mono);font-size:0.86rem;color:#38bdf8;">/{html_lib.escape(rpat)}/{html_lib.escape(rflags)}</pre>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Can I customize and share this {rname.lower()}?</h4>
              <p>Yes! Edit the pattern, flags, or test string above and click Share to copy a 100% client-side link for your team.</p>
            </div>
            <div class="faq-item">
              <h4>Does DevArmory send my test strings to a server?</h4>
              <p>No. Regular expression execution runs purely inside your browser's JavaScript engine with zero outbound requests.</p>
            </div>
          </div>
        """,
        "related_title": "More Copy-Ready RegEx Patterns",
        "related_links": neighbors,
    })


# ==============================================================================
# 5. HTTP STATUS CODE PAGES (45 PAGES)
# ==============================================================================
HTTP_SPECS = [
    (100, "continue", "Continue", "Server received request headers and the client should proceed to send the request body.", "Normal for large POST/PUT uploads using Expect: 100-continue."),
    (101, "switching-protocols", "Switching Protocols", "Server agreed to upgrade the connection protocol (for example HTTP/1.1 to WebSocket).", "Verify Upgrade and Connection headers on reverse proxies like Nginx."),
    (102, "processing", "Processing", "WebDAV server accepted the request and is still processing it.", "Prevents client timeouts during long WebDAV operations."),
    (103, "early-hints", "Early Hints", "Server sends preload Link headers before the final HTTP response is ready.", "Improves Largest Contentful Paint (LCP) by preloading CSS/fonts early."),
    (200, "ok", "OK", "Standard successful HTTP response.", "Expected status for successful GET, PUT, and RPC-style POST calls."),
    (201, "created", "Created", "Request succeeded and created a new resource on the server.", "Include a Location header pointing to the newly created resource URI."),
    (202, "accepted", "Accepted", "Request accepted for asynchronous background processing.", "Return a job ID or status polling URL in the JSON response."),
    (204, "no-content", "No Content", "Request succeeded with an intentionally empty response body.", "Standard for DELETE operations or PATCH updates returning no payload."),
    (206, "partial-content", "Partial Content", "Server returned a requested byte range of the resource.", "Used for HTML5 video seeking and resumable file downloads."),
    (301, "moved-permanently", "Moved Permanently", "Resource permanently moved to a new URL.", "Transfers SEO link equity; browsers cache 301s aggressively."),
    (302, "found", "Found", "Temporary redirect to another URL.", "Use for temporary promos or login redirects without changing canonical SEO URLs."),
    (303, "see-other", "See Other", "Directs client to retrieve the target resource using GET.", "Classic Post/Redirect/Get pattern to prevent duplicate form submissions."),
    (304, "not-modified", "Not Modified", "Cached response is still fresh based on ETag or If-Modified-Since.", "Saves server bandwidth by letting the browser reuse its local cache."),
    (307, "temporary-redirect", "Temporary Redirect", "Temporary redirect that strictly preserves HTTP method and request body.", "Unlike 302, a POST stays a POST when redirected with 307."),
    (308, "permanent-redirect", "Permanent Redirect", "Permanent redirect that strictly preserves HTTP method and request body.", "Use for API endpoint migrations where POST/PUT methods must not change to GET."),
    (400, "bad-request", "Bad Request", "Server rejected the request due to malformed syntax, invalid JSON, or missing required fields.", "Validate JSON payload formatting and query parameters before retrying."),
    (401, "unauthorized", "Unauthorized", "Authentication is missing, expired, or invalid (e.g. expired JWT or bad API key).", "Check the Authorization: Bearer header and inspect token expiration in DevArmory JWT Inspector."),
    (402, "payment-required", "Payment Required", "Reserved for payment/billing gates or exhausted API quota.", "Verify active subscription or billing balance with the API provider."),
    (403, "forbidden", "Forbidden", "Server understood your credentials, but you lack permission to access this resource.", "Unlike 401, re-authenticating with the same user will not help—check RBAC roles, CORS, or WAF rules."),
    (404, "not-found", "Not Found", "The requested endpoint or resource does not exist on the server.", "Check URL spelling, trailing slashes, API version prefix, and rewrite rules."),
    (405, "method-not-allowed", "Method Not Allowed", "The HTTP method (GET, POST, PUT, DELETE) is not permitted on this route.", "Inspect the Allow response header to see which verbs the endpoint accepts."),
    (406, "not-acceptable", "Not Acceptable", "Server cannot produce a response matching the client's Accept headers.", "Set Accept: application/json or */* and retry."),
    (408, "request-timeout", "Request Timeout", "Server closed an idle connection because the client took too long to finish sending the request.", "Check slow uploads, keep-alive settings, and reverse proxy client timeouts."),
    (409, "conflict", "Conflict", "Request conflicts with current resource state (e.g. duplicate email or version mismatch).", "Fetch the latest resource state or handle idempotency keys cleanly."),
    (410, "gone", "Gone", "Resource was permanently removed and will not come back.", "Signals search engines to de-index removed pages faster than 404."),
    (413, "payload-too-large", "Payload Too Large", "Request body exceeds the server's configured size limit.", "Increase Nginx client_max_body_size, Express body-parser limit, or compress uploads."),
    (414, "uri-too-long", "URI Too Long", "Request URL exceeds the server's maximum URI length.", "Move large filter lists or tokens from query parameters into a POST JSON body."),
    (415, "unsupported-media-type", "Unsupported Media Type", "Server rejected the Content-Type header of the request payload.", "Ensure you send Content-Type: application/json (or multipart/form-data for uploads)."),
    (418, "im-a-teapot", "I'm a teapot", "RFC 2324 Easter egg status code sometimes returned by WAFs to block scrapers.", "Check if an endpoint intentionally rejects automated user agents."),
    (422, "unprocessable-entity", "Unprocessable Entity", "JSON syntax is valid, but semantic field validation failed.", "Inspect the response errors array for field-level validation messages."),
    (425, "too-early", "Too Early", "Server refuses to process a request that might be replayed in TLS 1.3 early data.", "Retry the request once the full TLS handshake completes."),
    (426, "upgrade-required", "Upgrade Required", "Client must switch to a newer protocol listed in the Upgrade header.", "Upgrade from HTTP/1.0 or plain HTTP to TLS/HTTPS or WebSockets."),
    (428, "precondition-required", "Precondition Required", "Origin server requires conditional headers like If-Match to prevent lost updates.", "Fetch the current ETag and send it back in an If-Match header."),
    (429, "too-many-requests", "Too Many Requests", "Client exceeded the API rate limit.", "Read the Retry-After header and implement exponential backoff with jitter."),
    (431, "request-header-fields-too-large", "Request Header Fields Too Large", "HTTP headers or cookies exceeded the server's header buffer limit.", "Clear bloated cookies or increase Node --max-http-header-size / Nginx large_client_header_buffers."),
    (451, "unavailable-for-legal-reasons", "Unavailable For Legal Reasons", "Resource is blocked due to legal demand, DMCA, or regional regulation.", "Check response Link headers for details from the hosting provider."),
    (500, "internal-server-error", "Internal Server Error", "Generic unhandled exception or crash inside the backend application.", "Inspect backend stack traces, environment variables, and database connectivity."),
    (501, "not-implemented", "Not Implemented", "Server does not recognize or support the requested HTTP method.", "Confirm the endpoint supports the HTTP verb and proxy configuration."),
    (502, "bad-gateway", "Bad Gateway", "Reverse proxy (Nginx/Cloudflare/ALB) received an invalid or closed response from the upstream server.", "Verify the upstream app process is running, listening on the right port, and not OOM-crashing."),
    (503, "service-unavailable", "Service Unavailable", "Server is temporarily overloaded, starting up, or in maintenance mode.", "Check Retry-After header, autoscaling capacity, and upstream health checks."),
    (504, "gateway-timeout", "Gateway Timeout", "Reverse proxy timed out waiting for the upstream backend to respond.", "Optimize slow database queries or raise proxy_read_timeout / ALB idle timeout."),
    (505, "http-version-not-supported", "HTTP Version Not Supported", "Server does not support the HTTP protocol major version used in the request.", "Ensure client uses standard HTTP/1.1 or HTTP/2."),
    (507, "insufficient-storage", "Insufficient Storage", "Server ran out of disk space needed to complete the request.", "Check disk usage with df -h and prune logs or old artifacts."),
    (508, "loop-detected", "Loop Detected", "Server detected an infinite redirect or WebDAV reference loop.", "Audit reverse proxy rewrite rules and circular symlinks."),
    (511, "network-authentication-required", "Network Authentication Required", "Client must authenticate with a captive portal before accessing the network.", "Open a non-HTTPS page in a browser to complete Wi-Fi portal sign-in."),
]

HTTP_PAGES = []
for idx, (code, cslug, cname, meaning, fix) in enumerate(HTTP_SPECS):
    neighbors = [
        (f"{c} {nm}", f"/http-status-codes/{c}-{s}/")
        for c, s, nm, _, _ in (HTTP_SPECS[max(0, idx - 3):idx] + HTTP_SPECS[idx + 1:idx + 5])
    ]
    HTTP_PAGES.append({
        "id": "httpstatus",
        "slug": f"http-status-codes/{code}-{cslug}",
        "priority": "0.75",
        "title": f"HTTP {code} {cname} — Meaning, Causes & How to Fix | DevArmory",
        "meta_desc": f"HTTP {code} {cname}: {meaning} {fix} Debug status codes and headers privately in DevArmory.",
        "h1": f"HTTP {code} {cname}",
        "parent_name": "HTTP Status Codes",
        "parent_url": "https://devarmory.org/http-status-codes/",
        "preset": {"tool": "httpstatus", "httpQuery": str(code)},
        "article_title": f"HTTP {code} {cname}: What It Means & How to Fix It",
        "article_body": f"""
          <p><strong>HTTP {code} {cname}</strong> means: {meaning}</p>
          <h3>How to Debug &amp; Fix HTTP {code}</h3>
          <p>{fix}</p>
          <pre style="background:rgba(15,23,42,0.85);padding:14px;border-radius:10px;overflow-x:auto;font-family:var(--font-mono);font-size:0.86rem;color:#38bdf8;"># Inspect response headers &amp; status code with cURL
curl -i -sS https://api.example.com/endpoint | head -n 20</pre>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Is HTTP {code} a client error or server error?</h4>
              <p>HTTP {code} belongs to the {code // 100}xx class ({'Informational' if code < 200 else 'Success' if code < 300 else 'Redirection' if code < 400 else 'Client Error' if code < 500 else 'Server Error'}).</p>
            </div>
            <div class="faq-item">
              <h4>How do I inspect the exact headers causing {code}?</h4>
              <p>Run <code>curl -i</code> against the endpoint, then paste the request into DevArmory's cURL to Code or JWT Inspector to debug locally.</p>
            </div>
          </div>
        """,
        "related_title": "Nearby HTTP Status Codes",
        "related_links": neighbors,
    })
    if code == 404:
        # Google flagged this page as a soft 404 because its title read like an error page.
        HTTP_PAGES[-1].update({
            "title": "What Does HTTP Status Code 404 Mean? Causes & Fixes Explained | DevArmory",
            "meta_desc": "A developer guide to the HTTP 404 status code: what it means, why servers and APIs return it (URL typos, trailing slashes, missing routes, rewrite rules) and how to fix it.",
            "h1": "HTTP Status Code 404 Explained",
            "article_title": "Understanding the HTTP 404 Status Code: Causes & Fixes",
            "article_body": "\n          <p>This reference guide explains the 404 status code for developers who build or debug websites and APIs. Below you will find what the code means, the most common reasons a server sends it, and step-by-step ways to fix it.</p>" + HTTP_PAGES[-1]["article_body"],
        })


# Add hub cross-links on the parent core pages so Google crawls every programmatic page effortlessly!
HUB_LINKS = {
    "json-to-typescript": ("Schema Generators", [("JSON to Zod Schema", "/json-to-zod/"), ("JSON to Go Struct", "/json-to-go/"), ("JSON to Python Pydantic", "/json-to-pydantic/"), ("JSON to SQL Table", "/json-to-sql/")]),
    "json-csv-converter": ("Dedicated YAML & JSON Converters", [("YAML to JSON Converter", "/yaml-to-json/"), ("JSON to YAML Converter", "/json-to-yaml/")]),
    "curl-to-code": ("Language-Specific cURL Converters", [(lbl, f"/{s}/") for s, _, lbl, _, _ in CURL_LANGS]),
    "cron-explainer": ("Popular Cron Schedules", [(f"{lbl} ({ex})", f"/cron-explainer/{s}/") for s, ex, lbl, _ in CRON_SPECS[:16]]),
    "chmod-calculator": ("Common Linux chmod Modes", [(f"chmod {o} ({sym})", f"/chmod-calculator/{o}/") for o, sym, _, _ in CHMOD_SPECS[:16]]),
    "regex-tester": ("Copy-Ready RegEx Pattern Library", [(nm, f"/regex-tester/{s}/") for s, nm, _, _, _, _ in REGEX_SPECS[:16]]),
    "http-status-codes": ("Most Searched HTTP Status Codes", [(f"{c} {nm}", f"/http-status-codes/{c}-{s}/") for c, s, nm, _, _ in HTTP_SPECS if c in (200, 201, 204, 301, 302, 304, 400, 401, 403, 404, 405, 409, 413, 422, 429, 500, 502, 503, 504)]),
    "cidr-calculator": ("Popular IPv4 CIDR Subnets", [(f"/{p} Subnet Mask", f"/cidr-calculator/slash-{p}/") for p in (32, 30, 29, 28, 27, 26, 25, 24, 23, 22, 20, 16, 8)]),
    "cheatsheets": ("Developer Comparison Guides", [("401 vs 403", "/guides/http-401-vs-403/"), ("301 vs 302", "/guides/http-301-vs-302/"), ("chmod 644 vs 755", "/guides/chmod-644-vs-755/"), ("JSON vs YAML", "/guides/json-vs-yaml/"), ("TypeScript vs Zod", "/guides/typescript-vs-zod/"), ("JWT HS256 vs RS256", "/guides/jwt-hs256-vs-rs256/"), ("UUID v4 vs v7", "/guides/uuid-v4-vs-uuid-v7/"), ("Git Merge vs Rebase", "/guides/git-merge-vs-rebase/"), ("Git Fetch vs Pull", "/guides/git-fetch-vs-pull/"), ("Git Revert vs Reset", "/guides/git-revert-vs-reset/"), ("PUT vs POST", "/guides/http-put-vs-post/"), ("UNION vs UNION ALL", "/guides/sql-union-vs-union-all/"), ("Access vs Refresh Token", "/guides/access-token-vs-refresh-token/"), ("Developer Error Fixes", "/errors/")]),
}

from wave2_pages import get_wave2_pages
import seo_enrich

# ------------------------------------------------------------------------------
# Page-specific reference content (Dec 2026): Google left ~150 of these pages
# "Crawled - currently not indexed" because they were near-identical templates.
# Each enrich call adds tables/snippets computed from that page's own data.
# ------------------------------------------------------------------------------
for page, (cslug, expr, label, _) in zip(CRON_PAGES, CRON_SPECS):
    page["article_body"] += seo_enrich.cron_extra(expr, label, cslug)
for page, (octal, _, _, _) in zip(CHMOD_PAGES, CHMOD_SPECS):
    page["article_body"] += seo_enrich.chmod_extra(octal)
for page, (_, _, rpat, rflags, rsample, _) in zip(REGEX_PAGES, REGEX_SPECS):
    page["article_body"] += seo_enrich.regex_extra(rpat, rflags, rsample)
for page, (code_num, _, cname, _, _) in zip(HTTP_PAGES, HTTP_SPECS):
    page["article_body"] += seo_enrich.http_extra(code_num, cname)

CORE_SLUG_BY_ID = {t["id"]: t["slug"] for t in CORE_TOOLS}
WAVE2_PAGES = get_wave2_pages()
for page in WAVE2_PAGES:
    slug = page["slug"]
    if slug.startswith("cidr-calculator/slash-"):
        prefix = int(slug.rsplit("-", 1)[1])
        if 1 <= prefix <= 7:
            # Nobody subnets at /1–/7; point these at the main calculator instead of competing with it.
            page["canonical_override"] = "https://devarmory.org/cidr-calculator/"
        else:
            page["article_body"] += seo_enrich.cidr_extra(prefix)
    elif slug.startswith("guides/"):
        page["article_body"] = page["article_body"].replace(
            "<h3>When to Use Which</h3>",
            seo_enrich.guide_extra(slug.split("/", 1)[1]) + "\n              <h3>When to Use Which</h3>",
            1,
        )
    elif "/" not in slug and page.get("parent_name") is None and page["id"] in CORE_SLUG_BY_ID:
        # One-sentence synonym pages (e.g. /hex-to-decimal/) duplicate a core tool page.
        # Canonicalize them to that tool so Google consolidates signals on one URL.
        page["canonical_override"] = f"https://devarmory.org/{CORE_SLUG_BY_ID[page['id']]}/"

import seo_converters
for page in CONVERTER_PAGES + WAVE2_PAGES:
    if page["id"] == "curl" and page.get("preset", {}).get("curlLang") in seo_converters.CURL_LANG_DATA:
        page["article_body"] += seo_converters.curl_extra(page["preset"]["curlLang"])
    elif page["slug"] in seo_converters.JSON_TARGETS or page["slug"] in seo_converters.YAML_PAGES:
        page["article_body"] += seo_converters.json_extra(page["slug"])

ALL_PAGES = []
for t in CORE_TOOLS:
    copy_t = dict(t)
    if copy_t["slug"] in HUB_LINKS:
        copy_t["related_title"], copy_t["related_links"] = HUB_LINKS[copy_t["slug"]]
    ALL_PAGES.append(copy_t)

ALL_PAGES.extend(CONVERTER_PAGES)
ALL_PAGES.extend(CRON_PAGES)
ALL_PAGES.extend(CHMOD_PAGES)
ALL_PAGES.extend(REGEX_PAGES)
ALL_PAGES.extend(HTTP_PAGES)
ALL_PAGES.extend(WAVE2_PAGES)

from error_pages import get_error_pages
ALL_PAGES.extend(get_error_pages())

import boost_pages
_boosted = boost_pages.apply(ALL_PAGES)
assert len(_boosted) == len(boost_pages.BOOST), set(boost_pages.BOOST) - set(_boosted)

for p in ALL_PAGES:
    build_page(p)

# Write sitemap.xml with lastmod
def lastmod_for(loc, slug):
    path = os.path.join(PUBLIC_DIR, slug, "index.html") if slug else os.path.join(PUBLIC_DIR, "index.html")
    if loc in _OLD_LASTMOD and _OLD_HASH.get(path) is not None and _OLD_HASH.get(path) == _page_hash(path):
        return _OLD_LASTMOD[loc]
    return TODAY

sitemap_lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    f'  <url><loc>https://devarmory.org/</loc><lastmod>{lastmod_for("https://devarmory.org/", "")}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>',
]
seen = {"https://devarmory.org/"}
for p in ALL_PAGES:
    if p.get("canonical_override"):
        continue
    loc = f'https://devarmory.org/{p["slug"]}/'
    if loc in seen:
        continue
    seen.add(loc)
    freq = "monthly" if p.get("is_info") else "weekly"
    sitemap_lines.append(
        f'  <url><loc>{loc}</loc><lastmod>{lastmod_for(loc, p["slug"])}</lastmod><changefreq>{freq}</changefreq><priority>{p.get("priority", "0.8")}</priority></url>'
    )
sitemap_lines.append('</urlset>\n')

with open(os.path.join(PUBLIC_DIR, "sitemap.xml"), "w", encoding="utf-8") as sf:
    sf.write("\n".join(sitemap_lines))

# Update llms.txt
llms_txt = f"""# DevArmory
> 100% client-side, offline-ready developer utility suite built by Jarrod Avery (Supply4u Studio). Zero server uploads, zero clipboard tracking, instant Cmd+K palette.

## Core Tools & Converters
- [All Tools Hub](https://devarmory.org/)
- [JSON Formatter & Validator](https://devarmory.org/json-formatter/)
- [JSON to TypeScript](https://devarmory.org/json-to-typescript/) & [JSON to Zod Schema](https://devarmory.org/json-to-zod/)
- [YAML to JSON](https://devarmory.org/yaml-to-json/), [JSON to YAML](https://devarmory.org/json-to-yaml/) & [JSON ↔ CSV Converter](https://devarmory.org/json-csv-converter/)
- [Code & Text Diff Checker](https://devarmory.org/diff-checker/)
- [cURL to Code](https://devarmory.org/curl-to-code/) ([Python](https://devarmory.org/curl-to-python/), [Fetch](https://devarmory.org/curl-to-fetch/), [Axios](https://devarmory.org/curl-to-axios/), [Go](https://devarmory.org/curl-to-go/), [Rust](https://devarmory.org/curl-to-rust/), [PHP](https://devarmory.org/curl-to-php/))
- [SQL Formatter](https://devarmory.org/sql-formatter/)
- [JWT Token Inspector](https://devarmory.org/jwt-inspector/)
- [Cron Expression Explainer](https://devarmory.org/cron-explainer/) (40+ pre-loaded schedule guides)
- [Linux chmod Calculator](https://devarmory.org/chmod-calculator/) (24+ octal mode guides)
- [RegEx Sandbox & Pattern Library](https://devarmory.org/regex-tester/) (30+ copy-ready patterns)
- [HTTP Status Code Explorer](https://devarmory.org/http-status-codes/) (45+ status code debugging guides)
- [CIDR / Subnet Calculator](https://devarmory.org/cidr-calculator/), [Base64 & URL Encoder](https://devarmory.org/base64-encoder/), [Epoch Converter](https://devarmory.org/epoch-converter/), [UUID & Hash Generator](https://devarmory.org/uuid-hash-generator/), [Password & API Key Generator](https://devarmory.org/password-generator/), [Image Compressor](https://devarmory.org/image-compressor/), [Color & WCAG Contrast Studio](https://devarmory.org/color-contrast-checker/), [Developer Cheatsheets](https://devarmory.org/cheatsheets/).

## Sitemap
- https://devarmory.org/sitemap.xml ({len(seen)} indexed URLs, updated {max(re.findall(r'<lastmod>([^<]+)</lastmod>', chr(10).join(sitemap_lines)))})
"""
with open(os.path.join(PUBLIC_DIR, "llms.txt"), "w", encoding="utf-8") as lf:
    lf.write(llms_txt)

print(f"SUCCESS: Generated {len(ALL_PAGES)} pages ({len(seen)} unique URLs in sitemap.xml)")
for sample in ("json-formatter/index.html", "json-to-zod/index.html", "cron-explainer/every-5-minutes/index.html", "chmod-calculator/600/index.html", "regex-tester/email-validation/index.html", "http-status-codes/429-too-many-requests/index.html"):
    sz = os.path.getsize(os.path.join(PUBLIC_DIR, sample))
    print(f"  {sample}: {sz:,} bytes ({sz/1024:.1f} KB)")
