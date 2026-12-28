# DevArmory posting: round 2

Two new articles, not repeats of round 1. Most round 1 links go to the homepage. These link straight to the pages Google already shows for these searches.

- Post one, then wait 3 to 4 days before the other.
- Put them on dev.to only. Don't repost round 1 on Reddit or Hacker News; repeat posts get removed.
- Reply to every comment on the first day.
- Tick the AI Disclosure box, since these were written with AI help. Read each one and change anything that doesn't sound like you.

---

## ✅ 1. dev.to: Base64URL (posted 2026-12-22)
**Go to:** https://dev.to/new

| Box on the page | What to put |
|---|---|
| **New post title here…** | `Python's b64decode can return empty bytes instead of an error` |
| **Add up to 4 tags…** | `python`, `javascript`, `webdev`, `security` |
| **Advanced Options** → **Canonical URL** | leave empty (this is a new article, not a copy of a page) |
| **AI Disclosure** | tick it |

**Post content:**
````markdown
*From my site, DevArmory: [Base64 vs Base64URL, side by side](https://devarmory.org/guides/base64-vs-base64url/)*

Try this in Python:

```python
import base64
base64.b64decode("-__-")
# b''
```

No exception, just empty bytes. That string is valid data: the three bytes `fb ff fe`, encoded as Base64**URL** instead of plain Base64.

## Two alphabets
Plain Base64 uses `+` and `/`. Both cause trouble in URLs: `/` splits paths, and `+` is read as a space in query strings. Base64URL swaps them:

| | Base64 | Base64URL |
|---|---|---|
| Character 62 | `+` | `-` |
| Character 63 | `/` | `_` |
| Padding | `=` | usually left off |

By default, Python's `b64decode` throws away characters it doesn't know. All four characters above are unknown to it, so nothing is left. Pass `validate=True` to get an error instead.

JavaScript's `atob("-__-")` at least throws an `InvalidCharacterError`.

## Decoding it properly

**Python** (put the padding back first, or you get `Incorrect padding`):

```python
def b64url_decode(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
```

**Browser JavaScript:**

```js
function b64urlDecode(s) {
  const b64 = s.replace(/-/g, "+").replace(/_/g, "/");
  const padded = b64.padEnd(Math.ceil(b64.length / 4) * 4, "=");
  const bytes = Uint8Array.from(atob(padded), c => c.charCodeAt(0));
  return new TextDecoder().decode(bytes);
}
```

The `TextDecoder` step matters. Without it, names like "José" come out garbled.

**Node:** `Buffer.from(s, "base64url").toString()`

## Where you'll meet it
Mostly in JWTs. All three parts of a signed token are Base64URL without padding, so decoding one with a plain Base64 function works until a token happens to contain `-` or `_`.

And remember that it's encoding, not encryption. Anyone holding the token can read it.

Has the silent `b64decode` behavior ever caught you out?
````

---

## ✅ 1b. Reddit: r/Python
**Go to:** https://www.reddit.com/r/Python/submit (Text post, Markdown editor)

**Title:** `TIL base64.b64decode silently drops characters it doesn't recognize`

**Body:**
````markdown
I expected an error here and got empty bytes:

    >>> import base64
    >>> base64.b64decode("-__-")
    b''

That's a valid Base64URL string (it decodes to `fb ff fe`), but `-` and `_` aren't in the standard alphabet, so b64decode throws them away by default.

A mixed string is worse, because you get real-looking bytes that are wrong:

    >>> base64.b64decode("ab-_cd")
    b'i\xb7\x1d'

Two fixes:

- `base64.b64decode(s, validate=True)` raises `binascii.Error` instead
- `base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))` for JWT parts and anything else that's URL-safe with the padding stripped

Do you pass `validate=True` by default, or has this bitten you too?

Side-by-side of the two alphabets, on my own site: https://devarmory.org/guides/base64-vs-base64url/
````

---

## ☐ 2. dev.to: 410 vs 404
**Go to:** https://dev.to/new

| Box on the page | What to put |
|---|---|
| **New post title here…** | `You deleted a page. Should it return 404, 410 or 301?` |
| **Add up to 4 tags…** | `webdev`, `http`, `seo`, `api` |
| **Advanced Options** → **Canonical URL** | leave empty |
| **AI Disclosure** | tick it |

**Post content:**
````markdown
*From my site, DevArmory: [410 Gone and the other common 4xx codes](https://devarmory.org/http-status-codes/4xx-common-client-errors/#410-gone)*

Here's the short version:

| What happened | Send |
|---|---|
| The page moved, or has a close replacement | **301** |
| You removed it on purpose and it isn't coming back | **410 Gone** |
| You don't know, or it never existed | **404 Not Found** |

## 404 and 410 say different things
**404** means "I can't find this." It doesn't say whether that's permanent.
**410** means "this was here, it's gone, and that's likely permanent."

For a person reading the page, there's no difference. For software there can be: an API client that gets a 410 has a good reason to delete its saved link and stop asking.

## Does 410 help with Google?
Not much. Google treats both as "this page doesn't exist" and drops the page from its index either way. Don't rebuild your routing for it.

## Three mistakes to avoid
1. **Redirecting every dead page to the homepage.** Visitors get lost, and Google can treat it as a soft 404 anyway. Redirect only when there's a real replacement.
2. **Showing "not found" with a 200 status.** This is the classic soft 404. Single-page apps do it a lot.
3. **Sending 410 for something temporary.** Clients may never come back. If it's coming back, use 404, or 503 for an outage.

## In nginx

```nginx
location = /old-page   { return 410; }
location = /moved-page { return 301 /new-page; }
```

## In Express

```js
app.get("/old-page", (req, res) => res.status(410).send("This page was removed."));
```

Check what you're really sending with `curl -I https://example.com/old-page`.

Do you use 410 anywhere, or is it 404 for everything?
````
