#!/usr/bin/env python3
"""
Generates dedicated SEO landing pages and crawlable legal/about routes for DevArmory.
Creates clean directories in public/<slug>/index.html and regenerates public/sitemap.xml.
"""

import os
import re

PUBLIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public")
BASE_HTML_PATH = os.path.join(PUBLIC_DIR, "index.html")

with open(BASE_HTML_PATH, "r", encoding="utf-8") as f:
    base_html = f.read()

TOOLS_SEO = [
    {
        "id": "ts",
        "slug": "json-to-typescript",
        "priority": "0.9",
        "title": "Online JSON to TypeScript Converter — Free Interface & Type Generator | DevArmory",
        "meta_desc": "Convert JSON objects and API payloads into clean, type-safe TypeScript interfaces and types online. 100% client-side with zero server uploads and drag-and-drop support.",
        "h1": "JSON to TypeScript Generator",
        "article_title": "Generate Strict TypeScript Interfaces from JSON Privately",
        "article_body": """
          <p>Writing TypeScript interfaces by hand from complex API responses or large JSON files is repetitive and error-prone. DevArmory's <strong>JSON to TypeScript Generator</strong> analyzes your JSON structure recursively and generates clean, strictly typed interfaces or type aliases in milliseconds.</p>
          <h3>Why Engineers Use DevArmory for TypeScript Generation</h3>
          <ul>
            <li><strong>Intelligent Type Inference:</strong> Infers primitive types (string, number, boolean), handles nested objects, and parses arrays into typed lists (e.g. <code>User[]</code> or <code>string[]</code>).</li>
            <li><strong>Interface or Type Modes:</strong> Toggle effortlessly between standard <code>interface</code> definitions and modern <code>type</code> aliases.</li>
            <li><strong>Drag &amp; Drop File Support:</strong> Drag any <code>.json</code> file straight from your computer into the editor to generate types immediately.</li>
            <li><strong>Zero Server Uploads:</strong> Safe for customer API responses and private schemas containing sensitive production fields.</li>
          </ul>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Does it handle nested objects and arrays?</h4>
              <p>Yes! DevArmory extracts nested sub-objects into standalone PascalCase interfaces and types (e.g. <code>UserProfile</code>, <code>Address</code>) for clean code organization.</p>
            </div>
            <div class="faq-item">
              <h4>Can I drag a .json file directly?</h4>
              <p>Yes! Drag any JSON file from your desktop directly onto the editor box to load and convert it instantly.</p>
            </div>
          </div>
        """
    },
    {
        "id": "diff",
        "slug": "diff-checker",
        "priority": "0.9",
        "title": "Online Code Diff Checker — Free Side-by-Side & Unified Diff | DevArmory",
        "meta_desc": "Free, 100% private online code and text diff checker. Compare two snippets side-by-side with line-by-line additions, deletions, and stats in local browser memory.",
        "h1": "Visual Code & Text Diff Checker",
        "article_title": "Compare Code & Text Differences Privately in Real-Time",
        "article_body": """
          <p>DevArmory's <strong>Code &amp; Text Diff Checker</strong> provides instant, side-by-side visual difference highlighting for source code, configuration files, and raw text. Unlike typical online diff tools that send your proprietary algorithms or internal secrets to remote cloud servers, DevArmory executes the diff algorithm <strong>100% locally in your web browser</strong>.</p>
          <h3>Key Features of the Diff Checker</h3>
          <ul>
            <li><strong>Side-by-Side &amp; Unified Comparisons:</strong> Clearly view insertions in green, deletions in red, and unchanged lines in dark mode syntax.</li>
            <li><strong>Zero Server Uploads:</strong> Your intellectual property, database schemas, and private tokens never leave your computer.</li>
            <li><strong>Shareable Team Links:</strong> Click &ldquo;Share Diff&rdquo; to generate a compressed client-side URL that lets teammates view the exact same comparison with zero database storage.</li>
            <li><strong>Works Completely Offline:</strong> Add DevArmory to your desktop as a PWA and compare files during flights or offline field work.</li>
          </ul>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Is my code uploaded to a server?</h4>
              <p>No. DevArmory processes all diff computations entirely in your browser's JavaScript engine. Check your Network tab: zero outbound requests are made.</p>
            </div>
            <div class="faq-item">
              <h4>What programming languages are supported?</h4>
              <p>All languages! The diff engine performs line-by-line Myers diff analysis suitable for JavaScript, Python, TypeScript, Rust, Go, SQL, HTML, CSS, JSON, and YAML.</p>
            </div>
          </div>
        """
    },
    {
        "id": "json",
        "slug": "json-formatter",
        "priority": "0.9",
        "title": "Online JSON Formatter & Validator — 100% Offline & Private | DevArmory",
        "meta_desc": "Format, beautify, validate, and minify JSON data online. 100% client-side with zero server uploads. Inspect syntax errors, format indentation, and share with team.",
        "h1": "JSON Formatter & Validator",
        "article_title": "Clean, Validate, and Beautify JSON Privately",
        "article_body": """
          <p>DevArmory's <strong>JSON Formatter &amp; Validator</strong> is built for software engineers who need to quickly format, validate, and debug JSON payloads without risking data compliance. Many free web utilities quietly log user inputs to remote databases; DevArmory parses and formats everything purely in local browser memory.</p>
          <h3>Why Engineers Use DevArmory for JSON</h3>
          <ul>
            <li><strong>Instant Formatting &amp; Minification:</strong> Switch between 2-space indentation, 4-space indentation, tabs, or compressed single-line minified JSON with one click.</li>
            <li><strong>Exact Syntax Error Highlighting:</strong> Catches missing commas, trailing commas, unquoted keys, and mismatched brackets with descriptive error positions.</li>
            <li><strong>Zero Tracking Guarantee:</strong> Safe for customer records containing PII, API responses, and confidential production logs.</li>
          </ul>
        """
    },
    {
        "id": "curl",
        "slug": "curl-to-code",
        "priority": "0.9",
        "title": "cURL to Code Converter — Convert cURL to Python, Fetch, Go & Axios | DevArmory",
        "meta_desc": "Convert raw cURL commands into clean Python Requests, JavaScript Fetch, Node.js Axios, Go, Rust, and PHP code snippets online. Free and 100% client-side.",
        "h1": "cURL to Code Converter",
        "article_title": "Transform cURL Commands into Production-Ready Code",
        "article_body": """
          <p>Copying a network request from Chrome DevTools as cURL and translating it into Python, Fetch, or Go is an everyday development chore. DevArmory's <strong>cURL to Code Converter</strong> parses HTTP methods, headers, authentication tokens, query params, and request bodies, generating clean, idiomatic code snippets in seconds.</p>
          <h3>Supported Programming Languages</h3>
          <ul>
            <li><strong>JavaScript (Native Fetch):</strong> Modern async/await browser and Node 18+ code.</li>
            <li><strong>Python (requests):</strong> Pythonic dictionary headers and payload handling.</li>
            <li><strong>Go (net/http):</strong> Production-ready Go HTTP requests with error checks.</li>
            <li><strong>Node.js (Axios):</strong> Clean promise-based Axios requests.</li>
          </ul>
        """
    },
    {
        "id": "sql",
        "slug": "sql-formatter",
        "priority": "0.9",
        "title": "SQL Formatter & Query Beautifier Online — PostgreSQL, MySQL, SQLite | DevArmory",
        "meta_desc": "Format, beautify, and indent raw SQL queries online. Supports PostgreSQL, MySQL, SQLite, and BigQuery dialects. 100% client-side and secure.",
        "h1": "SQL Formatter & Beautifier",
        "article_title": "Beautify and Indent Complex SQL Queries Privately",
        "article_body": """
          <p>Unformatted SQL queries generated by ORMs or extracted from logs are often impossible to read. DevArmory's <strong>SQL Formatter</strong> standardizes keyword capitalization (SELECT, FROM, WHERE, JOIN), indents subqueries, and aligns clauses for optimal readability.</p>
          <h3>Supported Dialects &amp; Features</h3>
          <ul>
            <li><strong>Keyword Capitalization:</strong> Automatically converts SQL keywords to standardized uppercase.</li>
            <li><strong>Multi-Table JOIN Alignment:</strong> Neatly structures INNER, LEFT, RIGHT, and FULL OUTER JOIN clauses.</li>
            <li><strong>Zero Server Storage:</strong> Your private database table names, column structures, and schemas remain completely confidential on your machine.</li>
          </ul>
        """
    },
    {
        "id": "jwt",
        "slug": "jwt-inspector",
        "priority": "0.9",
        "title": "JWT Token Inspector & Decoder Online — Private & Offline | DevArmory",
        "meta_desc": "Decode and inspect JSON Web Tokens (JWT) safely online. View headers, payload claims, and human-readable expiration dates without uploading tokens to unknown servers.",
        "h1": "JSON Web Token (JWT) Inspector",
        "article_title": "Decode and Audit JWT Tokens with Zero Server Leakage",
        "article_body": """
          <p>Pasting JSON Web Tokens into popular online decoders is a known security vulnerability. If your JWT contains user email addresses, tenant IDs, or private signing keys, sending it across the public web is risky. DevArmory's <strong>JWT Token Inspector</strong> decodes tokens 100% locally in your browser memory.</p>
          <h3>What the JWT Inspector Provides</h3>
          <ul>
            <li><strong>Three-Part Syntax Color-Coding:</strong> Visually isolates Header (Red), Payload (Purple), and Signature (Cyan).</li>
            <li><strong>Human-Readable Expiration Timestamps:</strong> Translates UNIX epoch timestamps (<code>exp</code>, <code>iat</code>, <code>nbf</code>) into exact local and UTC dates.</li>
            <li><strong>Zero Network Calls:</strong> Inspect auth tokens with complete peace of mind.</li>
          </ul>
        """
    },
    {
        "id": "mock",
        "slug": "mock-data-generator",
        "priority": "0.8",
        "title": "Online Mock Data Generator — Fake JSON Schemas & Records | DevArmory",
        "meta_desc": "Generate realistic mock JSON datasets with names, emails, UUIDs, companies, and timestamps. Free, client-side, with instant 1-click JSON file downloads.",
        "h1": "Mock Data Generator",
        "article_title": "Generate Realistic Mock Datasets in Seconds",
        "article_body": """
          <p>When prototyping frontend applications, designing databases, or writing unit tests, having realistic mock data is essential. DevArmory's <strong>Mock Data Generator</strong> generates up to 100 structured JSON records with custom fields and instant downloads.</p>
        """
    },
    {
        "id": "colors",
        "slug": "color-contrast-checker",
        "priority": "0.8",
        "title": "WCAG Color Contrast Checker & Studio — Free Accessibility Tool | DevArmory",
        "meta_desc": "Test color contrast ratios against WCAG 2.1 AA and AAA standards. Convert between HEX, RGB, and HSL with visual color swatches and shareable palettes.",
        "h1": "Color & WCAG Contrast Studio",
        "article_title": "Ensure Web Accessibility with Instant WCAG Contrast Scoring",
        "article_body": """
          <p>Web accessibility compliance (ADA / WCAG) requires sufficient contrast between text and background colors. DevArmory's <strong>Color &amp; Contrast Studio</strong> evaluates contrast ratios against official <strong>WCAG 2.1 AA and AAA</strong> criteria in real time.</p>
        """
    },
    {
        "id": "regex",
        "slug": "regex-tester",
        "priority": "0.8",
        "title": "Online RegEx Sandbox & Regex Tester — Real-Time Evaluation | DevArmory",
        "meta_desc": "Test regular expressions online with real-time match highlighting, group capture extraction, and flag toggles. 100% client-side and free.",
        "h1": "Regular Expression (RegEx) Sandbox",
        "article_title": "Test and Debug Regular Expressions in Real-Time",
        "article_body": """
          <p>Testing regular expressions shouldn't require uploading sensitive test logs to unknown websites. DevArmory's <strong>RegEx Sandbox</strong> tests JavaScript regular expressions against test text in real time with syntax error alerts.</p>
        """
    },
    {
        "id": "markdown",
        "slug": "markdown-studio",
        "priority": "0.8",
        "title": "Online Markdown Editor & Live Table Generator — 100% Offline | DevArmory",
        "meta_desc": "Write and preview GitHub-flavored Markdown in real time with 1-click table generation and HTML export. 100% client-side and private.",
        "h1": "Markdown Studio & Tables",
        "article_title": "Real-Time Markdown Preview & Table Builder",
        "article_body": """
          <p>Draft READMEs, documentation, and technical specs with instant side-by-side preview, quick Markdown table scaffolding, and one-click HTML export.</p>
        """
    },
    {
        "id": "base64",
        "slug": "base64-encoder",
        "priority": "0.8",
        "title": "Base64 & URL Encoder / Decoder Online — UTF-8 Safe & Offline | DevArmory",
        "meta_desc": "Encode and decode Base64 strings and URL parameters locally in your browser. Full UTF-8 support with zero server uploads.",
        "h1": "Base64 & URL Encoder / Decoder",
        "article_title": "Encode and Decode Base64 & URLs Locally",
        "article_body": """
          <p>Safely encode or decode Base64 payloads, Basic Auth headers, and URI components in browser memory without exposing credentials to external servers.</p>
        """
    },
    {
        "id": "epoch",
        "slug": "epoch-converter",
        "priority": "0.8",
        "title": "Unix Timestamp & Epoch Converter Online — Seconds & Milliseconds | DevArmory",
        "meta_desc": "Convert Unix epoch timestamps (seconds or milliseconds) to human-readable UTC and local dates, or convert calendar dates to epoch timestamps.",
        "h1": "Unix Timestamp & Epoch Converter",
        "article_title": "Convert Unix Timestamps & Dates Instantly",
        "article_body": """
          <p>Inspect live Unix epoch time and convert seamlessly between epoch seconds, milliseconds, ISO-8601 UTC strings, and your local timezone.</p>
        """
    },
    {
        "id": "cron",
        "slug": "cron-explainer",
        "priority": "0.8",
        "title": "Cron Expression Explainer & Schedule Calculator Online | DevArmory",
        "meta_desc": "Translate 5-field cron schedule expressions into plain English and preview upcoming execution timestamps. Free and 100% client-side.",
        "h1": "Cron Expression Explainer",
        "article_title": "Validate Cron Schedules & Preview Next Runs",
        "article_body": """
          <p>Avoid costly scheduling mistakes in cron jobs, GitHub Actions, and cloud schedulers by translating cron syntax into plain human language and verifying upcoming trigger times.</p>
        """
    },
    {
        "id": "hash",
        "slug": "uuid-hash-generator",
        "priority": "0.8",
        "title": "UUID v4 & SHA-256 / SHA-1 Hash Generator Online | DevArmory",
        "meta_desc": "Generate cryptographically secure UUID v4 identifiers in bulk and compute SHA-256 and SHA-1 hashes using native Web Crypto APIs.",
        "h1": "UUID & Hash Generator",
        "article_title": "Cryptographic UUIDs & Hashes via Web Crypto API",
        "article_body": """
          <p>Generate RFC-compliant v4 UUIDs and compute SHA-256 / SHA-1 digests directly in your browser using hardware-backed Web Crypto primitives.</p>
        """
    },
    {
        "id": "qr",
        "slug": "qr-code-generator",
        "priority": "0.7",
        "title": "SVG QR Code & Wi-Fi QR Generator Online — Zero Tracking | DevArmory",
        "meta_desc": "Generate crisp vector SVG QR codes for URLs, text, and Wi-Fi network credentials (WPA/WPA2) 100% offline in your browser.",
        "h1": "QR Code & Wi-Fi Sharing",
        "article_title": "Create Clean Vector SVG QR Codes Privately",
        "article_body": """
          <p>Generate scalable SVG QR codes for links or guest Wi-Fi networks without routing links through third-party redirect trackers.</p>
        """
    },
    {
        "id": "git",
        "slug": "git-cheat-sheet",
        "priority": "0.7",
        "title": "Interactive Git Command Cheat Sheet — Search & Copy | DevArmory",
        "meta_desc": "Quickly search and copy essential Git commands for rebasing, undoing commits, stashing untracked files, cherry-picking, and branch management.",
        "h1": "Git Command Cheat Sheet",
        "article_title": "Essential Git Commands at Your Fingertips",
        "article_body": """
          <p>Filter everyday Git workflows by keyword and copy exact commands to your clipboard in one click.</p>
        """
    },
    {
        "id": "csv",
        "slug": "json-csv-converter",
        "priority": "0.9",
        "title": "Online JSON to CSV & YAML Converter — Free Bidirectional Tool | DevArmory",
        "meta_desc": "Convert JSON arrays to CSV spreadsheets or YAML configs and back in seconds. 100% client-side in your browser with custom delimiters and zero uploads.",
        "h1": "JSON ↔ CSV / YAML Converter",
        "article_title": "Convert Between JSON, CSV, and YAML Without Uploading Data",
        "article_body": """
          <p>Exporting API payloads to spreadsheets or converting configuration files between JSON and YAML shouldn't require uploading proprietary data to an external server. DevArmory's <strong>JSON ↔ CSV / YAML Converter</strong> transforms structured data 100% locally in your browser.</p>
          <h3>How to Use It</h3>
          <ul>
            <li><strong>JSON → CSV:</strong> Paste an array of JSON objects, choose comma, semicolon, or tab delimiter, and download a ready-to-open <code>.csv</code> file.</li>
            <li><strong>CSV → JSON:</strong> Paste spreadsheet rows with a header line to infer numbers, booleans, and strings into clean JSON.</li>
            <li><strong>JSON ↔ YAML:</strong> Switch between JSON and YAML configuration syntax instantly with the Swap button.</li>
          </ul>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Does it handle commas inside quoted CSV cells?</h4>
              <p>Yes! The RFC-4180 compliant parser preserves quoted commas, escaped quotes, and multi-line values.</p>
            </div>
            <div class="faq-item">
              <h4>Is my spreadsheet or config data uploaded?</h4>
              <p>Never. All parsing and serialization run in local JavaScript memory.</p>
            </div>
          </div>
        """
    },
    {
        "id": "img",
        "slug": "image-compressor",
        "priority": "0.9",
        "title": "Free Online Image Compressor & WebP/PNG Converter — Zero Uploads | DevArmory",
        "meta_desc": "Compress PNG, JPEG, and WebP images or resize and convert formats 100% locally in your browser using HTML5 Canvas. Fast, private, and free.",
        "h1": "Image Compressor & WebP Converter",
        "article_title": "Shrink Image File Sizes & Convert to WebP Privately",
        "article_body": """
          <p>Large unoptimized images slow down websites and hurt Core Web Vitals. DevArmory's <strong>Image Compressor &amp; WebP Converter</strong> uses your browser's native HTML5 Canvas engine to resize and re-encode images locally with zero server uploads.</p>
          <h3>Supported Workflows</h3>
          <ul>
            <li><strong>Convert PNG/JPG to WebP:</strong> Cut image weight by 30–80% for faster web pages.</li>
            <li><strong>Resize on Export:</strong> Set an optional Max Width in pixels while preserving aspect ratio.</li>
            <li><strong>Private Local Processing:</strong> Ideal for screenshots, client mockups, and internal docs.</li>
          </ul>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>Why choose WebP over PNG or JPEG?</h4>
              <p>WebP delivers smaller file sizes at equivalent visual quality and is supported by all modern browsers.</p>
            </div>
            <div class="faq-item">
              <h4>Are my images stored anywhere?</h4>
              <p>No. Images never leave your device—compression happens inside a temporary in-memory Canvas.</p>
            </div>
          </div>
        """
    },
    {
        "id": "pass",
        "slug": "password-generator",
        "priority": "0.9",
        "title": "Cryptographic Password & API Key Generator (Web Crypto) | DevArmory",
        "meta_desc": "Generate high-entropy passwords, passphrases, hex API keys, and Base64URL secrets locally using window.crypto.getRandomValues().",
        "h1": "Password & API Key Generator",
        "article_title": "Generate Unbiased Secrets with the Web Crypto API",
        "article_body": """
          <p>Never rely on <code>Math.random()</code> or remote web generators for credentials. DevArmory's <strong>Password &amp; API Key Generator</strong> uses your browser's hardware-backed <code>crypto.getRandomValues()</code> CSPRNG with rejection sampling to eliminate modulo bias.</p>
          <h3>Available Secret Modes</h3>
          <ul>
            <li><strong>Strong Passwords:</strong> Customizable 8–64 character length and character classes with live bit-entropy calculation.</li>
            <li><strong>Hex API Keys &amp; Base64URL Tokens:</strong> Ideal for webhook secrets, JWT signing keys, and environment variables.</li>
            <li><strong>Memorable Passphrases:</strong> Multi-word dash-separated phrases that are easy to type yet strong.</li>
          </ul>
          <div class="faq-grid">
            <div class="faq-item">
              <h4>How much entropy do I need?</h4>
              <p>70+ bits is strong for standard logins; 128+ bits (e.g. a 256-bit hex key) is recommended for API and signing secrets.</p>
            </div>
            <div class="faq-item">
              <h4>Are generated keys logged or sent over the network?</h4>
              <p>No. Everything is generated offline in browser memory.</p>
            </div>
          </div>
        """
    },
    {
        "id": "cidr",
        "slug": "cidr-calculator",
        "priority": "0.9",
        "title": "Online CIDR & IPv4 Subnet Calculator — Netmask, Host Range & Broadcast | DevArmory",
        "meta_desc": "Calculate IPv4 network address, broadcast address, subnet mask, wildcard mask, and usable host IP ranges from any CIDR block 100% offline.",
        "h1": "CIDR / IPv4 Subnet Calculator",
        "article_title": "Calculate IPv4 Subnets, Netmasks, and Host Ranges Offline",
        "article_body": """
          <p>Plan VPCs, firewall rules, and local networks instantly with DevArmory's <strong>CIDR / Subnet Calculator</strong>. Enter any IPv4 CIDR block (such as <code>10.0.0.0/16</code> or <code>192.168.1.0/24</code>) to compute the exact network address, broadcast address, first/last usable host, subnet mask, wildcard mask, and total usable IP count.</p>
        """
    },
    {
        "id": "chmod",
        "slug": "chmod-calculator",
        "priority": "0.9",
        "title": "Linux Chmod Permissions Calculator — Octal & Symbolic (755, 644, 600) | DevArmory",
        "meta_desc": "Interactive Linux chmod permissions calculator. Toggle Owner, Group, and Public read/write/execute bits to generate octal (755, 644, 600) and symbolic (-rwxr-xr-x) commands.",
        "h1": "Linux chmod Permissions Calculator",
        "article_title": "Generate Exact Linux File Permission Commands in Seconds",
        "article_body": """
          <p>Quickly convert between Linux file permission checkboxes, octal notation (<code>755</code>, <code>644</code>, <code>600</code>), and symbolic notation (<code>-rwxr-xr-x</code>). Includes one-click presets for SSH private keys, shell scripts, and web server files.</p>
        """
    },
    {
        "id": "cssgen",
        "slug": "css-generator",
        "priority": "0.8",
        "title": "CSS Gradient & Box-Shadow Generator Online — Live Preview | DevArmory",
        "meta_desc": "Design modern CSS linear gradients, soft box-shadows, and border-radius cards visually and copy clean, production-ready CSS code instantly.",
        "h1": "CSS Gradient & Box-Shadow Generator",
        "article_title": "Visual CSS Linear Gradient & Box-Shadow Studio",
        "article_body": """
          <p>Dial in two-stop gradients, angle, blur radius, and rounded corners with a real-time preview card, then copy the clean CSS declaration directly into your stylesheet.</p>
        """
    },
    {
        "id": "urlparse",
        "slug": "url-parser",
        "priority": "0.8",
        "title": "Online URL Parser & Query String Inspector — 100% Client-Side | DevArmory",
        "meta_desc": "Break down any URL into protocol, host, port, pathname, hash, and decoded query string parameters locally in your browser.",
        "h1": "URL & Query String Parser",
        "article_title": "Inspect Complex URLs & Decoded Query Parameters Privately",
        "article_body": """
          <p>Debug OAuth callbacks, webhook URLs, and UTM tracking links safely in browser memory without sending API keys or tokens to a remote server.</p>
        """
    },
    {
        "id": "textcase",
        "slug": "text-case-converter",
        "priority": "0.8",
        "title": "Text Case Converter, Slugify & Line Dedupe Tool Online | DevArmory",
        "meta_desc": "Convert text between camelCase, PascalCase, snake_case, kebab-case, CONSTANT_CASE, Title Case, and URL slugs. Deduplicate and sort lines locally.",
        "h1": "Text Case, Slugify & Line Studio",
        "article_title": "Convert Variable Naming Conventions & Clean Text Lists",
        "article_body": """
          <p>Instantly transform variable names, API fields, headings, and multi-line lists across every programming case convention, with built-in line deduplication and alphabetical sorting.</p>
        """
    },
    {
        "id": "httpstatus",
        "slug": "http-status-codes",
        "priority": "0.8",
        "title": "HTTP Status Code Reference & Searchable Explorer (2xx–5xx) | DevArmory",
        "meta_desc": "Fast, searchable reference for HTTP status codes including 200, 201, 204, 301, 400, 401, 403, 404, 429, 500, 502, 503, and 504.",
        "h1": "HTTP Status Code Explorer",
        "article_title": "Searchable HTTP Response Status Code Guide",
        "article_body": """
          <p>Look up any HTTP response code or keyword (such as rate limit, redirect, unauthorized, or gateway timeout) to verify REST API semantics while debugging.</p>
        """
    },
    {
        "id": "numbase",
        "slug": "number-base-converter",
        "priority": "0.8",
        "title": "Number Base Converter — Binary, Octal, Decimal & Hexadecimal | DevArmory",
        "meta_desc": "Live bidirectional converter between Decimal (base 10), Hexadecimal (base 16), Binary (base 2), and Octal (base 8) with BigInt precision.",
        "h1": "Number Base Converter",
        "article_title": "Convert Between Binary, Octal, Decimal, and Hexadecimal",
        "article_body": """
          <p>Type into any base field to instantly convert large integers across Base 2, Base 8, Base 10, and Base 16 using arbitrary-precision JavaScript BigInt math.</p>
        """
    },
    {
        "id": "cheatsheets",
        "slug": "cheatsheets",
        "priority": "0.9",
        "title": "Developer Cheatsheets — Docker, Linux/Bash, SQL & RegEx Commands | DevArmory",
        "meta_desc": "Interactive, click-to-copy developer cheatsheets for Docker containers, Linux/Bash sysadmin commands, SQL query patterns, and RegEx tokens.",
        "h1": "Developer Cheatsheets",
        "article_title": "Click-to-Copy Cheatsheets for Docker, Linux, SQL, and RegEx",
        "article_body": """
          <p>Keep the most frequently used Docker, Linux/Bash, SQL, and Regular Expression commands one click away—100% offline with instant clipboard copy.</p>
        """
    },
    {
        "id": "about",
        "slug": "about",
        "priority": "0.6",
        "is_info": True,
        "title": "About DevArmory — Privacy-First Developer Utilities by Supply4u Studio",
        "meta_desc": "Learn about DevArmory's 100% client-side architecture, zero-server guarantee, and our publisher Supply4u Studio.",
        "h1": "About DevArmory & Mission",
        "article_title": "",
        "article_body": ""
    },
    {
        "id": "privacy",
        "slug": "privacy",
        "priority": "0.5",
        "is_info": True,
        "title": "Privacy Policy & Cookie Policy — DevArmory",
        "meta_desc": "DevArmory Privacy Policy and Cookie Policy. All 16 developer utilities run 100% client-side with zero code or data uploaded to any server.",
        "h1": "Privacy Policy & Cookies",
        "article_title": "",
        "article_body": ""
    },
    {
        "id": "terms",
        "slug": "terms",
        "priority": "0.5",
        "is_info": True,
        "title": "Terms of Service — DevArmory",
        "meta_desc": "Terms of Service and license agreement for using DevArmory's client-side developer tools at devarmory.org.",
        "h1": "Terms of Service",
        "article_title": "",
        "article_body": ""
    },
    {
        "id": "privacy",
        "slug": "cookies",
        "priority": "0.4",
        "is_info": True,
        "canonical_override": "https://devarmory.org/privacy/",
        "title": "Cookie Policy & Privacy Preferences — DevArmory",
        "meta_desc": "Information about local storage and third-party advertising cookies used on DevArmory (devarmory.org).",
        "h1": "Privacy Policy & Cookies",
        "article_title": "",
        "article_body": ""
    }
]

