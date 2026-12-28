#!/usr/bin/env python3
"""
Synchronizes chrome-extension/ from public/ (single source of truth) and
repackages DevArmory_Chrome_Extension_MV3.zip for Chrome Web Store upload.

Transformations for Manifest V3 compliance:
- Copies shared offline assets (app.js, tools-v2.js, enhancements.js, style.css, qr-code.js, icon.svg) verbatim.
- Builds chrome-extension/index.html from public/index.html:
  - Strips external AdSense / Funding Choices scripts & web PWA manifest link (disallowed by MV3 CSP).
  - Converts root-relative asset paths (/style.css?v=..., /app.js?v=...) to extension-relative paths.
  - Rewrites standalone web-only pages (/errors/, /about/, /privacy/, /terms/) to https://devarmory.org/...
    so clicking footer/legal links opens cleanly in a new browser tab instead of ERR_FILE_NOT_FOUND.
"""

import os
import re
import shutil
import zipfile

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(ROOT_DIR, "public")
EXT_DIR = os.path.join(ROOT_DIR, "chrome-extension")
ZIP_PATH = os.path.join(ROOT_DIR, "DevArmory_Chrome_Extension_MV3.zip")

SHARED_FILES = [
    "app.js",
    "tools-v2.js",
    "enhancements.js",
    "style.css",
    "qr-code.js",
    "icon.svg",
]


def build_extension_html(public_html: str) -> str:
    html = public_html

    # 1. Remove web-only <link rel="manifest">, consent.js, and AdSense scripts for strict MV3 CSP
    html = re.sub(r'\s*<link rel="manifest" href="/manifest\.json">', "", html)
    html = re.sub(r'\s*<script src="/consent\.js[^"]*"></script>', "", html)
    html = re.sub(r'\s*<!-- Google AdSense Official Script -->', "", html)
    html = re.sub(r'\s*<meta name="google-adsense-account"[^>]*>', "", html)
    html = re.sub(
        r'\s*<script async src="https://pagead2\.googlesyndication\.com/[^"]*"[^>]*></script>',
        "",
        html,
    )
    html = re.sub(r'\s*<script src="/adsense-slots\.js"[^>]*></script>', "", html)

    # Chrome Web Store policy: affiliate links must serve the extension's core function, so the
    # website's Amazon section and ad section stay out of the extension.
    html, gear = re.subn(
        r'\s*<!-- Developer Desk Gear \(Amazon Associates\) -->.*?(?=\s*<!-- Supply4u Studio Ecosystem Cross-Promotion Bar -->)',
        "",
        html,
        flags=re.S,
    )
    html, ads = re.subn(r'\s*<section class="da-web-ad".*?</section>', "", html, flags=re.S)
    if (gear, ads) != (1, 1):
        raise SystemExit("Website layout changed: check the affiliate and ad sections before packaging the extension")

    # 2. Convert root-relative local assets to extension-relative paths (stripping cache-busting ?v=...)
    html = re.sub(r'href="/style\.css(?:\?[^"]*)?"', 'href="style.css"', html)
    html = re.sub(r'href="/icon\.svg"', 'href="icon.svg"', html)
    html = re.sub(r'href="/icon-192\.png"', 'href="icons/icon-128.png"', html)
    html = re.sub(r'src="/qr-code\.js(?:\?[^"]*)?"', 'src="qr-code.js"', html)
    html = re.sub(r'src="/app\.js(?:\?[^"]*)?"', 'src="app.js"', html)
    html = re.sub(r'src="/tools-v2\.js(?:\?[^"]*)?"', 'src="tools-v2.js"', html)
    # extension.js lives only in chrome-extension/ and adapts site links and sharing
    html = re.sub(
        r'<script src="/enhancements\.js(?:\?[^"]*)?" defer></script>',
        '<script src="enhancements.js" defer></script>\n  <script src="extension.js" defer></script>',
        html,
    )

    # 3. Point web-only content pages (/errors/) to https://devarmory.org in a new tab inside extension
    html = html.replace(
        '<a href="/errors/" class="sidebar-footer-link">Error Fixes</a>',
        '<a href="https://devarmory.org/errors/" target="_blank" rel="noopener noreferrer" class="sidebar-footer-link">Error Fixes</a>',
    )
    for slug in ("about", "privacy", "terms"):
        html = html.replace(
            f'<a href="/{slug}/">Read the ',
            f'<a href="https://devarmory.org/{slug}/" target="_blank" rel="noopener noreferrer">Read the ',
        )

    return html


def sync_and_package() -> None:
    os.makedirs(EXT_DIR, exist_ok=True)

    for fname in SHARED_FILES:
        src = os.path.join(PUBLIC_DIR, fname)
        dst = os.path.join(EXT_DIR, fname)
        shutil.copy2(src, dst)

    with open(os.path.join(PUBLIC_DIR, "index.html"), "r", encoding="utf-8") as f:
        public_html = f.read()

    ext_html = build_extension_html(public_html)
    with open(os.path.join(EXT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(ext_html)

    # Package MV3 zip cleanly (excluding macOS .DS_Store files)
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root, _, files in os.walk(EXT_DIR):
            for file in sorted(files):
                if file.startswith("."):
                    continue
                abs_path = os.path.join(root, file)
                rel_path = os.path.relpath(abs_path, EXT_DIR)
                zf.write(abs_path, rel_path)

    print(f"Synced {len(SHARED_FILES)} shared assets + index.html -> {EXT_DIR}")
    print(f"Packaged MV3 archive -> {ZIP_PATH} ({os.path.getsize(ZIP_PATH):,} bytes)")


if __name__ == "__main__":
    sync_and_package()
