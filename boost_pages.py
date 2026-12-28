"""Hand-written upgrades for the DevArmory pages Google already shows (Dec 2026).

Search Console (Sep-Dec 2026) showed these pages getting impressions at positions 9-90
for queries like "git rebase vs merge", "401 vs 403", "307 redirect", "422 http code",
"http 202", "http 201", "put vs patch", "left join vs inner join" and "rfc 1918".
Each entry gives a search-matched title and meta description, a short answer at the top,
and deeper sections + FAQs appended to the existing generated content.
"""

import html as html_lib


def code(s):
    return f'<pre class="seo-code">{html_lib.escape(s.strip(chr(10)))}</pre>'


def table(head, rows):
    th = "".join(f"<th>{h}</th>" for h in head)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="seo-table-wrap"><table class="seo-table"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'


def faqs(items):
    inner = "".join(f'<div class="faq-item"><h4>{html_lib.escape(q)}</h4><p>{html_lib.escape(a)}</p></div>' for q, a in items)
    return f'<h3>More questions</h3><div class="faq-grid">{inner}</div>'


def answer(text):
    return (
        '<div style="border-left:4px solid var(--accent-cyan);background:rgba(56,189,248,0.07);'
        'padding:14px 18px;border-radius:8px;margin:6px 0 18px;">'
        f'<p style="margin:0;"><strong>Short answer:</strong> {text}</p></div>'
    )