for tool in TOOLS_SEO:
    slug = tool["slug"]
    tool_id = tool["id"]
    dir_path = os.path.join(PUBLIC_DIR, slug)
    os.makedirs(dir_path, exist_ok=True)
    out_file = os.path.join(dir_path, "index.html")

    html = base_html
    canonical_url = tool.get("canonical_override", f"https://devarmory.org/{slug}/")

    # Replace Title, Meta Description, Canonical, and OG URL/Title/Description
    html = re.sub(r'<title>.*?</title>', f'<title>{tool["title"]}</title>', html)
    html = re.sub(
        r'<meta name="description" content=".*?">',
        f'<meta name="description" content="{tool["meta_desc"]}">',
        html
    )
    html = re.sub(
        r'<link rel="canonical" href=".*?">',
        f'<link rel="canonical" href="{canonical_url}">',
        html
    )
    html = re.sub(
        r'<meta property="og:url" content=".*?">',
        f'<meta property="og:url" content="{canonical_url}">',
        html
    )
    html = re.sub(
        r'<meta property="og:title" content=".*?">',
        f'<meta property="og:title" content="{tool["title"]}">',
        html
    )
    html = re.sub(
        r'<meta name="twitter:title" content=".*?">',
        f'<meta name="twitter:title" content="{tool["title"]}">',
        html
    )

    # Replace JSON-LD Schema
    schema_type = "WebPage" if tool.get("is_info") else "SoftwareApplication"
    if schema_type == "SoftwareApplication":
        schema_json = f'''  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "DevArmory {tool['h1']}",
    "operatingSystem": "All",
    "applicationCategory": "DeveloperApplication",
    "offers": {{
      "@type": "Offer",
      "price": "0",
      "priceCurrency": "USD"
    }},
    "publisher": {{
      "@type": "Organization",
      "name": "Supply4u Studio",
      "url": "https://supply4uapps.com"
    }},
    "url": "{canonical_url}",
    "description": "{tool['meta_desc']}"
  }}
  </script>'''
    else:
        schema_json = f'''  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "WebPage",
    "name": "{tool['title']}",
    "url": "{canonical_url}",
    "description": "{tool['meta_desc']}"
  }}
  </script>'''

    html = re.sub(
        r'\s*<script type="application/ld\+json">.*?</script>',
        "\n" + schema_json,
        html,
        flags=re.DOTALL
    )

    # Switch initial active tool panel
    if tool_id != "hub":
        html = html.replace('class="tool-panel active" id="panel-hub"', 'class="tool-panel" id="panel-hub"')
        html = html.replace(f'class="tool-panel" id="panel-{tool_id}"', f'class="tool-panel active" id="panel-{tool_id}"')
        html = html.replace('class="nav-item active" data-tool="hub"', 'class="nav-item" data-tool="hub"')
        html = html.replace(f'class="nav-item" data-tool="{tool_id}"', f'class="nav-item active" data-tool="{tool_id}"')

    # Update active tool heading
    html = re.sub(
        r'<h2 class="current-tool-title" id="activeToolHeading">.*?</h2>',
        f'<h2 class="current-tool-title" id="activeToolHeading">{tool["h1"]}</h2>',
        html
    )

    # Append SEO article card inside the tool panel for tool pages
    if tool.get("article_title"):
        article_html = f'''
          <div class="seo-article-card">
            <h2>{tool['article_title']}</h2>
            {tool['article_body']}
          </div>
'''
        idx = html.find(f'id="panel-{tool_id}"')
        if idx != -1:
            next_panel = html.find('<div class="tool-panel"', idx + 20)
            if next_panel == -1:
                next_panel = html.find('<!-- Developer Desk Gear (Amazon Associates) -->', idx + 20)
            if next_panel == -1:
                next_panel = html.find('<!-- Supply4u Studio Ecosystem Cross-Promotion Bar -->', idx + 20)
            close_div = html.rfind('</div>', idx, next_panel)
            if close_div != -1:
                html = html[:close_div] + article_html + html[close_div:]

    with open(out_file, "w", encoding="utf-8") as out_f:
        out_f.write(html)
    print(f"Generated page: {slug}/index.html")

# Generate clean canonical sitemap.xml (zero # hash fragments)
sitemap_lines = [
    '<?xml version="1.0" encoding="UTF-8"?>',
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    '  <url><loc>https://devarmory.org/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>'
]
for tool in TOOLS_SEO:
    if tool.get("canonical_override"):
        continue
    freq = "monthly" if tool.get("is_info") else "weekly"
    sitemap_lines.append(
        f'  <url><loc>https://devarmory.org/{tool["slug"]}/</loc><changefreq>{freq}</changefreq><priority>{tool["priority"]}</priority></url>'
    )
sitemap_lines.append('</urlset>\n')

with open(os.path.join(PUBLIC_DIR, "sitemap.xml"), "w", encoding="utf-8") as sf:
    sf.write("\n".join(sitemap_lines))

print("Generated clean canonical sitemap.xml!")
