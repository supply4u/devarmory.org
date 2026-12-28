# DevArmory posting checklist

Go down the list one site at a time. For each site you get: the address to open, then the exact text for each box. Tick a site off once it's posted.

Before you start:
- Post from your own accounts, and post no more than 1–2 sites a day.
- Reply to every comment in the first few hours.
- Never write "no ads" or "no tracking" (the site has AdSense). Say "nothing you paste leaves your browser" instead.

---

## ✅ 1. dev.to — Article 1 (401 vs 403)
**Go to:** https://dev.to/new

| Box on the page | What to put |
|---|---|
| **New post title here…** | `401 vs 403 — the one-line rule (and the 3 places APIs get it wrong)` |
| **Add up to 4 tags…** | type each tag and press Enter: `webdev`, `api`, `http`, `beginners` |
| **Write your post content here…** | click **Copy** on the block below and paste |
| **Advanced Options** (bottom) → **Canonical URL** | `https://devarmory.org/guides/http-401-vs-403/` |
| **AI Disclosure** (bottom) | tick it, since this article was written with AI help (dev.to's rules ask for this) |

Then click **Preview** at the top to check it, and click **Publish**.

**Post content:**
```markdown
**401 Unauthorized** means "I don't know who you are."
**403 Forbidden** means "I know who you are, and the answer is still no."

That's the whole rule. The confusion comes from the name: 401 says *Unauthorized* but really means *unauthenticated*.

## When to send 401
- No credentials at all (missing `Authorization` header, no session cookie)
- Credentials that don't check out: expired JWT, bad signature, revoked API key
- The fix is **retry with (new) credentials**: log in again, refresh the token

A spec-correct 401 includes a `WWW-Authenticate` header telling the client how to authenticate, e.g. `WWW-Authenticate: Bearer`.

## When to send 403
- The user is logged in but lacks the role or scope (`viewer` trying to delete)
- The action is blocked by policy no matter who asks (IP allow-list, feature disabled)
- Logging in again **won't help**, so the client shouldn't loop on refresh

## The 3 common mistakes
1. **Returning 403 for an expired token.** The client thinks it's a permissions problem and never refreshes. Expired = 401.
2. **Returning 401 for "wrong role."** The client refreshes the token, retries, gets 401 again — infinite loop.
3. **Leaking existence.** If a user shouldn't even know a resource exists (another tenant's invoice), many APIs return **404** instead of 403. GitHub does this for private repos.

## Quick decision table

| Situation | Status |
|---|---|
| No token | 401 |
| Expired / invalid token | 401 |
| Valid token, missing scope/role | 403 |
| Valid token, resource hidden from this user | 404 |

I keep a longer write-up with more edge cases here: [401 vs 403 explained](https://devarmory.org/guides/http-401-vs-403/), plus a searchable [HTTP status code reference](https://devarmory.org/http-status-codes/).
```

---

## ✅ 2. AlternativeTo
**Go to:** https://alternativeto.net, sign in, then click **Add application**.

| Box | What to put |
|---|---|
| Name | `DevArmory` |
| Website | `https://devarmory.org` |
| Short description | `27 free developer tools that run entirely in your browser.` |
| Description | see below |
| Platforms | Online / Web, Chrome OS, Self-hosted: **no** |
| License | Free |
| Tags | `developer-tools`, `json`, `privacy-focused`, `offline`, `web-based` |
| Alternative to | `CyberChef`, `DevToys`, `IT-Tools`, `JSON Formatter` |

**Description:**
```text
Free collection of 27 developer tools that run entirely in the browser: JSON formatter and converters (TypeScript, Zod, Go, Pydantic, SQL), YAML/CSV conversion, cURL to code, JWT decoder, cron explainer, chmod and CIDR calculators, regex tester. Nothing you paste is uploaded. Works offline as a PWA.
```

---

## ✅ 3. SaaSHub
**Go to:** https://www.saashub.com/submit

| Box | What to put |
|---|---|
| Product name | `DevArmory` |
| URL | `https://devarmory.org` |
| Tagline | `27 developer tools that never upload what you paste` |
| Description | the same description as AlternativeTo (above) |
| Category | Developer Tools |
| Pricing | Free |

---

## ✖ 4. GitHub — free-for-dev list (SKIP)
Don't submit. Checked 2026-12-22: their rules reject browser-only tools, developer toolbox sites and AI-written submissions.

---

## ✅ 5. dev.to — Article 2 (YAML traps)
**Go to:** https://dev.to/new

| Box on the page | What to put |
|---|---|
| **New post title here…** | `The YAML Norway problem and 4 other ways YAML silently changes your data` |
| **Add up to 4 tags…** | type each tag and press Enter: `yaml`, `devops`, `kubernetes`, `python` |
| **Write your post content here…** | click **Copy** on the block below and paste |
| **Advanced Options** (bottom) → **Canonical URL** | `https://devarmory.org/yaml-to-json/` |
| **AI Disclosure** (bottom) | tick it, since this article was written with AI help (dev.to's rules ask for this) |

Then click **Preview** at the top to check it, and click **Publish**.

**Post content:**
~~~~markdown
YAML looks like it has no types. It has lots of them — and older parsers guess them for you.

Most of these traps come from **YAML 1.1** rules, which PyYAML and plenty of other tools still use. YAML 1.2 parsers (like js-yaml's default schema) are stricter, so the *same file* can mean different things in different tools.

## 1. The Norway problem
```yaml
countries: [GB, FR, NO]
```
A YAML 1.1 parser reads `NO` as boolean `false`. Same for `yes`, `no`, `on`, `off`, `y`, `n`.
**Fix:** quote it — `"NO"`.

## 2. Version numbers that lose a digit
```yaml
version: 1.10
```
That's the float `1.1`. Your release just went backwards.
**Fix:** `version: "1.10"`.

## 3. File modes turning into decimals
```yaml
mode: 0755
```
In YAML 1.1 a leading zero means octal, so you get `493`. Some tools want that, most humans don't expect it.
**Fix:** quote it, or be explicit about what your tool expects.

## 4. Times that become numbers
```yaml
port_map: 22:22
```
YAML 1.1 has base-60 integers, so `22:22` can become `1342`. This one bit Docker Compose users for years.
**Fix:** `"22:22"`.

## 5. Strings that are secretly null
```yaml
middle_name: ~
nickname: null
```
Both are `null`, not the text "~" or "null".

## The habit that prevents all five
Quote anything that's meant to be a string but *looks* like a number, boolean, time or null. And when in doubt, convert the file to JSON and look at what you actually got — JSON has no guessing.

I built a [YAML ↔ JSON converter](https://devarmory.org/yaml-to-json/) that runs entirely in your browser (nothing is uploaded), so it's safe for config files with secrets in them.
~~~~

---

## ✅ 6. Reddit — r/webdev (Saturdays only)
**Go to:** https://www.reddit.com/r/webdev/submit (Saturday only; other days the post gets removed)

**Title:**
```text
[Showoff Saturday] I built 27 dev tools that run entirely in your browser — nothing you paste is uploaded
```
**Body:**
```text
I kept pasting JWTs, API payloads and cURL commands with bearer tokens into random online formatters, then realised many of them send your input to their server.

So I built DevArmory: https://devarmory.org

Everything runs client-side — you can open the Network tab and watch: your input never leaves the page.

What's in it:
- JSON formatter/validator, JSON → TypeScript / Zod / Go / Pydantic / SQL
- YAML ↔ JSON ↔ CSV, side-by-side diff
- cURL → fetch / Axios / Python / Go / Rust / PHP
- JWT decoder, cron explainer, chmod calculator, CIDR calculator, regex tester
- ⌘K command palette, installable as an offline PWA

It's free and ad-supported. I'd genuinely like to know: which tool do you reach for weekly that isn't here?
```
**Flair:** Showoff Saturday

---

## ✅ 7. Reddit — r/SideProject
**Go to:** https://www.reddit.com/r/SideProject/submit

**Title:**
```text
DevArmory: 27 developer tools in one tab, all client-side
```
**Body:**
```text
I kept pasting JWTs, API payloads and cURL commands with bearer tokens into random online formatters, then realised many of them send your input to their server.

So I built DevArmory: https://devarmory.org

Everything runs client-side — open the Network tab and watch: your input never leaves the page.

What's in it:
- JSON formatter/validator, JSON → TypeScript / Zod / Go / Pydantic / SQL
- YAML ↔ JSON ↔ CSV, side-by-side diff
- cURL → fetch / Axios / Python / Go / Rust / PHP
- JWT decoder, cron explainer, chmod calculator, CIDR calculator, regex tester
- ⌘K command palette, installable as an offline PWA

Stack is plain HTML/CSS/JS, no framework, with a statically generated page for each tool. It's free and ad-supported.

Happy to answer anything about building or ranking a tools site — and tell me which tool you'd want added next.
```

---

## ✅ 8. Reddit — r/Python
**Go to:** https://www.reddit.com/r/Python/submit

**Title:**
```text
PSA: requests has no default timeout — a converted curl command can hang forever
```
**Body** (use Reddit's Markdown editor so the code block shows correctly):
~~~~markdown
When you translate a curl command to `requests`, one thing silently disappears: **requests waits forever by default.** No timeout, no error, your worker just hangs.

```python
import requests

resp = requests.post(
    "https://api.example.com/v1/users",
    json={"name": "Ada"},           # sets Content-Type: application/json for you
    headers={"Authorization": "Bearer <token>"},
    timeout=(5, 30),                 # 5s to connect, 30s to read
)
resp.raise_for_status()              # curl -f equivalent; requests won't raise on 4xx/5xx otherwise
```

Other things that get lost in translation:
- `curl -k` → `verify=False` (don't ship this)
- `curl -L` → requests follows redirects by default, but drops the `Authorization` header when the redirect goes to another host
- `-d '{"a":1}'` → use `json=`, not `data=`, or you'll send form data

I wrote up the full curl-flag → requests mapping here if useful: https://devarmory.org/curl-to-python/ (it also converts a pasted command, all in-browser).
~~~~

---

## ✅ 9. Reddit — r/devops
**Go to:** https://www.reddit.com/r/devops/submit

**Title:**
```text
5 ways YAML silently changes your config (the Norway problem and friends)
```
**Body:** copy the post content from step 5 (Article 2) and paste it.

---

## ✅ 10. Reddit — r/node
**Go to:** https://www.reddit.com/r/node/submit

**Title:**
```text
Two fetch() gotchas when you port a curl command: it doesn't fail on 404, and it never times out
```
**Body:**
~~~~markdown
Porting `curl -f` to `fetch` is not a 1:1 swap:

1. **fetch only rejects on network errors.** A 404 or 500 resolves normally, so check `res.ok` yourself.
2. **There's no default timeout.** Use `AbortSignal.timeout()` (Node 17.3+ and modern browsers).

```js
const res = await fetch("https://api.example.com/v1/users", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    Authorization: "Bearer <token>",
  },
  body: JSON.stringify({ name: "Ada" }),
  signal: AbortSignal.timeout(30_000),
});
if (!res.ok) throw new Error(`HTTP ${res.status}`);
const data = await res.json();
```

Also: `body` must be a string — passing a plain object sends `[object Object]`.

Full curl-flag → fetch mapping (and a converter that runs in the browser): https://devarmory.org/curl-to-fetch/
~~~~

---

## ✅ 11. Hacker News — Show HN
**Go to:** https://news.ycombinator.com/submit (best Tue–Thu, 8–10am US Eastern)

| Box | What to put |
|---|---|
| title | `Show HN: DevArmory – 27 browser-only dev tools (JSON→Zod/Go/SQL, cURL→code, JWT)` |
| url | `https://devarmory.org` |
| text | leave empty |

**Then right away, post this as the first comment on your submission:**
```text
Hi HN — I built DevArmory because I didn't like pasting JWTs, API payloads and curl commands with bearer tokens into online tools that process input on their servers.

Every tool runs client-side; you can check the Network tab while using it. It's a static site (plain JS, no framework), installable as an offline PWA, with a ⌘K palette and share links that keep state in the URL hash rather than a database.

Tools: JSON formatter + JSON → TypeScript/Zod/Go/Pydantic/SQL, YAML/JSON/CSV conversion, diff, cURL → fetch/Axios/Python/Go/Rust/PHP, JWT decoder, cron explainer, chmod and CIDR calculators, regex tester, hashes, UUIDs, image compression.

It's free and has ads to cover hosting. Feedback on the converters is especially welcome — edge cases in curl parsing are endless.
```

---

## ✅ 12. Product Hunt
**Go to:** https://www.producthunt.com/posts/new

| Box | What to put |
|---|---|
| Name | `DevArmory` |
| Tagline | `27 developer tools that never upload what you paste` |
| Link | `https://devarmory.org` |
| Topics | Developer Tools, Privacy, Productivity |
| Pricing | Free |
| Description | the same description as AlternativeTo (step 2) |
| Images | 3 screenshots: homepage with ⌘K palette open, cURL → Python, JSON → Zod |

**First comment (post it as the maker on launch day):**
```text
Hi Product Hunt 👋

I made DevArmory because I didn't want to paste JWTs, API payloads and curl commands with bearer tokens into online tools that process them on a server.

All 27 tools run in your browser — JSON to TypeScript/Zod/Go/SQL, cURL to code, JWT decoder, cron, chmod, CIDR, regex and more. It installs as an offline app and has a ⌘K palette to jump between tools.

It's free (ad-supported). What tool should I add next?
```

---

## ✅ 13. X (Twitter)
**Go to:** https://x.com/compose/post

**Post 1:**
```text
Pasting a production JWT into a random online decoder = sending it to someone else's server.

DevArmory runs 27 dev tools entirely in your browser:
• JSON → TypeScript / Zod / Go / SQL
• cURL → fetch / Python / Go / Rust
• JWT, cron, chmod, CIDR, regex

Nothing you paste leaves the page. Free: https://devarmory.org
```
**Post 2 (a few days later):**
```text
YAML 1.1 reads `country: NO` as false.
And `version: 1.10` as 1.1.
And `22:22` as 1342.

Quote your strings. Or paste the file into a YAML→JSON converter and see what you really have:
https://devarmory.org/yaml-to-json/
```

---

## ✅ 14. LinkedIn
**Go to:** https://www.linkedin.com/feed/ and click **Start a post**.

```text
Pasting a production JWT or customer JSON into a random online formatter means sending it to someone else's server.

So I built DevArmory — 27 developer tools that run entirely in your browser:

• JSON → TypeScript, Zod, Go, Pydantic and SQL
• cURL → fetch, Axios, Python, Go, Rust and PHP
• YAML ↔ JSON, side-by-side diff
• JWT decoder, cron explainer, chmod and CIDR calculators, regex tester

Nothing you paste leaves the page, and it works offline.

Free to use: https://devarmory.org

#webdev #developers #programming #privacy
```
You can attach the video that's already in the Website folder: `DevArmory-cURL-to-Python-LinkedIn-More-Converters.mp4`.