BOOST = {
    # ------------------------------------------------------------------ git
    "guides/git-merge-vs-rebase": dict(
        title="Git Rebase vs Merge: Differences, Examples & When to Use Each | DevArmory",
        meta="Git rebase vs merge explained with diagrams and commands. Merge keeps history with a merge commit; rebase rewrites your commits into a straight line. When to use each, and how to undo.",
        top=answer("both bring changes from one branch into another. <code>git merge main</code> adds a merge commit and keeps both histories as they happened. <code>git rebase main</code> moves your commits on top of main, rewriting them into a straight line. Rebase your own unpushed branches to tidy them; merge anything other people already use."),
        extra="".join([
            "<h3>What each command does to history</h3>",
            code("""
Before:
      A---B---C   main
           \\
            D---E   feature

git switch feature && git merge main
      A---B---C   main
           \\   \\
            D---E---M   feature      (M = merge commit, D and E unchanged)

git switch feature && git rebase main
      A---B---C   main
               \\
                D'---E'   feature    (D' and E' are new commits with new hashes)
"""),
            "<h3>The golden rule</h3>",
            "<p>Never rebase commits that someone else has already pulled. Rebasing creates new commits, so anyone who built on the old ones gets duplicated history and confusing conflicts. Rebasing your local feature branch before you open a pull request is fine.</p>",
            "<h3>Everyday commands</h3>",
            code("""
# update your feature branch with the latest main, keeping history linear
git fetch origin
git rebase origin/main

# make every git pull rebase instead of merge
git config --global pull.rebase true

# squash or reword your last 3 commits before pushing
git rebase -i HEAD~3

# only merge if it can fast-forward (no merge commit)
git merge --ff-only feature
"""),
            "<h3>Undoing a merge or a rebase</h3>",
            table(["Situation", "Command"], [
                ["Rebase in progress, want out", "<code>git rebase --abort</code>"],
                ["Merge in progress, want out", "<code>git merge --abort</code>"],
                ["Finished a rebase or merge, not pushed yet", "<code>git reset --hard ORIG_HEAD</code>"],
                ["Lost commits after a rebase", "<code>git reflog</code>, then <code>git reset --hard &lt;hash&gt;</code>"],
                ["Merge already pushed to a shared branch", "<code>git revert -m 1 &lt;merge-hash&gt;</code>"],
            ]),
            "<h3>Merge, rebase and squash on GitHub</h3>",
            table(["Button", "What lands on main"], [
                ["Create a merge commit", "All branch commits plus a merge commit"],
                ["Squash and merge", "One new commit containing all changes"],
                ["Rebase and merge", "Each branch commit re-applied on top of main, no merge commit"],
            ]),
            faqs([
                ("Is rebase better than merge?", "Neither is better. Rebase gives a cleaner, linear history; merge is safer and records exactly what happened. Many teams rebase locally and merge (or squash) into main."),
                ("Does rebase lose commits?", "No, but it replaces them with new copies. The old commits stay in git reflog for about 90 days, so a bad rebase can be undone."),
                ("Why do I resolve the same conflict several times during a rebase?", "Rebase re-applies commits one at a time, so a conflict can come back for each commit. Merge resolves it once. git rerere can remember your resolutions."),
                ("What is a fast-forward merge?", "If main has no new commits, Git just moves the main pointer forward to your branch. No merge commit is created and history stays linear."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ 401 vs 403
    "guides/http-401-vs-403": dict(
        title="401 vs 403: Unauthorized vs Forbidden, With Examples | DevArmory",
        meta="401 vs 403 explained: 401 Unauthorized means not logged in or bad token; 403 Forbidden means logged in but not allowed. Decision table, WWW-Authenticate, and common API mistakes.",
        top=answer("<strong>401 Unauthorized</strong> means \"I don't know who you are\": no credentials, or an expired or invalid token. <strong>403 Forbidden</strong> means \"I know who you are, and you still can't do this\". Logging in again fixes a 401; it does not fix a 403."),
        extra="".join([
            "<h3>Decision table</h3>",
            table(["Situation", "Status"], [
                ["No token, session or API key", "401"],
                ["Expired, revoked or badly signed token", "401"],
                ["Valid token, but the role or scope is missing", "403"],
                ["Blocked by policy for everyone (IP allow-list, feature disabled)", "403"],
                ["Valid token, but the user should not know the resource exists", "404"],
            ]),
            "<h3>What a correct 401 looks like</h3>",
            "<p>The spec says a 401 response must include a <code>WWW-Authenticate</code> header telling the client how to authenticate.</p>",
            code("""
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer error="invalid_token", error_description="The access token expired"
Content-Type: application/json

{"error": "token_expired"}
"""),
            "<h3>Three common mistakes</h3>",
            "<ul><li><strong>403 for an expired token.</strong> The client thinks it is a permissions problem and never refreshes. Expired means 401.</li>"
            "<li><strong>401 for a missing role.</strong> The client refreshes the token, retries, gets 401 again, and loops.</li>"
            "<li><strong>Leaking that a resource exists.</strong> For another tenant's data, many APIs return 404 instead of 403. GitHub does this for private repositories.</li></ul>",
            "<h3>In code (Express)</h3>",
            code("""
function requireRole(role) {
  return (req, res, next) => {
    if (!req.user) return res.status(401).set('WWW-Authenticate', 'Bearer').json({ error: 'unauthenticated' });
    if (!req.user.roles.includes(role)) return res.status(403).json({ error: 'forbidden' });
    next();
  };
}
"""),
            faqs([
                ("Why is 401 called Unauthorized if it means unauthenticated?", "It is a historical naming mistake in the HTTP spec. In practice 401 is about authentication (who you are) and 403 about authorization (what you may do)."),
                ("Should a wrong password return 401 or 403?", "401 (or 400 on a login form endpoint). The user is not authenticated yet."),
                ("Can a 403 page have a login link?", "Only if logging in as a different user could help. Otherwise explain that the account lacks access."),
                ("What is 407?", "407 Proxy Authentication Required is the proxy version of 401: the proxy, not the server, needs credentials."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ GET vs POST
    "guides/http-get-vs-post": dict(
        title="GET vs POST: Differences, Caching, Security & When to Use | DevArmory",
        meta="GET vs POST explained: GET reads data through the URL and can be cached; POST sends a request body to create or change data. Comparison table, URL length limits, security and examples.",
        top=answer("use <strong>GET</strong> to read data: parameters go in the URL, it is safe to repeat, and responses can be cached and bookmarked. Use <strong>POST</strong> to create or change something: data goes in the request body, and repeating it may create duplicates."),
        extra="".join([
            "<h3>Side by side</h3>",
            table(["", "GET", "POST"], [
                ["Purpose", "Read / fetch", "Create / submit / trigger an action"],
                ["Where data goes", "URL query string", "Request body"],
                ["Safe (no side effects)", "Yes", "No"],
                ["Idempotent (repeatable)", "Yes", "No"],
                ["Cacheable", "Yes, by default", "Rarely"],
                ["Bookmarkable / shareable", "Yes", "No"],
                ["Visible in logs and history", "Yes, full URL", "Body usually not logged"],
                ["Size limit", "URL length (keep under ~2,000 characters)", "Large bodies allowed (server limit)"],
            ]),
            "<h3>Examples</h3>",
            code("""
# GET: read a filtered list
curl "https://api.example.com/orders?status=open&page=2"

# POST: create an order
curl -X POST https://api.example.com/orders \\
  -H "Content-Type: application/json" \\
  -d '{"product_id": 42, "qty": 1}'
"""),
            "<h3>Security notes</h3>",
            "<ul><li>Never put passwords, tokens or personal data in a GET query string: URLs end up in server logs, browser history and Referer headers.</li>"
            "<li>POST is not encrypted by itself. Only HTTPS protects the body.</li>"
            "<li>Endpoints that change data must not accept GET, or a link or image tag could trigger them (CSRF).</li></ul>",
            faqs([
                ("Can a GET request have a body?", "The spec gives a GET body no meaning, and many servers, proxies and libraries drop it. Use query parameters, or POST for complex searches."),
                ("Is POST more secure than GET?", "Only slightly: the data is not in the URL, so it does not leak into logs or history. Both are readable without HTTPS."),
                ("Why does the browser ask to resend data when I refresh?", "Refreshing repeats the POST. Use the Post/Redirect/Get pattern: after a POST, redirect (303) to a GET page."),
                ("What about PUT and PATCH?", "They update existing resources. See our PUT vs PATCH guide."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ PUT vs PATCH
    "guides/http-put-vs-patch": dict(
        title="PUT vs PATCH: Differences With JSON Examples | DevArmory",
        meta="PUT vs PATCH in REST APIs: PUT replaces the whole resource and is idempotent; PATCH changes only the fields you send. JSON examples, Merge Patch vs JSON Patch, and which status codes to return.",
        top=answer("<strong>PUT</strong> replaces the whole resource with what you send, so missing fields are cleared, and sending it twice gives the same result. <strong>PATCH</strong> changes only the fields you send. Use PATCH for partial updates like changing one field."),
        extra="".join([
            "<h3>The same update both ways</h3>",
            code("""
# Current resource
{"id": 7, "name": "Ada", "email": "ada@example.com", "role": "admin"}

# PUT /users/7 — must send the full object; anything left out is removed
{"name": "Ada Lovelace", "email": "ada@example.com", "role": "admin"}

# PATCH /users/7 — send only what changes
{"name": "Ada Lovelace"}
"""),
            "<h3>Two PATCH formats</h3>",
            table(["Format", "Content-Type", "Body"], [
                ["JSON Merge Patch (RFC 7396)", "<code>application/merge-patch+json</code>", "<code>{\"name\": \"Ada\", \"nickname\": null}</code> (null removes a field)"],
                ["JSON Patch (RFC 6902)", "<code>application/json-patch+json</code>", "<code>[{\"op\": \"replace\", \"path\": \"/name\", \"value\": \"Ada\"}]</code>"],
            ]),
            "<h3>Which status code to return</h3>",
            table(["Result", "PUT", "PATCH"], [
                ["Updated, returning the resource", "200 OK", "200 OK"],
                ["Updated, no body", "204 No Content", "204 No Content"],
                ["Created a new resource at that URL", "201 Created", "Usually not allowed"],
                ["Validation failed", "422 or 400", "422 or 400"],
            ]),
            faqs([
                ("Is PATCH idempotent?", "Not necessarily. Setting a field is repeatable, but an operation like \"add 1 to count\" or appending to a list is not."),
                ("Can PUT create a resource?", "Yes, if the client chooses the URL (PUT /files/report.pdf). Return 201 Created in that case."),
                ("Which should my API use?", "Offer PATCH for normal edits from forms and apps. Use PUT when clients always send the complete object, such as saving a full document."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ SQL joins
    "guides/sql-inner-join-vs-left-join": dict(
        title="LEFT JOIN vs INNER JOIN: Differences With Examples (SQL) | DevArmory",
        meta="LEFT JOIN vs INNER JOIN with example tables and results. INNER JOIN keeps only matching rows; LEFT JOIN keeps every left row and fills gaps with NULL. Plus the WHERE-clause trap.",
        top=answer("<strong>INNER JOIN</strong> returns only rows that have a match in both tables. <strong>LEFT JOIN</strong> returns every row from the left table, with NULLs where the right table has no match. Use LEFT JOIN when the related rows are optional, like users who have no orders yet."),
        extra="".join([
            "<h3>Example tables</h3>",
            table(["users.id", "users.name"], [["1", "Ada"], ["2", "Linus"], ["3", "Grace"]]),
            table(["orders.id", "orders.user_id", "orders.total"], [["10", "1", "25.00"], ["11", "1", "40.00"], ["12", "2", "15.00"]]),
            "<h3>Results</h3>",
            code("""
SELECT u.name, o.total
FROM users u
INNER JOIN orders o ON o.user_id = u.id;
-- Ada 25.00 | Ada 40.00 | Linus 15.00          (Grace is missing: no orders)

SELECT u.name, o.total
FROM users u
LEFT JOIN orders o ON o.user_id = u.id;
-- Ada 25.00 | Ada 40.00 | Linus 15.00 | Grace NULL
"""),
            "<h3>Count rows including zero</h3>",
            code("""
SELECT u.name, COUNT(o.id) AS orders
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
GROUP BY u.name;
-- Ada 2 | Linus 1 | Grace 0     (COUNT(o.id) ignores NULLs)
"""),
            "<h3>The WHERE trap</h3>",
            "<p>A filter on the right table in <code>WHERE</code> removes the NULL rows and silently turns your LEFT JOIN into an INNER JOIN. Put the condition in <code>ON</code> instead.</p>",
            code("""
-- Wrong: Grace disappears
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.total > 20

-- Right: Grace stays, with NULL
LEFT JOIN orders o ON o.user_id = u.id AND o.total > 20
"""),
            "<h3>Find rows with no match</h3>",
            code("""
SELECT u.*
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
WHERE o.id IS NULL;      -- users who never ordered
"""),
            faqs([
                ("Is LEFT JOIN the same as LEFT OUTER JOIN?", "Yes. OUTER is optional; both mean the same thing."),
                ("Is INNER JOIN faster than LEFT JOIN?", "Often slightly, because the optimizer has more freedom and fewer rows come back. Choose by the result you need, then index the join columns."),
                ("What is a RIGHT JOIN?", "The mirror image: keeps every row from the right table. Most people swap the table order and use LEFT JOIN instead."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ RFC 1918
    "guides/private-ipv4-ranges-rfc1918": dict(
        title="RFC 1918 Private IP Ranges (10/8, 172.16/12, 192.168/16) | DevArmory",
        meta="RFC 1918 private IPv4 address ranges: 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16, with sizes and exact start and end addresses, plus CGNAT, link-local, loopback and TEST-NET documentation ranges.",
        top=answer("RFC 1918 reserves three IPv4 blocks for private networks that are never routed on the public internet: <code>10.0.0.0/8</code>, <code>172.16.0.0/12</code> (172.16.0.0 to 172.31.255.255) and <code>192.168.0.0/16</code>."),
        extra="".join([
            "<h3>The three private ranges</h3>",
            table(["Block", "First address", "Last address", "Addresses", "Typical use"], [
                ["10.0.0.0/8", "10.0.0.0", "10.255.255.255", "16,777,216", "Large company networks, cloud VPCs"],
                ["172.16.0.0/12", "172.16.0.0", "172.31.255.255", "1,048,576", "Docker (172.17.0.0/16 default bridge), AWS default VPC (172.31.0.0/16)"],
                ["192.168.0.0/16", "192.168.0.0", "192.168.255.255", "65,536", "Home and small office routers"],
            ]),
            "<h3>Other reserved ranges you will see</h3>",
            table(["Block", "Name", "Defined in"], [
                ["100.64.0.0/10", "Carrier-grade NAT (shared address space)", "RFC 6598"],
                ["169.254.0.0/16", "Link-local (no DHCP; also cloud metadata 169.254.169.254)", "RFC 3927"],
                ["127.0.0.0/8", "Loopback", "RFC 1122"],
                ["192.0.2.0/24", "TEST-NET-1, for documentation", "RFC 5737"],
                ["198.51.100.0/24", "TEST-NET-2, for documentation", "RFC 5737"],
                ["203.0.113.0/24", "TEST-NET-3, for documentation", "RFC 5737"],
            ]),
            "<h3>Check an address in code</h3>",
            code("""
import ipaddress
ipaddress.ip_address("172.20.1.5").is_private     # True
ipaddress.ip_address("172.32.0.1").is_private     # False (outside 172.16/12)
"""),
            faqs([
                ("Is 172.32.x.x private?", "No. The private block stops at 172.31.255.255. 172.32.0.0 and above are public addresses."),
                ("Which range should I use for a new VPC?", "Pick a block that will not overlap your other VPCs, offices or VPN users, for example a /16 from 10.0.0.0/8 per environment."),
                ("Why use 198.51.100.0/24 in docs?", "TEST-NET ranges are reserved so examples never point at a real host. Use them instead of made-up public IPs."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ 201
    "http-status-codes/201-created": dict(
        title="HTTP 201 Created: Meaning, Location Header & Examples | DevArmory",
        meta="HTTP 201 Created means the request succeeded and a new resource was created. When to return 201 vs 200, the Location header, example responses and code for Express, FastAPI and Spring.",
        top=answer("201 Created means the request worked <strong>and created a new resource</strong>, usually in response to POST. The response should include a <code>Location</code> header with the new resource's URL, and often the created object in the body."),
        extra="".join([
            "<h3>Example</h3>",
            code("""
POST /api/users
{"name": "Ada"}

HTTP/1.1 201 Created
Location: /api/users/42
Content-Type: application/json

{"id": 42, "name": "Ada"}
"""),
            "<h3>Returning 201</h3>",
            code("""
// Express
res.status(201).location(`/api/users/${user.id}`).json(user);

# FastAPI
@app.post("/users", status_code=201)
def create_user(user: UserIn): ...

// Spring
return ResponseEntity.created(URI.create("/api/users/" + id)).body(user);
"""),
            table(["Code", "Use when"], [
                ["200 OK", "Request succeeded; nothing new was created (or you return the result of an action)"],
                ["201 Created", "A new resource exists now, at the Location URL"],
                ["202 Accepted", "Creation was queued and will finish later"],
                ["204 No Content", "Succeeded, nothing to return"],
            ]),
            faqs([
                ("Does a 201 need a body?", "No, but returning the created object saves the client a second request."),
                ("Can PUT return 201?", "Yes, when PUT creates the resource at the URL the client chose. If it updated an existing one, return 200 or 204."),
                ("Is it wrong to return 200 after creating?", "It works, but 201 plus Location tells clients and tools exactly what happened and where the new resource is."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ 202
    "http-status-codes/202-accepted": dict(
        title="HTTP 202 Accepted: Meaning, Async Pattern & Examples | DevArmory",
        meta="HTTP 202 Accepted means the server accepted the request but has not finished it. How the async job pattern works with Location and Retry-After, and 200 vs 201 vs 202 vs 204.",
        top=answer("202 Accepted means \"got it, I'll do it later\". The request was valid and queued, but the work is not finished, and it may still fail. Return a link where the client can check the job's status."),
        extra="".join([
            "<h3>The async job pattern</h3>",
            code("""
POST /api/reports            -> 202 Accepted
                                Location: /api/jobs/91
                                Retry-After: 5
                                {"job_id": 91, "status": "queued"}

GET /api/jobs/91             -> 200 OK  {"status": "running"}
GET /api/jobs/91             -> 303 See Other
                                Location: /api/reports/555   (done)
"""),
            "<h3>Returning 202</h3>",
            code("""
// Express
app.post('/api/reports', async (req, res) => {
  const job = await queue.add('report', req.body);
  res.status(202).location(`/api/jobs/${job.id}`).set('Retry-After', '5').json({ job_id: job.id, status: 'queued' });
});

# FastAPI
@app.post("/reports", status_code=202)
def create_report(body: ReportIn, tasks: BackgroundTasks): ...
"""),
            table(["Code", "Meaning"], [
                ["200 OK", "Done, here is the result"],
                ["201 Created", "Done, a new resource was created"],
                ["202 Accepted", "Queued, not done yet"],
                ["204 No Content", "Done, nothing to return"],
            ]),
            "<p>Webhook receivers often return 202 immediately and process the event in the background, so the sender does not time out and retry.</p>",
            faqs([
                ("Is 202 a success?", "It is a 2xx code, so the request was accepted. It does not promise the job will succeed; clients must check the status link."),
                ("Should a 202 response have a body?", "It is optional, but include a job id or status URL so the client can follow up."),
                ("How long should a client wait?", "Use the Retry-After header value, or poll with backoff (for example 1s, 2s, 4s)."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ 301
    "http-status-codes/301-moved-permanently": dict(
        title="301 Moved Permanently: Meaning, SEO & How to Set It Up | DevArmory",
        meta="HTTP 301 Moved Permanently explained: what it means, how it affects SEO, 301 vs 302 vs 307 vs 308, and copy-ready redirects for nginx, Apache .htaccess, Express and Next.js.",
        top=answer("301 tells browsers and search engines that a URL has moved <strong>for good</strong> to the address in the <code>Location</code> header. Browsers cache it, and Google moves the old page's ranking signals to the new URL. Use it for domain moves, HTTP to HTTPS, and changed URLs."),
        extra="".join([
            "<h3>301 vs 302 vs 307 vs 308</h3>",
            table(["Code", "Permanent?", "Keeps POST as POST?", "Typical use"], [
                ["301 Moved Permanently", "Yes", "No (clients may switch to GET)", "Pages and sites that moved"],
                ["302 Found", "No", "No", "Temporary redirects, login flows"],
                ["307 Temporary Redirect", "No", "Yes", "Temporary API redirects"],
                ["308 Permanent Redirect", "Yes", "Yes", "Permanently moved API endpoints"],
            ]),
            "<h3>Setting up a 301</h3>",
            code("""
# nginx: HTTP -> HTTPS and non-www -> www
server { listen 80; server_name example.com www.example.com; return 301 https://www.example.com$request_uri; }

# Apache .htaccess
Redirect 301 /old-page/ https://example.com/new-page/
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]

// Express
app.get('/old-page', (req, res) => res.redirect(301, '/new-page'));

// Next.js next.config.js (permanent: true sends 308, which Google treats like 301)
redirects: async () => [{ source: '/old', destination: '/new', permanent: true }]
"""),
            "<h3>Check a redirect</h3>",
            code("""
curl -I https://example.com/old-page        # shows the 301 and Location
curl -sIL https://example.com/old-page | grep -iE '^(HTTP|location)'   # follow the whole chain
"""),
            "<h3>Common problems</h3>",
            "<ul><li><strong>Cached forever.</strong> Browsers keep 301s, so a mistake sticks. Test with a 302 first, then switch to 301.</li>"
            "<li><strong>Redirect chains.</strong> A → B → C wastes crawl time and slows users. Point A straight at C.</li>"
            "<li><strong>Loops</strong> (ERR_TOO_MANY_REDIRECTS), usually HTTPS rules fighting a proxy or CDN that already handles HTTPS.</li>"
            "<li><strong>POST becomes GET.</strong> For API endpoints use 308 instead.</li></ul>",
            faqs([
                ("Does a 301 pass SEO value?", "Yes. Google treats a 301 as a strong signal that the new URL should replace the old one in search results."),
                ("How long should I keep a 301?", "Google recommends at least a year, and keeping it as long as possible, since old links and bookmarks keep using the old URL."),
                ("How do I undo a cached 301?", "You cannot clear visitors' caches remotely. Redirect the new URL back, or ask users to clear their cache; in Chrome DevTools, tick Disable cache while testing."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ 307
    "http-status-codes/307-temporary-redirect": dict(
        title="307 Temporary Redirect: Meaning, HSTS & FastAPI Redirects | DevArmory",
        meta="HTTP 307 Temporary Redirect explained: a temporary redirect that keeps the method and body. Why Chrome shows \"307 Internal Redirect\" (HSTS), FastAPI's trailing-slash 307, and 307 vs 302 vs 308.",
        top=answer("307 is a temporary redirect that <strong>must keep the same method and body</strong>: a POST stays a POST. If you see <em>307 Internal Redirect</em> in Chrome DevTools, the server did not send it; the browser upgraded HTTP to HTTPS itself because of HSTS."),
        extra="".join([
            "<h3>\"307 Internal Redirect\" in Chrome (HSTS)</h3>",
            "<p>When a site has sent a <code>Strict-Transport-Security</code> header (or is on the HSTS preload list), the browser rewrites every <code>http://</code> request to <code>https://</code> before it leaves your machine. DevTools shows this as a 307 with the response header <code>Non-Authoritative-Reason: HSTS</code>. It is normal and needs no fix; link to https:// directly to avoid it.</p>",
            "<h3>FastAPI and Starlette return 307 for trailing slashes</h3>",
            "<p>If your route is <code>/items/</code> and the client calls <code>/items</code>, FastAPI answers <code>307 Temporary Redirect</code> to the slashed URL. Some clients drop the Authorization header or fail on the redirect. Call the exact path, or turn the behavior off:</p>",
            code("""
app = FastAPI(redirect_slashes=False)        # FastAPI / Starlette
# or define both paths, or always call the URL with the trailing slash
"""),
            "<h3>307 vs 302 vs 308</h3>",
            table(["Code", "Permanent?", "Method and body kept?"], [
                ["302 Found", "No", "Not guaranteed (POST often becomes GET)"],
                ["307 Temporary Redirect", "No", "Yes"],
                ["308 Permanent Redirect", "Yes", "Yes"],
            ]),
            "<h3>Sending a 307</h3>",
            code("""
# nginx
location /api/v1/upload { return 307 https://uploads.example.com$request_uri; }

// Express
res.redirect(307, 'https://uploads.example.com/upload');

# Starlette / FastAPI (307 is RedirectResponse's default status)
return RedirectResponse(url)
"""),
            faqs([
                ("Is 307 bad for SEO?", "No. Google treats it as temporary and keeps the original URL indexed. Use 301 or 308 if the move is permanent."),
                ("Why does curl not follow the 307?", "curl only follows redirects with -L. Add -L (and it will resend the POST body for 307 and 308)."),
                ("How do I remove an HSTS 307 while testing?", "In Chrome open chrome://net-internals/#hsts and delete the domain's policy. Preloaded domains cannot be removed this way."),
            ]),
        ]),
    ),
    # ------------------------------------------------------------------ 422
    "http-status-codes/422-unprocessable-entity": dict(
        title="422 Unprocessable Entity (Content): Meaning & How to Fix It | DevArmory",
        meta="HTTP 422 Unprocessable Entity (now \"Unprocessable Content\") means the JSON was valid but failed validation. How to read FastAPI, Laravel, Rails and GitHub 422 errors and fix them, plus 400 vs 422.",
        top=answer("422 means the server understood the request (valid JSON, right Content-Type) but the data broke its rules: a missing field, a wrong type, an invalid email. Read the response body: it almost always lists which field failed and why."),
        extra="".join([
            "<h3>FastAPI 422: reading the error</h3>",
            "<p>FastAPI and Pydantic return 422 automatically when the request does not match your model. The <code>loc</code> array tells you where the problem is.</p>",
            code("""
{
  "detail": [
    {"type": "missing", "loc": ["body", "email"], "msg": "Field required", "input": {"name": "Ada"}}
  ]
}
"""),
            "<p>Common FastAPI causes:</p>",
            "<ul><li>Sending form data or a query string when the endpoint expects a JSON body (or the reverse). <code>loc</code> starts with <code>\"body\"</code>, <code>\"query\"</code> or <code>\"path\"</code>.</li>"
            "<li>Missing <code>Content-Type: application/json</code>, so the body is not parsed as JSON.</li>"
            "<li>A single plain parameter like <code>def f(name: str)</code> is a <em>query</em> parameter, not a body field. Use a Pydantic model or <code>Body()</code>.</li>"
            "<li>Wrong types: <code>\"42\"</code> vs <code>42</code> in strict mode, or an invalid date format.</li></ul>",
            "<h3>Other frameworks and APIs</h3>",
            table(["Where", "What 422 looks like"], [
                ["Laravel", "<code>{\"message\": \"...\", \"errors\": {\"email\": [\"The email field is required.\"]}}</code>"],
                ["Rails", "<code>render json: record.errors, status: :unprocessable_entity</code>"],
                ["GitHub API", "<code>{\"message\": \"Validation Failed\", \"errors\": [...]}</code>"],
            ]),
            "<h3>400 vs 422</h3>",
            table(["", "400 Bad Request", "422 Unprocessable"], [
                ["Can the body be parsed?", "No (broken JSON, wrong encoding)", "Yes"],
                ["Example", "<code>{\"name\": \"Ada\",}</code>", "<code>{\"age\": -5}</code>"],
                ["Client fix", "Fix the syntax or headers", "Fix the field values"],
            ]),
            faqs([
                ("Is it Unprocessable Entity or Unprocessable Content?", "Both refer to 422. RFC 9110 (2022) renamed it Unprocessable Content and made it a standard HTTP code; it was first defined for WebDAV."),
                ("Should my API use 400 or 422 for validation errors?", "Either is accepted. Many APIs use 422 for field validation and 400 for malformed requests, which gives clients a clearer signal."),
                ("How do I debug a 422 quickly?", "Log the response body, compare each loc or field name to what you sent, and validate your JSON with the JSON formatter."),
            ]),
        ]),
    ),
}


from guides_wave3 import BOOST3
BOOST.update(BOOST3)

# Link the pages Google already ranks to the new wave 3 guides.
_MORE = {
    "guides/git-merge-vs-rebase": [("git fetch vs git pull", "git-fetch-vs-pull"), ("git revert vs git reset", "git-revert-vs-reset"), ("Squash and merge vs rebase and merge", "git-squash-vs-rebase-merge"), ("git switch vs git checkout", "git-switch-vs-checkout"), ("git stash pop vs apply", "git-stash-pop-vs-apply")],
    "guides/http-put-vs-patch": [("PUT vs POST", "http-put-vs-post"), ("Access token vs refresh token", "access-token-vs-refresh-token")],
    "guides/http-get-vs-post": [("PUT vs POST", "http-put-vs-post")],
    "guides/http-401-vs-403": [("Access token vs refresh token", "access-token-vs-refresh-token")],
    "guides/sql-inner-join-vs-left-join": [("UNION vs UNION ALL", "sql-union-vs-union-all"), ("DELETE vs TRUNCATE vs DROP", "sql-delete-vs-truncate-vs-drop")],
}
for _slug, _links in _MORE.items():
    _items = "".join(f'<li><a href="/guides/{g}/">{html_lib.escape(t)}</a></li>' for t, g in _links)
    BOOST[_slug]["extra"] += f"<h3>Related guides</h3><ul>{_items}</ul>"


def apply(pages):
    """Mutate generated page dicts in place. Returns the slugs that were boosted."""
    done = []
    for p in pages:
        b = BOOST.get(p["slug"])
        if not b:
            continue
        p["title"] = b["title"]
        p["meta_desc"] = b["meta"]
        p["article_body"] = b["top"] + p.get("article_body", "") + b["extra"]
        done.append(p["slug"])
    return done
