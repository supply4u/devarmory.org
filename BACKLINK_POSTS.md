# DevArmory — Backlink & Launch Posts (Dec 2026)

Ready to paste. Post them from your own accounts. Don't post them all on the same day; spread them over about two weeks.

**Ground rules (these keep posts from being removed):**
- The tool count is **27 tools**. The old kit said 28 or 30+; use 27 everywhere.
- The site shows AdSense ads, so **don't say "no ads" or "no tracking."** The honest claim is "what you paste never leaves your browser."
- Read each subreddit's self-promotion rules before posting. For example, r/webdev only allows project showcases on Showoff Saturday.
- Answer every comment in the first few hours. That matters more than the post itself.

**Suggested order:**

| Day | Where | What |
|---|---|---|
| 1 | dev.to | Article A (401 vs 403) |
| 2 | AlternativeTo, SaaSHub | Directory listings |
| 3 | GitHub | free-for-dev pull request |
| 5 | dev.to | Article B (YAML traps) |
| 6 (Sat) | r/webdev | Showoff Saturday post |
| 7 | r/SideProject | Project post |
| 9 | r/Python | requests tip post |
| 10 | Hacker News | Show HN (Tue–Thu, 8–10am US Eastern) |
| 12 | Product Hunt | Launch |
| any | X / LinkedIn | Short posts |

---

## 1. dev.to articles

dev.to lets you set a **canonical URL**. That credits the original page on DevArmory (no duplicate-content problem) and still counts as a link.

To set it, put the canonical line in the post's front matter at the top, exactly as shown below.

### Article A — 401 vs 403

DevArmory already shows up on Google for "401 vs 403" and "403 unauthorized", but only around position 80–98. A link from dev.to is the kind of signal that moves a page like that up.

```markdown
---
title: 401 vs 403 — the one-line rule (and the 3 places APIs get it wrong)
published: true
tags: webdev, api, http, beginners
canonical_url: https://devarmory.org/guides/http-401-vs-403/
---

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

### Article B — YAML traps

~~~~markdown
---
title: The YAML Norway problem and 4 other ways YAML silently changes your data
published: true
tags: yaml, devops, kubernetes, python
canonical_url: https://devarmory.org/yaml-to-json/
---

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

## 2. Reddit

### r/webdev (Showoff Saturday only)
**Title:** `[Showoff Saturday] I built 27 dev tools that run entirely in your browser — nothing you paste is uploaded`

```markdown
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

### r/SideProject
**Title:** `DevArmory: 27 developer tools in one tab, all client-side`

Use the same body as r/webdev, then add this paragraph at the end:

```markdown
Stack is plain HTML/CSS/JS, no framework, statically generated pages for each tool. Happy to answer anything about building/ranking a tools site.
```

### r/Python (a useful tip first, the link second)
**Title:** `PSA: requests has no default timeout — a converted curl command can hang forever`

~~~~markdown
`curl` has its own defaults, but when you translate a curl command to `requests`, one thing silently disappears: **requests waits forever by default.** No timeout, no error, your worker just hangs.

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

Other subreddits where a topic post (not a launch post) fits:
- **r/devops** and **r/kubernetes:** post the YAML traps article (Article B) as text, with the link at the end.
- **r/node:** use the fetch angle, `fetch doesn't reject on 404`, linking to https://devarmory.org/curl-to-fetch/

---

## 3. Hacker News — Show HN
**Submit:** https://news.ycombinator.com/submit
**Title:** `Show HN: DevArmory – 27 browser-only dev tools (JSON→Zod/Go/SQL, cURL→code, JWT)`
**URL:** `https://devarmory.org`
**First comment (post right after submitting):**
```text
Hi HN — I built DevArmory because I didn't like pasting JWTs, API payloads and curl commands with bearer tokens into online tools that process input on their servers.

Every tool runs client-side; you can check the Network tab while using it. It's a static site (plain JS, no framework), installable as an offline PWA, with a ⌘K palette and share links that keep state in the URL hash rather than a database.

Tools: JSON formatter + JSON → TypeScript/Zod/Go/Pydantic/SQL, YAML/JSON/CSV conversion, diff, cURL → fetch/Axios/Python/Go/Rust/PHP, JWT decoder, cron explainer, chmod and CIDR calculators, regex tester, hashes, UUIDs, image compression.

It's free and has ads to cover hosting. Feedback on the converters is especially welcome — edge cases in curl parsing are endless.
```
*(HN readers check claims. Being upfront about the ads avoids the top comment being "it says private but has AdSense".)*

---

## 4. Directories and lists

**AlternativeTo** (https://alternativeto.net): add DevArmory as an alternative to **CyberChef**, **DevToys**, **IT-Tools** and **JSON Formatter**.
- **Description:**
  > Free collection of 27 developer tools that run entirely in the browser: JSON formatter and converters (TypeScript, Zod, Go, Pydantic, SQL), YAML/CSV conversion, cURL to code, JWT decoder, cron explainer, chmod and CIDR calculators, regex tester. Nothing you paste is uploaded. Works offline as a PWA.
- **Tags:** developer-tools, json, privacy-focused, offline, web-based.

**SaaSHub** (https://www.saashub.com/submit): use the same description.

**GitHub `ripienaar/free-for-dev`:** a one-line pull request. The list is grouped by category, so add it under the closest fit, probably "Miscellaneous". Read the repo's contributing rules first.
```markdown
  * [DevArmory](https://devarmory.org) — 27 free developer tools that run fully in the browser (JSON → TS/Zod/Go/SQL, YAML, cURL → code, JWT, cron, regex, CIDR); no input is uploaded.
```
*(The old kit's `awesome-selfhosted` idea is dropped. That list only accepts software you can install on your own server.)*

**Product Hunt:**
- **Tagline (60 characters max):** `27 developer tools that never upload what you paste`
- **Description:** use the AlternativeTo text above.
- **First comment:** a shorter version of the HN comment.
- **Screenshots:** the homepage with the ⌘K palette open, cURL → Python, and JSON → Zod.

---

## 5. X / LinkedIn
```text
Pasting a production JWT into a random online decoder = sending it to someone else's server.

DevArmory runs 27 dev tools entirely in your browser:
• JSON → TypeScript / Zod / Go / SQL
• cURL → fetch / Python / Go / Rust
• JWT, cron, chmod, CIDR, regex

Nothing you paste leaves the page. Free: https://devarmory.org
```

Follow-up post, a tip that links to the site:
```text
YAML 1.1 reads `country: NO` as false.
And `version: 1.10` as 1.1.
And `22:22` as 1342.

Quote your strings. Or paste the file into a YAML→JSON converter and see what you really have:
https://devarmory.org/yaml-to-json/
```
