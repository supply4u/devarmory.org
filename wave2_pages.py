"""Wave 2 Programmatic SEO Pages for DevArmory:
- 3 new schema converters (JSON -> Go Struct, JSON -> Python Pydantic, JSON -> SQL CREATE TABLE)
- 33 IPv4 CIDR Subnet Mask pages (/cidr-calculator/slash-0/ .. /slash-32/)
- 32 Developer "X vs Y" Comparison & Troubleshooting Guides (/guides/<slug>/)
- 20 High-Volume Tool Synonym Landing Pages
"""

import ipaddress


def get_wave2_pages():
    pages = []

    # 1. 3 New Schema Converter Pages
    schema_converters = [
        (
            "json-to-go",
            "go",
            "JSON to Go Struct Generator",
            "JSON to Go Struct Converter Online — 100% Client-Side | DevArmory",
            "Convert JSON payloads into idiomatic Go (Golang) structs with json tags locally in your browser. Zero server uploads, nested struct support.",
            "Generate Clean Go Structs with `json` Tags Offline",
            "Paste any REST API response or JSON config to instantly emit production-ready Golang <code>type ... struct</code> definitions with PascalCase exported fields and exact <code>`json:\"...\"`</code> tags.",
        ),
        (
            "json-to-pydantic",
            "pydantic",
            "JSON to Python Pydantic Generator",
            "JSON to Python Pydantic BaseModel Converter Online | DevArmory",
            "Convert JSON objects into Python Pydantic v2 BaseModel classes with automatic camelCase Field(alias=...) mapping and nested models locally.",
            "Generate Python Pydantic BaseModel Classes from JSON",
            "Build FastAPI request/response schemas in seconds. DevArmory infers Python types (<code>str</code>, <code>int</code>, <code>float</code>, <code>bool</code>, <code>list[...]</code>), emits nested <code>BaseModel</code> classes, and automatically adds <code>Field(alias=...)</code> for camelCase keys.",
        ),
        (
            "json-to-sql",
            "sql",
            "JSON to SQL CREATE TABLE Generator",
            "JSON to SQL CREATE TABLE Schema Generator Online | DevArmory",
            "Infer SQL CREATE TABLE DDL statements (PostgreSQL, MySQL, SQLite) from JSON objects or arrays 100% locally in your browser.",
            "Generate SQL `CREATE TABLE` DDL from JSON Privately",
            "Skip hand-writing table DDL when prototyping APIs or ingesting webhooks. Paste a JSON object or array and get a clean <code>CREATE TABLE</code> schema with inferred <code>VARCHAR</code>, <code>INTEGER</code>, <code>DOUBLE PRECISION</code>, <code>BOOLEAN</code>, and <code>JSONB</code> columns.",
        ),
    ]
    all_schema_links = [
        ("JSON to TypeScript", "/json-to-typescript/"),
        ("JSON to Zod Schema", "/json-to-zod/"),
        ("JSON to Go Struct", "/json-to-go/"),
        ("JSON to Python Pydantic", "/json-to-pydantic/"),
        ("JSON to SQL Table", "/json-to-sql/"),
    ]
    for slug, mode, h1, title, desc, art_title, art_intro in schema_converters:
        pages.append({
            "id": "ts",
            "slug": slug,
            "priority": "0.9",
            "title": title,
            "meta_desc": desc,
            "h1": h1,
            "parent_name": "JSON to TypeScript",
            "parent_url": "https://devarmory.org/json-to-typescript/",
            "preset": {"tool": "ts", "tsMode": mode},
            "article_title": art_title,
            "article_body": f"""
              <p>{art_intro}</p>
              <div class="faq-grid">
                <div class="faq-item">
                  <h4>Does it handle nested objects and arrays?</h4>
                  <p>Yes! Nested objects and typed arrays are recursively inspected and converted locally in your browser.</p>
                </div>
                <div class="faq-item">
                  <h4>Is my JSON uploaded to a remote server?</h4>
                  <p>Never. All parsing and schema generation happen 100% client-side with zero network calls.</p>
                </div>
              </div>
            """,
            "related_title": "Other JSON Schema Generators",
            "related_links": [(lbl, href) for lbl, href in all_schema_links if href != f"/{slug}/"],
        })

    # 2. 33 IPv4 CIDR Subnet Pages (/cidr-calculator/slash-0/ .. /slash-32/)
    cidr_use_cases = {
        32: "Single host route (/32) used in firewall allowlists, BGP loopback interfaces, and AWS Security Group rules.",
        31: "Point-to-point router interconnect (RFC 3021) using 2 addresses with no network/broadcast overhead.",
        30: "Classic 4-IP point-to-point WAN link subnet with 2 usable host addresses.",
        29: "Small office or DMZ block with 6 usable IPs (8 total addresses).",
        28: "Small subnet with 14 usable hosts—common for NAT gateways or small Kubernetes node pools.",
        27: "30 usable hosts—often used for isolated microservice tiers or small branch offices.",
        26: "62 usable hosts—ideal for medium office VLANs or AWS availability zone subnets.",
        25: "126 usable hosts—splits a standard /24 network cleanly in half.",
        24: "The most common LAN and cloud subnet size: 254 usable host IPs (255.255.255.0).",
        23: "510 usable hosts—great for growing office Wi-Fi networks or medium Kubernetes clusters.",
        22: "1,022 usable hosts—popular for corporate campus VLANs and regional VPC subnets.",
        20: "4,094 usable hosts—common AWS/GCP availability zone CIDR block.",
        16: "65,534 usable hosts (255.255.0.0)—standard private VPC allocation (e.g. 10.0.0.0/16).",
        8: "16,777,214 usable hosts (255.0.0.0)—entire RFC 1918 Class A 10.0.0.0/8 private space.",
        0: "Default route (0.0.0.0/0) matching the entire IPv4 internet.",
    }
    popular_prefixes = [32, 30, 29, 28, 27, 26, 25, 24, 23, 22, 20, 16, 8]
    for prefix in range(0, 33):
        net = ipaddress.IPv4Network(f"10.0.0.0/{prefix}", strict=False)
        mask = str(net.netmask)
        wildcard = str(net.hostmask)
        total = net.num_addresses
        usable = 1 if prefix == 32 else (2 if prefix == 31 else max(0, total - 2))
        sample_cidr = f"192.168.1.0/{prefix}" if prefix >= 24 else f"10.0.0.0/{prefix}"
        use_case = cidr_use_cases.get(prefix, f"IPv4 CIDR block providing {usable:,} usable host addresses ({total:,} total IPs) with subnet mask {mask}.")
        neighbors = [(f"/{p} Subnet", f"/cidr-calculator/slash-{p}/") for p in popular_prefixes if p != prefix][:8]
        pages.append({
            "id": "cidr",
            "slug": f"cidr-calculator/slash-{prefix}",
            "priority": "0.8" if prefix in (24, 16, 28, 27, 26, 25, 30, 32, 22, 23, 20, 8) else "0.7",
            "title": f"/{prefix} Subnet Mask ({mask}) — {usable:,} Usable IPs | DevArmory CIDR Calculator",
            "meta_desc": f"A /{prefix} IPv4 subnet has mask {mask}, wildcard {wildcard}, {total:,} total IPs, and {usable:,} usable host addresses. Calculate any /{prefix} range offline.",
            "h1": f"/{prefix} Subnet Mask ({mask})",
            "parent_name": "CIDR / Subnet Calculator",
            "parent_url": "https://devarmory.org/cidr-calculator/",
            "preset": {"tool": "cidr", "cidrPreset": sample_cidr},
            "article_title": f"IPv4 /{prefix} CIDR Block Reference ({mask})",
            "article_body": f"""
              <p>{use_case}</p>
              <ul>
                <li><strong>Subnet Mask:</strong> <code>{mask}</code></li>
                <li><strong>Wildcard Mask:</strong> <code>{wildcard}</code></li>
                <li><strong>Total IP Addresses:</strong> {total:,}</li>
                <li><strong>Usable Host IPs:</strong> {usable:,}</li>
              </ul>
              <div class="faq-grid">
                <div class="faq-item">
                  <h4>How many usable hosts are in a /{prefix} subnet?</h4>
                  <p>A <code>/{prefix}</code> IPv4 network contains {total:,} total addresses and <strong>{usable:,} usable host IPs</strong>.</p>
                </div>
                <div class="faq-item">
                  <h4>What is the dotted-decimal subnet mask for /{prefix}?</h4>
                  <p>The subnet mask for <code>/{prefix}</code> is <code>{mask}</code> (wildcard mask <code>{wildcard}</code>).</p>
                </div>
              </div>
            """,
            "related_title": "Popular IPv4 CIDR Subnets",
            "related_links": neighbors,
        })

    # 3. 32 Developer "X vs Y" Comparison & Troubleshooting Guides (/guides/<slug>/)
    guides = [
        ("http-401-vs-403", "httpstatus", {"tool": "httpstatus", "httpQuery": "40"}, "HTTP 401 Unauthorized vs 403 Forbidden", "401 means the client is not authenticated (missing/expired JWT or login). 403 means the server knows who you are, but your role lacks permission.", "Use 401 when prompting the user to sign in or refresh a token; use 403 when re-authenticating with the same account will still be denied."),
        ("http-301-vs-302", "httpstatus", {"tool": "httpstatus", "httpQuery": "30"}, "HTTP 301 Moved Permanently vs 302 Found", "301 tells search engines and browsers a URL moved forever and transfers SEO equity. 302 signals a temporary redirect and keeps the original URL indexed.", "Use 301 for domain migrations and canonical URL changes; use 302 for temporary promotions, geo-routing, or maintenance pages."),
        ("http-307-vs-308", "httpstatus", {"tool": "httpstatus", "httpQuery": "30"}, "HTTP 307 Temporary vs 308 Permanent Redirect", "Both 307 and 308 strictly forbid changing the HTTP method (POST stays POST) during a redirect—unlike legacy 302 and 301.", "Use 307 for temporary API endpoint rerouting and 308 for permanent REST/webhook endpoint migrations."),
        ("http-400-vs-422", "httpstatus", {"tool": "httpstatus", "httpQuery": "422"}, "HTTP 400 Bad Request vs 422 Unprocessable Entity", "400 indicates malformed syntax (broken JSON, missing Content-Type). 422 means the JSON parsed cleanly, but domain/validation rules failed.", "Return 400 for syntax/parsing errors and 422 with field-level error details for form or Zod validation failures."),
        ("http-502-vs-503-vs-504", "httpstatus", {"tool": "httpstatus", "httpQuery": "50"}, "HTTP 502 vs 503 vs 504 Server Errors", "502 Bad Gateway means an upstream proxy got an invalid response. 503 means the server is overloaded/in maintenance. 504 means the upstream timed out.", "Check upstream process crashes for 502, capacity/rate limits for 503, and slow DB queries or proxy_read_timeout for 504."),
        ("http-put-vs-patch", "curl", {"tool": "curl", "curlLang": "fetch"}, "HTTP PUT vs PATCH in REST APIs", "PUT replaces the entire resource representation (idempotent). PATCH applies a partial modification to only the supplied fields.", "Use PUT when clients send the full updated object; use PATCH for partial updates like toggling a single status field."),
        ("http-get-vs-post", "curl", {"tool": "curl", "curlLang": "fetch"}, "HTTP GET vs POST Requests", "GET retrieves data safely via URL query parameters and can be cached. POST sends a request body to create resources or trigger state changes.", "Never put passwords, API keys, or PII in GET query strings where they end up in server access logs."),
        ("chmod-644-vs-755", "chmod", {"tool": "chmod", "chmodOctal": "755"}, "Linux chmod 644 vs 755 Explained", "chmod 644 (rw-r--r--) is for regular files like HTML, CSS, and configs. chmod 755 (rwxr-xr-x) adds execute permission for directories and scripts.", "On web servers, use 755 on folders so the web server can traverse them and 644 on static files inside them."),
        ("chmod-600-vs-400", "chmod", {"tool": "chmod", "chmodOctal": "600"}, "Linux chmod 600 vs 400 for SSH Keys", "chmod 600 (rw-------) lets the owner read and write the key; chmod 400 (r--------) makes it read-only even for the owner.", "OpenSSH accepts both 600 and 400 for ~/.ssh/id_ed25519; use 400 for downloaded AWS .pem keys you never edit."),
        ("chmod-755-vs-775", "chmod", {"tool": "chmod", "chmodOctal": "775"}, "Linux chmod 755 vs 775 for Shared Servers", "chmod 755 allows only the owner to write. chmod 775 also grants write permission to members of the file's Linux group.", "Use 775 only on shared deployment directories where a dedicated deploy group collaborates."),
        ("chmod-777-security-risks", "chmod", {"tool": "chmod", "chmodOctal": "755"}, "Why You Should Avoid chmod 777 in Production", "chmod 777 (rwxrwxrwx) lets every user and compromised service account on the host modify or execute files.", "Fix permission errors by correcting file ownership with chown instead of loosening permissions to 777."),
        ("json-vs-yaml", "csv", {"tool": "csv", "csvMode": "yaml2json"}, "JSON vs YAML — When to Use Each", "JSON is strict, fast to parse, and universal for APIs. YAML is human-friendly with comments and minimal punctuation for DevOps configs.", "Use JSON for machine-to-machine API payloads and YAML for Kubernetes, Docker Compose, and CI pipelines."),
        ("json-vs-csv", "csv", {"tool": "csv", "csvMode": "json2csv"}, "JSON vs CSV for Data Exports", "JSON handles nested objects, arrays, and strict data types. CSV is flat, compact, and opens natively in Excel and Google Sheets.", "Use JSON for APIs and document storage; export flat reporting tables to CSV for spreadsheets and analysts."),
        ("yaml-vs-toml", "csv", {"tool": "csv", "csvMode": "yaml2json"}, "YAML vs TOML for Configuration Files", "YAML uses indentation for nesting and is standard in cloud infrastructure. TOML uses explicit [table] headers and avoids whitespace pitfalls (Rust Cargo, Python pyproject.toml).", "Prefer YAML for Kubernetes/GitHub Actions and TOML for application config files where explicit types matter."),
        ("typescript-interface-vs-type", "ts", {"tool": "ts", "tsMode": "interface"}, "TypeScript interface vs type Alias", "Interfaces support declaration merging and extends hierarchies. Type aliases support unions, intersections, mapped types, and primitives.", "Use interface for public object contracts and type for unions, tuples, and Zod inferred types."),
        ("typescript-vs-zod", "ts", {"tool": "ts", "tsMode": "zod"}, "TypeScript Types vs Zod Runtime Validation", "TypeScript types are erased at compile time and cannot validate external API or form input at runtime. Zod validates real data at runtime AND infers the TypeScript type.", "Define schemas once in Zod at API boundaries and derive your TypeScript types with z.infer."),
        ("jwt-hs256-vs-rs256", "jwt", {"tool": "jwt"}, "JWT HS256 vs RS256 Signing Algorithms", "HS256 uses one shared symmetric secret for both signing and verifying. RS256 uses an asymmetric private key to sign and a public key (JWKS) to verify.", "Use RS256 when multiple microservices or third-party clients need to verify JWTs without holding the signing secret."),
        ("jwt-vs-session-cookies", "jwt", {"tool": "jwt"}, "JWT Tokens vs Server Session Cookies", "JWTs are stateless and self-contained, making horizontal API scaling easy but immediate revocation harder. Session cookies are instantly revocable on the server.", "Store auth tokens in HttpOnly Secure cookies whenever possible to protect against XSS token theft."),
        ("base64-vs-base64url", "base64", {"tool": "base64"}, "Base64 vs Base64URL Encoding", "Standard Base64 uses + and / with = padding, which break URLs. Base64URL replaces + with -, / with _, and omits trailing = padding (used in JWTs).", "Always use Base64URL for query parameters, JWT segments, and shareable client-side URL hashes."),
        ("base64-vs-encryption", "base64", {"tool": "base64"}, "Base64 Encoding vs Encryption", "Base64 is reversible encoding for safe text transport—anyone can decode it in milliseconds. Encryption protects confidentiality with a secret key (AES-GCM).", "Never treat Base64 as security; use TLS and authenticated encryption for sensitive data."),
        ("sha256-vs-md5", "hash", {"tool": "hash"}, "SHA-256 vs MD5 Hashing", "MD5 is cryptographically broken with trivial collisions. SHA-256 is collision-resistant and standard for file integrity, HMAC, and digital signatures.", "Use SHA-256 for checksums and signatures, and Argon2/bcrypt (never raw SHA-256 or MD5) for password storage."),
        ("uuid-v4-vs-uuid-v7", "hash", {"tool": "hash"}, "UUID v4 vs UUID v7 Primary Keys", "UUID v4 is 122 bits of pure randomness. UUID v7 embeds a millisecond Unix timestamp prefix so IDs sort chronologically and keep database B-tree indexes fast.", "Use UUID v4 for unguessable tokens and UUID v7 when using UUIDs as clustered SQL primary keys."),
        ("utc-vs-unix-epoch", "epoch", {"tool": "epoch"}, "UTC ISO-8601 vs Unix Epoch Timestamps", "Unix epoch counts integer seconds (or ms) since 1970-01-01T00:00:00Z—compact for math. ISO-8601 UTC strings are human-readable and unambiguous in JSON logs.", "Store timestamps in UTC/epoch in databases and format to the user's local timezone only in the UI."),
        ("unix-timestamp-seconds-vs-milliseconds", "epoch", {"tool": "epoch"}, "Unix Timestamp: 10-Digit Seconds vs 13-Digit Milliseconds", "POSIX/Linux and JWT exp claims use 10-digit seconds. JavaScript Date.now() and Java use 13-digit milliseconds.", "Multiplying seconds by 1000 (or dividing ms by 1000) prevents accidental 1970 or year-56000 date bugs."),
        ("cidr-slash-24-vs-slash-16", "cidr", {"tool": "cidr", "cidrPreset": "10.0.0.0/24"}, "CIDR /24 vs /16 Subnet Sizing", "A /24 holds 254 usable hosts (great for single subnets/LANs). A /16 holds 65,534 hosts (ideal for an entire cloud VPC containing up to 256 /24 subnets).", "Allocate a /16 to your VPC and carve /24 public and private subnets per availability zone."),
        ("private-ipv4-ranges-rfc1918", "cidr", {"tool": "cidr", "cidrPreset": "10.0.0.0/8"}, "RFC 1918 Private IPv4 Ranges Explained", "Private networks use 10.0.0.0/8, 172.16.0.0/12, and 192.168.0.0/16—never routed on the public internet.", "Pick non-overlapping RFC 1918 blocks across dev, staging, and prod VPCs so VPC peering works cleanly later."),
        ("regex-greedy-vs-lazy", "regex", {"tool": "regex"}, "RegEx Greedy (.*) vs Lazy (.*?) Quantifiers", "Greedy quantifiers like .* match as many characters as possible up to the last delimiter. Lazy quantifiers like .*? stop at the first match.", "Use lazy quantifiers or negated character classes like [^\" ]+ when parsing quoted strings or HTML attributes."),
        ("sql-inner-join-vs-left-join", "sql", {"tool": "sql"}, "SQL INNER JOIN vs LEFT JOIN", "INNER JOIN returns only rows that match in both tables. LEFT JOIN keeps every row from the left table and fills unmatched right columns with NULL.", "Use LEFT JOIN when counting optional relations (e.g. users with zero orders)."),
        ("sql-where-vs-having", "sql", {"tool": "sql"}, "SQL WHERE vs HAVING Clause", "WHERE filters individual rows before GROUP BY aggregation. HAVING filters aggregated groups after COUNT/SUM/AVG runs.", "Filter as much as possible in WHERE first so the database aggregates fewer rows."),
        ("git-merge-vs-rebase", "git", {"tool": "git"}, "Git Merge vs Git Rebase", "Merge preserves exact branch history with a merge commit. Rebase replays your commits cleanly onto the tip of main for a linear history.", "Rebase your local feature branch onto main, but never rebase shared public branches others have pulled."),
        ("git-reset-soft-vs-hard", "git", {"tool": "git"}, "Git reset --soft vs --mixed vs --hard", "--soft moves HEAD while keeping changes staged. --mixed unstages them in your working tree. --hard discards uncommitted edits permanently.", "Use --soft HEAD~1 to squash or reword your last commit safely without losing code."),
        ("webp-vs-png-vs-jpeg", "img", {"tool": "img"}, "WebP vs PNG vs JPEG for Web Performance", "WebP delivers 25–35% smaller files than PNG and JPEG while supporting transparency and both lossy and lossless compression.", "Convert hero banners and UI screenshots to WebP in DevArmory Image Compressor to speed up Core Web Vitals (LCP)."),
    ]
    from guides_wave3 import GUIDES3
    guides = guides + GUIDES3
    for idx, (gslug, tool_id, preset, title, diff_summary, recommendation) in enumerate(guides):
        neighbors = [(t, f"/guides/{s}/") for s, _, _, t, _, _ in (guides[max(0, idx - 2):idx] + guides[idx + 1:idx + 4])]
        pages.append({
            "id": tool_id,
            "slug": f"guides/{gslug}",
            "priority": "0.8",
            "title": f"{title} — Quick Developer Guide | DevArmory",
            "meta_desc": f"{diff_summary} {recommendation} Test it interactively offline in DevArmory.",
            "h1": title,
            "parent_name": "Developer Guides",
            "parent_url": "https://devarmory.org/cheatsheets/",
            "preset": preset,
            "article_title": f"{title}: Key Differences & Best Practices",
            "article_body": f"""
              <p><strong>TL;DR:</strong> {diff_summary}</p>
              <h3>When to Use Which</h3>
              <p>{recommendation}</p>
              <div class="faq-grid">
                <div class="faq-item">
                  <h4>What is the main difference in {title}?</h4>
                  <p>{diff_summary}</p>
                </div>
                <div class="faq-item">
                  <h4>Can I test this interactively without sending data to a server?</h4>
                  <p>Yes! Use the live client-side DevArmory tool right above this guide—everything executes locally in browser memory.</p>
                </div>
              </div>
            """,
            "related_title": "More Developer Comparison Guides",
            "related_links": neighbors,
        })

    # 4. 20 High-Volume Tool Synonym Pages (direct search-intent capture)
    synonyms = [
        ("url-encoder-decoder", "base64", "URL Encoder & Decoder Online", "Encode and decode URL query strings and percent-encoded URI components 100% locally in your browser."),
        ("base64-to-text", "base64", "Base64 to Text Decoder Online", "Decode Base64 strings back into clean UTF-8 text offline with zero server uploads."),
        ("text-to-base64", "base64", "Text to Base64 Encoder Online", "Convert plain text, JSON, or credentials into Base64 locally in browser memory."),
        ("sha256-hash-generator", "hash", "SHA-256 Hash Generator Online", "Compute cryptographic SHA-256 and SHA-1 digests using Web Crypto API 100% locally."),
        ("uuid-v4-generator", "hash", "UUID v4 Generator Online", "Generate bulk cryptographically random RFC 4122 UUIDv4 identifiers offline."),
        ("jwt-decoder", "jwt", "JWT Decoder Online (Offline & Private)", "Decode JSON Web Token headers, payload claims, and expiration timestamps safely in browser memory."),
        ("unix-timestamp-converter", "epoch", "Unix Timestamp Converter Online", "Convert 10-digit or 13-digit Unix epoch timestamps to local and UTC dates instantaneously."),
        ("sql-beautifier", "sql", "SQL Beautifier & Indenter Online", "Format messy PostgreSQL, MySQL, and SQLite queries with clean uppercase keywords and aligned JOINs."),
        ("json-validator", "json", "JSON Validator & Syntax Checker Online", "Validate JSON syntax and spot missing commas or invalid quotes locally with zero uploads."),
        ("json-minifier", "json", "JSON Minifier & Compressor Online", "Strip whitespace and compress JSON payloads into a single minified line offline."),
        ("markdown-table-generator", "markdown", "Markdown Table Generator & Live Preview", "Insert and format clean GitHub-Flavored Markdown tables with live HTML preview."),
        ("wcag-contrast-checker", "colors", "WCAG Color Contrast Checker (AA & AAA)", "Audit foreground/background color contrast ratios against WCAG 2.1 AA and AAA accessibility standards."),
        ("hex-to-rgb-converter", "colors", "HEX to RGB & HSL Color Converter", "Convert CSS HEX, RGB, and HSL color values live with instant contrast badges."),
        ("binary-to-decimal", "numbase", "Binary to Decimal & Hex Converter", "Convert Binary (Base 2), Octal (Base 8), Decimal (Base 10), and Hexadecimal (Base 16) numbers live."),
        ("hex-to-decimal", "numbase", "Hexadecimal to Decimal Converter", "Translate Hex (0xFF) values into Decimal, Binary, and Octal instantaneously."),
        ("camelcase-converter", "textcase", "camelCase & PascalCase Text Converter", "Convert variable names and identifiers between camelCase, PascalCase, snake_case, and kebab-case."),
        ("snake-case-converter", "textcase", "snake_case Text Converter Online", "Convert strings, JSON keys, and SQL column names to snake_case cleanly offline."),
        ("kebab-case-converter", "textcase", "kebab-case & URL Slug Generator", "Turn titles and headings into clean SEO-friendly kebab-case URL slugs locally."),
        ("css-box-shadow-generator", "cssgen", "CSS Box-Shadow Generator Online", "Visually design smooth layered CSS box-shadows and copy clean CSS rules."),
        ("css-gradient-generator", "cssgen", "CSS Linear Gradient Generator Online", "Build modern CSS linear gradients and glassmorphism styles interactively."),
    ]
    for slug, tool_id, h1, desc in synonyms:
        pages.append({
            "id": tool_id,
            "slug": slug,
            "priority": "0.8",
            "title": f"{h1} — Free & 100% Offline | DevArmory",
            "meta_desc": desc,
            "h1": h1,
            "article_title": f"{h1} — Zero Server Uploads",
            "article_body": f"""
              <p>{desc}</p>
              <div class="faq-grid">
                <div class="faq-item">
                  <h4>Does {h1} work offline?</h4>
                  <p>Yes! DevArmory is an offline-first PWA. All processing happens locally in your browser with zero tracking or server uploads.</p>
                </div>
              </div>
            """,
        })

    return pages
