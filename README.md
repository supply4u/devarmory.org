# ⚔️ DevArmory — The Developer's Everyday Utility Armory

> **Target Domain:** [devarmory.org](https://devarmory.org)  
> **100% Client-Side • Privacy-First • Offline-Ready • Ad-Monetized Developer Suite**

---

## 💡 What DevArmory Solves

Developers and IT engineers constantly need fast 10-second utilities (JSON formatters, Visual Code Diff, cURL to code, SQL formatters, Markdown preview, Color contrast checkers, Epoch converters, JWT decoders, Cron builders, Mock data). Currently, they Google each one individually, landing on sketchy, ad-cluttered websites that violate company data privacy.

**DevArmory combines all essential daily tools into one fast, dark-mode armory:**
* **100% Client-Side:** Code never leaves the browser. Safe for confidential company data and enterprise environments.
* **Instant PWA / Desktop App:** Installable directly to Mac Dock or Windows Taskbar in 1 click.
* **Raycast-Style Command Palette (`⌘K`):** Jump between any tool in under 1 second.
* **Pinned Favorites:** Star your top 3 tools to pin them permanently to the top of your sidebar.
* **Keyboard Shortcuts Guide (`?`):** Instant cheat sheet for power-user productivity.
* **Offline Ready:** Built with Service Workers to work anywhere, even without Wi-Fi.

---

## 🛠️ The 15 Armory Tools

### Code & Formatters
1. **JSON Formatter & Validator:** Prettify, minify, validate syntax, and 1-click copy.
2. **Visual Code & Text Diff:** Side-by-side line comparison with additions (`+` green) and deletions (`-` red).
3. **cURL to Code Converter:** Converts cURL into JavaScript (`fetch`), Python (`requests`), Go (`net/http`), and Node.js (`axios`).
4. **SQL Formatter & Beautifier:** Capitalizes keywords, indents clauses (`SELECT`, `JOIN`, `WHERE`, `GROUP BY`), minifies.
5. **Markdown Studio & Table Builder:** Split-screen editor with live HTML rendering and 1-click markdown table builder.
6. **Base64 & URL Encoder / Decoder:** Clean, instant bidirectional encoding and decoding.

### Data & Design
7. **Mock Data Generator:** Generates realistic JSON dummy datasets for Users, Products, and Orders with custom counts.
8. **Color & Contrast Studio:** HEX $\leftrightarrow$ RGB $\leftrightarrow$ HSL with official WCAG 2.1 accessibility pass/fail score checkers.
9. **Unix Epoch Timestamp:** Live ticking second-by-second epoch clock, human date to timestamp conversions.
10. **Cron Expression Explainer:** Translates cron syntax to English and calculates the next 5 execution times.

### Security & Network
11. **JWT Inspector:** Decodes headers and claims, verifies expiration status.
12. **UUID & Hash Generator:** Generates UUID v4 and SHA-256 / SHA-1 hashes via native Web Crypto.
13. **QR Code & Wi-Fi Sharing:** Generates QR codes for URLs, text, or formatted Wi-Fi network credentials with SVG download.

### DevOps & Cheats
14. **RegEx Sandbox:** Live regex pattern tester with capture groups, match highlighting, and match counter.
15. **Git Command Cheat Sheet:** Searchable reference for everyday Git rescue commands.

---

## 💰 How DevArmory Makes Money With Ads

Tech advertisers (AWS, Google Cloud, DigitalOcean, Datadog, Supabase, JetBrains) pay **\$15 to \$45+ CPMs** (per 1,000 views).

### The Ad Strategy:
1. **Long Screen Time:** Developers keep DevArmory pinned as a browser tab on their second monitor all day long.
2. **Auto-Refreshing Display Ads:** Banner units (e.g. 728x90 Leaderboard and 300x250 Sidebar units) refresh every 45–60 seconds, generating 50–100+ ad impressions per daily active user.
3. **Plugging in Real Ads:**
   - **Google AdSense:** Paste your `adsbygoogle` snippet directly into `index.html` inside `#topAdBanner`.
   - **Carbon Ads / EthicalAds:** Ideal for developer audiences with privacy-friendly, non-intrusive tech sponsorships.

---

## 🚀 Running DevArmory Locally

DevArmory requires **zero npm or pip dependencies**. It runs directly on Python 3:

```bash
cd /Users/jarrod/.gemini/antigravity/scratch/devarmory
python3 server.py 8766
```

Then open your browser to:
👉 **`http://localhost:8766`**

---

## 🌐 Deploying to `devarmory.org` ($0 Hosting)

Because DevArmory is 100% client-side HTML, CSS, and JS, you can deploy it for **free with custom domain support** to:
* **Cloudflare Pages** (Fastest global CDN, $0/month)
* **Vercel** (`vercel deploy`)
* **Netlify** (drag-and-drop the `public` folder)
* **GitHub Pages**
