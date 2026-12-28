"""Error-fix pages for DevArmory (/errors/<slug>/), added Dec 2026.

Each page targets one exact error message developers paste into Google.
Big reference sites rarely have a focused page per message, so a new site can rank.
Every page: what the error means, the real causes, copy-ready fixes, FAQs,
and a link to the DevArmory tool that helps fix it.
"""

import html as html_lib


def _code(s):
    return f'<pre class="seo-code">{html_lib.escape(s.strip(chr(10)))}</pre>'


ERRORS = [
    # ---------------------------------------------------------------- JSON
    dict(
        slug="json-unexpected-token-in-json-at-position-0",
        tool="json", preset={"tool": "json"},
        h1="SyntaxError: Unexpected token < in JSON at position 0",
        title="Unexpected token < in JSON at position 0 — Cause & Fix | DevArmory",
        meta="Fix \"SyntaxError: Unexpected token < in JSON at position 0\". Your fetch got HTML (an error page or index.html) instead of JSON. How to find the real response and fix it.",
        summary="JSON.parse() (or response.json()) was handed HTML, not JSON. The <code>&lt;</code> is the first character of <code>&lt;!DOCTYPE html&gt;</code> or <code>&lt;html&gt;</code>: the server answered with a web page.",
        causes=[
            "The API URL is wrong, so the server or dev server returned its 404 page or your SPA's <code>index.html</code>.",
            "The request hit a login, proxy or CDN error page (401, 403, 502, Cloudflare challenge) that returns HTML.",
            "A relative URL like <code>fetch('api/users')</code> resolved against the current page path instead of the API root.",
            "The dev proxy (Vite, webpack, CRA) is not configured, so <code>/api</code> is served by the front-end server.",
        ],
        fixes=[
            ("Look at what actually came back", "Read the body as text before parsing it. The first lines tell you which page you got.",
             """
const res = await fetch('/api/users');
const text = await res.text();
console.log(res.status, res.headers.get('content-type'));
console.log(text.slice(0, 300));   // <!DOCTYPE html> ... = wrong URL or error page
"""),
            ("Only parse JSON when the server says it is JSON", "Check the status and content type so the real error is shown instead of a parse error.",
             """
const res = await fetch(url);
const type = res.headers.get('content-type') || '';
if (!res.ok || !type.includes('application/json')) {
  throw new Error(`HTTP ${res.status}: ${(await res.text()).slice(0, 200)}`);
}
const data = await res.json();
"""),
            ("Fix the URL or the dev proxy", "Use an absolute path (<code>/api/users</code>) or the full API origin, and point the dev server's proxy at your backend.",
             """
// vite.config.js
export default { server: { proxy: { '/api': 'http://localhost:3000' } } };
"""),
        ],
        faqs=[
            ("Why does it say position 0?", "Position 0 is the very first character. The response did not start with { or [, so it is not JSON at all; it is almost always an HTML page."),
            ("Why does it work in Postman but not in the browser?", "The browser sends cookies and uses relative URLs and dev-server proxies. Postman hits the URL you typed directly, so a wrong relative path or missing proxy only shows up in the browser."),
            ("What does \"Unexpected token u in JSON at position 0\" mean?", "You called JSON.parse(undefined). The value was never set, often a missing localStorage key or an empty variable."),
        ],
        related=[("JSON Formatter & Validator", "/json-formatter/"), ("HTTP Status Codes", "/http-status-codes/")],
    ),
    dict(
        slug="unexpected-end-of-json-input",
        tool="json", preset={"tool": "json"},
        h1="SyntaxError: Unexpected end of JSON input",
        title="Unexpected end of JSON input — Why It Happens & How to Fix It | DevArmory",
        meta="Fix \"SyntaxError: Unexpected end of JSON input\". The string was empty or cut off. Common causes: 204 No Content, empty body, truncated file, and how to handle each.",
        summary="The parser reached the end of the text before the JSON was complete. Most often the string was completely empty: an empty response body, a 204 No Content, or a file that was never written.",
        causes=[
            "Calling <code>response.json()</code> on a <strong>204 No Content</strong> or empty 200 response (common after DELETE or PUT).",
            "<code>JSON.parse('')</code> on an empty localStorage value, empty file or blank environment variable.",
            "A truncated payload: a crashed server, a body cut off by a proxy size limit, or a partially written file.",
            "A missing closing <code>}</code> or <code>]</code> in hand-edited JSON.",
        ],
        fixes=[
            ("Handle empty responses before parsing", None,
             """
const res = await fetch(url, { method: 'DELETE' });
const text = await res.text();
const data = text ? JSON.parse(text) : null;   // 204 / empty body -> null
"""),
            ("Guard stored values", None,
             """
const raw = localStorage.getItem('settings');
const settings = raw ? JSON.parse(raw) : {};
"""),
            ("Find where the JSON stops", "Paste the text into the JSON validator above. It points at the line where the structure ends early, so you can see the missing bracket or the truncated tail."),
        ],
        faqs=[
            ("Is \"Unexpected end of JSON input\" a server or client bug?", "Usually the client is parsing a body that is legitimately empty (204, HEAD, empty 200). Check the network tab: if the response size is 0, handle the empty case on the client."),
            ("How is it different from \"Unexpected token\"?", "\"Unexpected token\" means the text contains something that is not JSON (often HTML). \"Unexpected end\" means the text is valid so far but stops too soon, or is empty."),
            ("Why does Node show it when reading a file?", "The file was empty or still being written when you read it. Check the file size and make sure the writer has finished before parsing."),
        ],
        related=[("JSON Formatter & Validator", "/json-formatter/"), ("HTTP 204 No Content", "/http-status-codes/204-no-content/")],
    ),
    dict(
        slug="python-jsondecodeerror-expecting-value",
        tool="json", preset={"tool": "json"},
        h1="json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)",
        title="JSONDecodeError: Expecting value: line 1 column 1 (char 0) — Fix | DevArmory",
        meta="Fix Python's \"JSONDecodeError: Expecting value: line 1 column 1 (char 0)\". The response or file was empty or HTML. How to check requests responses and files safely.",
        summary="Python's <code>json</code> module found nothing it could parse at the very first character. The input is empty, HTML, or plain text rather than JSON.",
        causes=[
            "<code>response.json()</code> in <code>requests</code> on an empty body, a 204, or an HTML error page (404, 500, rate-limit page).",
            "Reading a file that is empty, or calling <code>json.load(f)</code> twice on the same file handle (the second read starts at the end).",
            "Single quotes or Python literals (<code>{'a': 1}</code>, <code>True</code>, <code>None</code>) that are not valid JSON.",
        ],
        fixes=[
            ("Check the response before decoding", None,
             """
import requests

r = requests.get(url, timeout=10)
print(r.status_code, r.headers.get("Content-Type"))
print(r.text[:300])          # see what you really got
r.raise_for_status()
data = r.json() if r.content else None
"""),
            ("Read files once, and handle empty ones", None,
             """
import json, os

if os.path.getsize(path) == 0:
    data = {}
else:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
"""),
            ("Python dict text is not JSON", "If the text uses single quotes or True/None, it was printed with <code>str(dict)</code>. Produce it with <code>json.dumps()</code> instead, or parse trusted text with <code>ast.literal_eval</code>."),
        ],
        faqs=[
            ("What does char 0 mean?", "The error happened at the first character, so the input is empty or does not start with JSON. Print repr(text[:100]) to see it."),
            ("How do I catch it?", "Catch json.JSONDecodeError (or requests.exceptions.JSONDecodeError in recent requests versions) and log the raw text so you can see what the server sent."),
            ("Why does the API return HTML?", "You probably hit an error page: wrong URL, missing auth header, or a rate limit. Check r.status_code first."),
        ],
        related=[("JSON Formatter & Validator", "/json-formatter/"), ("JSON to Pydantic", "/json-to-pydantic/"), ("cURL to Python", "/curl-to-python/")],
    ),
    dict(
        slug="expecting-property-name-enclosed-in-double-quotes",
        tool="json", preset={"tool": "json"},
        h1="Expecting property name enclosed in double quotes",
        title="Expecting property name enclosed in double quotes — JSON Fix | DevArmory",
        meta="Fix \"JSONDecodeError: Expecting property name enclosed in double quotes\". Caused by single quotes, unquoted keys or trailing commas. Examples and fixes.",
        summary="JSON only allows keys written in double quotes. The parser found a single-quoted key, an unquoted key, or a trailing comma before a closing brace.",
        causes=[
            "Single quotes: <code>{'name': 'Ada'}</code> (Python dict or JavaScript object syntax).",
            "Unquoted keys: <code>{name: \"Ada\"}</code>.",
            "A trailing comma: <code>{\"a\": 1,}</code>. The parser expects another key after the comma.",
            "Comments (<code>//</code> or <code>#</code>) inside a .json file.",
        ],
        fixes=[
            ("Compare broken and valid JSON", None,
             """
{'name': 'Ada', }          <- invalid: single quotes + trailing comma
{name: "Ada"}              <- invalid: unquoted key
{"name": "Ada"}            <- valid JSON
"""),
            ("Generate JSON instead of writing it by hand", None,
             """
import json
text = json.dumps({"name": "Ada", "admin": True})   # -> {"name": "Ada", "admin": true}
"""),
            ("Validate it", "Paste the text into the validator above. It highlights the exact line, and formatting it shows trailing commas and stray quotes immediately."),
        ],
        faqs=[
            ("Are trailing commas allowed in JSON?", "No. JavaScript and Python allow them in code, but strict JSON does not. Remove the last comma before } or ]."),
            ("Can JSON files have comments?", "Not standard JSON. Use JSONC or JSON5 only where the tool explicitly supports it (for example tsconfig.json or VS Code settings)."),
            ("Why does my Python output have single quotes?", "print(dict) shows Python's repr, not JSON. Use json.dumps(obj) to get valid JSON."),
        ],
        related=[("JSON Formatter & Validator", "/json-formatter/"), ("JSON Minifier", "/json-minifier/")],
    ),
    # ---------------------------------------------------------------- HTTP / CORS / nginx
    dict(
        slug="cors-no-access-control-allow-origin-header",
        tool="curl", preset={"tool": "curl", "curlLang": "fetch"},
        h1="No 'Access-Control-Allow-Origin' header is present on the requested resource",
        title="CORS Error: No 'Access-Control-Allow-Origin' Header — How to Fix | DevArmory",
        meta="Fix the CORS error \"No 'Access-Control-Allow-Origin' header is present on the requested resource\". Why the browser blocks it, server fixes for Express, nginx and Flask, and preflight tips.",
        summary="The browser blocked your front end from reading a response from another origin because the server did not say that origin is allowed. CORS is enforced by the browser; it has to be fixed on the server (or with a proxy).",
        causes=[
            "The API never sends <code>Access-Control-Allow-Origin</code> for your site's origin.",
            "The <strong>preflight</strong> <code>OPTIONS</code> request fails (404, 401 or 500), so the real request is never sent.",
            "Using credentials (<code>credentials: 'include'</code>) with <code>Access-Control-Allow-Origin: *</code>, which browsers reject.",
            "The server crashed and returned an error page without CORS headers, so a 500 shows up as a CORS error.",
        ],
        fixes=[
            ("Express / Node", None,
             """
import cors from 'cors';
app.use(cors({ origin: 'https://app.example.com', credentials: true }));
"""),
            ("nginx", None,
             """
location /api/ {
    add_header Access-Control-Allow-Origin "https://app.example.com" always;
    add_header Access-Control-Allow-Methods "GET, POST, PUT, PATCH, DELETE, OPTIONS" always;
    add_header Access-Control-Allow-Headers "Authorization, Content-Type" always;
    if ($request_method = OPTIONS) { return 204; }
    proxy_pass http://backend;
}
"""),
            ("Flask", None,
             """
from flask_cors import CORS
CORS(app, origins=["https://app.example.com"], supports_credentials=True)
"""),
            ("In development, proxy instead", "Route <code>/api</code> through your dev server (Vite or webpack proxy) so the browser sees one origin. Test the server's headers with the cURL tool above: <code>curl -i -X OPTIONS -H \"Origin: https://app.example.com\" https://api.example.com/users</code>."),
        ],
        faqs=[
            ("Why does the request work in curl or Postman?", "CORS is a browser rule. curl and Postman do not enforce it, so they show the response the browser refuses to hand to your JavaScript."),
            ("Does mode: 'no-cors' fix it?", "No. It makes the response opaque: you cannot read the body or status. Fix the server headers instead."),
            ("Can I use Access-Control-Allow-Origin: *?", "Only for public data without cookies or Authorization headers. With credentials you must echo the specific origin and send Access-Control-Allow-Credentials: true."),
        ],
        related=[("cURL to Fetch", "/curl-to-fetch/"), ("HTTP Status Codes", "/http-status-codes/"), ("401 vs 403", "/guides/http-401-vs-403/")],
    ),
    dict(
        slug="nginx-connect-failed-111-connection-refused-upstream",
        tool="httpstatus", preset={"tool": "httpstatus", "httpQuery": "502"},
        h1="connect() failed (111: Connection refused) while connecting to upstream",
        title="nginx connect() failed (111: Connection refused) while connecting to upstream — Fix | DevArmory",
        meta="Fix nginx \"connect() failed (111: Connection refused) while connecting to upstream\" and the 502 Bad Gateway it causes. Check the app is running, the port and the bind address.",
        summary="nginx tried to forward the request to your app (the upstream) and nothing was listening on that address and port. Visitors see <strong>502 Bad Gateway</strong>.",
        causes=[
            "The app (Node, Gunicorn, PHP-FPM, Docker container) is not running or crashed on start.",
            "Port mismatch: <code>proxy_pass http://127.0.0.1:3000</code> but the app listens on 8080.",
            "The app listens on <code>localhost</code> inside a container, so nginx in another container cannot reach it.",
            "IPv6 vs IPv4: <code>localhost</code> resolves to <code>::1</code> but the app only listens on <code>127.0.0.1</code>.",
        ],
        fixes=[
            ("Confirm something is listening", None,
             """
sudo ss -ltnp | grep 3000          # is anything on the port?
curl -i http://127.0.0.1:3000/      # does the app answer directly?
sudo tail -n 50 /var/log/nginx/error.log
"""),
            ("Restart and read the app's own logs", None,
             """
sudo systemctl status myapp
journalctl -u myapp -n 100 --no-pager
docker ps && docker logs <container>
"""),
            ("Match the address exactly", "Use the same host and port in nginx and the app. In Docker Compose, proxy to the service name (<code>http://api:3000</code>) and make the app bind <code>0.0.0.0</code>, not <code>127.0.0.1</code>."),
        ],
        faqs=[
            ("Is this the same as a 502 Bad Gateway?", "Yes. The log line is the reason; 502 is what the browser sees. 504 Gateway Timeout is different: the app is up but too slow."),
            ("What about \"(13: Permission denied) while connecting to upstream\"?", "On SELinux systems nginx is not allowed to make network connections. Run: setsebool -P httpd_can_network_connect 1."),
            ("PHP-FPM version?", "For a unix socket, check that fastcgi_pass points at the socket file that actually exists, for example /run/php/php8.3-fpm.sock, and that php-fpm is running."),
        ],
        related=[("HTTP 502 Bad Gateway", "/http-status-codes/502-bad-gateway/"), ("502 vs 503 vs 504", "/guides/http-502-vs-503-vs-504/")],
    ),
    dict(
        slug="nginx-413-client-intended-to-send-too-large-body",
        tool="httpstatus", preset={"tool": "httpstatus", "httpQuery": "413"},
        h1="client intended to send too large body (413 Request Entity Too Large)",
        title="nginx 413 Request Entity Too Large / client intended to send too large body — Fix | DevArmory",
        meta="Fix nginx \"413 Request Entity Too Large\" and \"client intended to send too large body\". Raise client_max_body_size and matching PHP, Node and ingress limits.",
        summary="The upload or request body is bigger than nginx allows. nginx's default <code>client_max_body_size</code> is only <strong>1 MB</strong>, so file uploads fail with 413 before your app sees them.",
        causes=[
            "Default <code>client_max_body_size 1m</code> in nginx.",
            "Raised in one <code>server</code> block but another block or the Kubernetes ingress still has the low limit.",
            "The app layer has its own limit (PHP <code>upload_max_filesize</code>, Express <code>body-parser</code> limit).",
        ],
        fixes=[
            ("Raise the nginx limit", None,
             """
# in http {}, server {} or location {}
client_max_body_size 50M;

sudo nginx -t && sudo systemctl reload nginx
"""),
            ("Raise the app's limit too", None,
             """
; php.ini
upload_max_filesize = 50M
post_max_size = 50M

// Express
app.use(express.json({ limit: '50mb' }));
"""),
            ("Kubernetes ingress-nginx", None,
             """
metadata:
  annotations:
    nginx.ingress.kubernetes.io/proxy-body-size: "50m"
"""),
        ],
        faqs=[
            ("Where do I see the message?", "In /var/log/nginx/error.log: \"client intended to send too large body: 5242880 bytes\". The browser only sees 413."),
            ("Can I set it to unlimited?", "client_max_body_size 0 disables the check, but keep a sensible limit to protect the server from huge uploads."),
            ("Why does it still fail after raising it?", "Another layer has a limit: a CDN, the ingress controller, PHP or your framework. Check each one."),
        ],
        related=[("HTTP 413 Payload Too Large", "/http-status-codes/413-payload-too-large/"), ("HTTP Status Codes", "/http-status-codes/")],
    ),
    # ---------------------------------------------------------------- Git
    dict(
        slug="git-push-rejected-non-fast-forward",
        tool="git", preset={"tool": "git"},
        h1="! [rejected] main -> main (non-fast-forward) — failed to push some refs",
        title="Git push rejected (non-fast-forward) / failed to push some refs — Fix | DevArmory",
        meta="Fix \"! [rejected] (non-fast-forward)\" and \"error: failed to push some refs\". Your branch is behind the remote. Pull with rebase or merge, then push. When force-push is safe.",
        summary="The remote branch has commits you do not have locally. Git refuses the push because it would throw those commits away. Bring them in first, then push.",
        causes=[
            "Someone else (or you, from another machine or the GitHub web editor) pushed to the branch.",
            "You rebased or amended commits that were already pushed, so your history no longer contains the remote's.",
            "The remote repo was created with a README or license commit you never pulled.",
        ],
        fixes=[
            ("Pull, then push (most cases)", None,
             """
git pull --rebase origin main    # replay your commits on top of the remote
# fix any conflicts, then: git add <files> && git rebase --continue
git push origin main
"""),
            ("Prefer a merge commit instead", None,
             """
git pull origin main             # creates a merge commit if needed
git push origin main
"""),
            ("Only after rewriting your own branch", "If you intentionally rebased a branch nobody else uses, overwrite it safely. <code>--force-with-lease</code> refuses if the remote moved since you last fetched.",
             """
git push --force-with-lease origin my-feature
"""),
        ],
        faqs=[
            ("Should I use git push --force?", "Not on shared branches like main. It deletes other people's commits. Use --force-with-lease, and only on your own branch."),
            ("What does \"Updates were rejected because the tip of your current branch is behind\" mean?", "Same problem: the remote has newer commits. Pull (with rebase or merge) first."),
            ("Rebase or merge when pulling?", "Rebase keeps a straight history; merge records exactly what happened. See our merge vs rebase guide for when each is right."),
        ],
        related=[("Git Merge vs Rebase", "/guides/git-merge-vs-rebase/"), ("Git Cheat Sheet", "/git-cheat-sheet/"), ("git reset --soft vs --hard", "/guides/git-reset-soft-vs-hard/")],
    ),
    dict(
        slug="git-refusing-to-merge-unrelated-histories",
        tool="git", preset={"tool": "git"},
        h1="fatal: refusing to merge unrelated histories",
        title="fatal: refusing to merge unrelated histories — Git Fix | DevArmory",
        meta="Fix Git's \"fatal: refusing to merge unrelated histories\". Happens when the local repo and the remote were started separately. Use --allow-unrelated-histories safely.",
        summary="The two branches have no common commit. Git stops because merging two unrelated projects is usually a mistake, but it is expected when you created a repo locally and the remote was created separately with a README.",
        causes=[
            "You ran <code>git init</code> locally, and created the GitHub repo with a README, license or .gitignore.",
            "You added the wrong remote URL and are pulling a different project.",
            "The repo's history was rewritten or re-created from scratch.",
        ],
        fixes=[
            ("Check the remote is the right repo first", None,
             """
git remote -v
git log --oneline origin/main -5
"""),
            ("Merge the two histories once", None,
             """
git pull origin main --allow-unrelated-histories
# resolve any conflicts (often README.md or .gitignore), then
git commit
git push -u origin main
"""),
            ("Or throw away the remote's starter commit", "If the remote only has a generated README and you want your local history to win, and nobody else uses the repo yet:",
             """
git push --force-with-lease -u origin main
"""),
        ],
        faqs=[
            ("Is --allow-unrelated-histories dangerous?", "No, it just permits the merge. The risk is merging the wrong repo, so confirm the remote URL first."),
            ("Do I need the flag every time?", "No. After the first merge the histories share a commit, and normal pulls work."),
            ("How do I avoid it?", "Create the GitHub repo empty (no README) when you already have a local project, or clone first and then add your files."),
        ],
        related=[("Git Cheat Sheet", "/git-cheat-sheet/"), ("Git Merge vs Rebase", "/guides/git-merge-vs-rebase/")],
    ),
    dict(
        slug="git-local-changes-would-be-overwritten-by-merge",
        tool="git", preset={"tool": "git"},
        h1="error: Your local changes to the following files would be overwritten by merge",
        title="Your local changes would be overwritten by merge / checkout — Git Fix | DevArmory",
        meta="Fix \"error: Your local changes to the following files would be overwritten by merge\" (or checkout). Commit, stash or discard your edits, then pull or switch branches.",
        summary="You have uncommitted edits to files that the pull, merge or checkout also changes. Git stops so it does not destroy your work. Decide what to do with your edits: commit, stash or discard them.",
        causes=[
            "Running <code>git pull</code> with uncommitted edits to files that changed upstream.",
            "Switching branches (<code>git checkout</code> / <code>git switch</code>) when the other branch has different versions of edited files.",
            "Generated files (lock files, build output) that are tracked and get rewritten locally.",
        ],
        fixes=[
            ("Keep your changes: stash, pull, re-apply", None,
             """
git stash push -m "wip"
git pull
git stash pop        # resolve conflicts if any
"""),
            ("Keep them as a commit", None,
             """
git add -A && git commit -m "WIP"
git pull --rebase
"""),
            ("Throw your local edits away", "This permanently discards the uncommitted changes in those files.",
             """
git restore path/to/file        # one file
git reset --hard                # everything uncommitted (careful)
git pull
"""),
        ],
        faqs=[
            ("What about untracked files?", "\"The following untracked working tree files would be overwritten\" means new local files clash with files in the incoming commit. Move them, or use git stash -u to stash untracked files too."),
            ("Is git stash safe?", "Yes. Stashes stay until you pop or drop them; list them with git stash list."),
            ("Why does this keep happening with package-lock.json?", "Your install step rewrites it. Commit lock file changes deliberately, or run npm ci, which does not modify the lock file."),
        ],
        related=[("Git Cheat Sheet", "/git-cheat-sheet/"), ("git reset --soft vs --hard", "/guides/git-reset-soft-vs-hard/")],
    ),
    dict(
        slug="git-detached-head",
        tool="git", preset={"tool": "git"},
        h1="You are in 'detached HEAD' state",
        title="Git 'detached HEAD' state — What It Means & How to Fix It | DevArmory",
        meta="What Git's \"You are in 'detached HEAD' state\" means, how to get back to a branch, and how to save commits you made while detached.",
        summary="HEAD points straight at a commit instead of a branch. You can look around and even commit, but new commits belong to no branch and can be lost when you switch away.",
        causes=[
            "Checking out a commit hash, tag or remote branch directly: <code>git checkout a1b2c3d</code>, <code>git checkout v2.0</code>, <code>git checkout origin/main</code>.",
            "In the middle of a rebase or bisect.",
            "CI systems and submodules often check out a specific commit on purpose.",
        ],
        fixes=[
            ("Just go back to your branch", None,
             """
git switch main          # or: git checkout main
"""),
            ("You made commits while detached: keep them", "Create a branch where you are now, before switching away.",
             """
git switch -c my-fix     # new branch containing the detached commits
"""),
            ("Already switched away and lost them?", "The reflog still has the commits for a while.",
             """
git reflog                 # find the hash of your lost commit
git branch rescued a1b2c3d
"""),
        ],
        faqs=[
            ("Is detached HEAD an error?", "No. It is a normal state for inspecting old commits. It only matters if you commit and then leave without creating a branch."),
            ("How do I check out a remote branch without detaching?", "Use git switch my-branch (Git creates a local tracking branch automatically) instead of git checkout origin/my-branch."),
            ("Why are my submodules always detached?", "The parent repo pins each submodule to an exact commit. Run git switch main inside the submodule if you want to work on it."),
        ],
        related=[("Git Cheat Sheet", "/git-cheat-sheet/"), ("Git Merge vs Rebase", "/guides/git-merge-vs-rebase/")],
    ),
    # ---------------------------------------------------------------- SSH / permissions
    dict(
        slug="ssh-permission-denied-publickey",
        tool="chmod", preset={"tool": "chmod", "chmodOctal": "600"},
        h1="Permission denied (publickey)",
        title="SSH / Git \"Permission denied (publickey)\" — How to Fix | DevArmory",
        meta="Fix \"Permission denied (publickey)\" for SSH and GitHub. Check the key is loaded, added to the server or GitHub, and that ~/.ssh permissions are 700 and 600.",
        summary="The server rejected every key your SSH client offered. Either the right key is not being offered, it is not on the server (or GitHub account), or file permissions make SSH ignore it.",
        causes=[
            "Your public key is not in the server's <code>~/.ssh/authorized_keys</code> or your GitHub/GitLab account.",
            "The key is not loaded in ssh-agent, or SSH tries a different key file.",
            "Wrong username: <code>ssh root@</code> instead of <code>ubuntu@</code> or <code>ec2-user@</code>; for GitHub it must be <code>git@github.com</code>.",
            "Permissions too open on the server: <code>~/.ssh</code> must be 700 and <code>authorized_keys</code> 600, or sshd ignores them.",
        ],
        fixes=[
            ("See which keys are tried", None,
             """
ssh -vT git@github.com          # look for "Offering public key" lines
ssh-add -l                      # keys loaded in the agent
ssh-add ~/.ssh/id_ed25519       # load your key
"""),
            ("Point SSH at the right key", None,
             """
# ~/.ssh/config
Host github.com
  IdentityFile ~/.ssh/id_ed25519
  IdentitiesOnly yes
"""),
            ("Fix permissions on the server", None,
             """
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
chown -R $USER:$USER ~/.ssh
"""),
            ("Install your public key", "Copy <code>~/.ssh/id_ed25519.pub</code> into GitHub (Settings → SSH and GPG keys) or onto the server with <code>ssh-copy-id user@host</code>."),
        ],
        faqs=[
            ("How do I make a new SSH key?", "ssh-keygen -t ed25519 -C \"you@example.com\", then add the .pub file to the server or GitHub."),
            ("Why does it work with HTTPS but not SSH for GitHub?", "HTTPS uses a token; SSH needs your public key on your GitHub account. Run ssh -T git@github.com to test."),
            ("What permissions should my private key have?", "600 (or 400). Check them with the chmod calculator above."),
        ],
        related=[("chmod 600 vs 400", "/guides/chmod-600-vs-400/"), ("chmod Calculator", "/chmod-calculator/")],
    ),
    dict(
        slug="ssh-unprotected-private-key-file",
        tool="chmod", preset={"tool": "chmod", "chmodOctal": "600"},
        h1="WARNING: UNPROTECTED PRIVATE KEY FILE! Permissions 0644 are too open",
        title="UNPROTECTED PRIVATE KEY FILE / Permissions 0644 are too open — Fix | DevArmory",
        meta="Fix SSH \"WARNING: UNPROTECTED PRIVATE KEY FILE! Permissions 0644 for key.pem are too open\". chmod 600 or 400 the key, plus the Windows fix.",
        summary="SSH refuses to use a private key that other users can read. Restrict the file to your user only: <code>chmod 600</code> (or 400).",
        causes=[
            "A downloaded <code>.pem</code> key (AWS, GCP, a hosting panel) saved with default 644 permissions.",
            "Keys copied from another machine, a zip file or a shared drive.",
            "On Windows, the file inherits read access for other users or groups.",
        ],
        fixes=[
            ("macOS / Linux", None,
             """
chmod 600 ~/.ssh/my-key.pem      # or 400 for read-only
ssh -i ~/.ssh/my-key.pem ubuntu@server
"""),
            ("Windows (PowerShell)", None,
             """
icacls .\\my-key.pem /inheritance:r
icacls .\\my-key.pem /grant:r "$($env:USERNAME):(R)"
"""),
            ("Keys on a mounted or WSL drive", "Files on /mnt/c in WSL show as 777 and chmod has no effect. Copy the key into your Linux home (<code>~/.ssh</code>) and chmod it there."),
        ],
        faqs=[
            ("600 or 400?", "Both work. 600 lets you edit the file; 400 is read-only even for you. AWS recommends 400 for downloaded .pem keys."),
            ("What does 0644 mean?", "Owner can read and write, everyone else can read. See it broken down in the chmod calculator above."),
            ("Does the .pub file need 600?", "No. Public keys can be 644. Only the private key must be private."),
        ],
        related=[("chmod 600 vs 400", "/guides/chmod-600-vs-400/"), ("chmod 644 vs 755", "/guides/chmod-644-vs-755/"), ("chmod Calculator", "/chmod-calculator/")],
    ),
    dict(
        slug="bash-permission-denied-running-script",
        tool="chmod", preset={"tool": "chmod", "chmodOctal": "755"},
        h1="bash: ./script.sh: Permission denied",
        title="bash: ./script.sh: Permission denied — How to Fix | DevArmory",
        meta="Fix \"bash: ./script.sh: Permission denied\". Make the script executable with chmod +x, and fix noexec mounts, Docker and CI cases.",
        summary="The file does not have the execute bit, so the shell will not run it directly. Add execute permission (<code>chmod +x</code>) or run it through the interpreter.",
        causes=[
            "New files are created as 644 (no execute bit).",
            "The execute bit was lost when the file was copied, downloaded, unzipped or committed from Windows.",
            "The filesystem is mounted <code>noexec</code> (common for /tmp and some USB or shared drives).",
        ],
        fixes=[
            ("Make it executable", None,
             """
chmod +x script.sh       # same as chmod 755 for most files
./script.sh
"""),
            ("Keep the bit in Git (so CI works)", None,
             """
git update-index --chmod=+x script.sh
git commit -m "Make script executable"
"""),
            ("In a Dockerfile", None,
             """
COPY script.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/script.sh
"""),
            ("noexec mounts", "Run it through the shell instead: <code>bash script.sh</code>, or move it to a normal directory."),
        ],
        faqs=[
            ("Should I use chmod 777?", "No. 755 is enough to run it; 777 lets any user modify your script."),
            ("Why do I get \"bad interpreter: /bin/bash^M\" after fixing permissions?", "The file has Windows line endings. Convert it with dos2unix script.sh or sed -i 's/\\r$//' script.sh."),
            ("Does sudo fix it?", "No. Without the execute bit even root cannot run ./script.sh directly. Fix the permission instead."),
        ],
        related=[("chmod 644 vs 755", "/guides/chmod-644-vs-755/"), ("Why to avoid chmod 777", "/guides/chmod-777-security-risks/"), ("chmod Calculator", "/chmod-calculator/")],
    ),
    # ---------------------------------------------------------------- npm
    dict(
        slug="npm-err-eresolve-unable-to-resolve-dependency-tree",
        tool="json", preset={"tool": "json"},
        h1="npm ERR! code ERESOLVE — unable to resolve dependency tree",
        title="npm ERR! ERESOLVE unable to resolve dependency tree — Fix | DevArmory",
        meta="Fix \"npm ERR! code ERESOLVE unable to resolve dependency tree\". A peer dependency conflict. How to read the error, upgrade the right package, or use --legacy-peer-deps safely.",
        summary="Since npm 7, peer dependencies are installed and enforced. ERESOLVE means two packages need incompatible versions of the same peer (often React, TypeScript, ESLint or Angular).",
        causes=[
            "A library declares <code>peerDependencies: { \"react\": \"^17\" }</code> but your project uses React 18 or 19.",
            "Upgrading one package (for example ESLint or TypeScript) past what a plugin supports.",
            "An old lock file from npm 6 being installed with npm 7+.",
        ],
        fixes=[
            ("Read the two lines that matter", "Find \"Found:\" (what you have) and \"Could not resolve dependency: peer ...\" (what the package wants).",
             """
npm ERR! Found: react@18.3.1
npm ERR! Could not resolve dependency:
npm ERR! peer react@"^17.0.0" from some-lib@2.1.0
"""),
            ("Best fix: upgrade the package that is behind", None,
             """
npm view some-lib peerDependencies     # which versions support your React?
npm install some-lib@latest
"""),
            ("Force a version with overrides (npm 8.3+)", None,
             """
// package.json
"overrides": {
  "some-lib": { "react": "$react" }
}
"""),
            ("Last resort", "Skip peer checks like npm 6 did. The install succeeds, but the conflict is still there and may break at runtime.",
             """
npm install --legacy-peer-deps
"""),
        ],
        faqs=[
            ("--legacy-peer-deps or --force?", "--legacy-peer-deps ignores peer dependencies (npm 6 behavior). --force installs conflicting versions anyway. Prefer fixing versions; use --legacy-peer-deps only when you know the library works."),
            ("How do I make it permanent for a project?", "Add legacy-peer-deps=true to a .npmrc in the project. Remove it once the libraries catch up."),
            ("Does deleting node_modules fix it?", "Not by itself. ERESOLVE is about the versions in package.json; you need to change versions, add overrides, or relax peer checks."),
        ],
        related=[("JSON Formatter (package.json)", "/json-formatter/"), ("JSON Validator", "/json-validator/")],
    ),
    dict(
        slug="npm-err-code-eacces-permission-denied",
        tool="chmod", preset={"tool": "chmod", "chmodOctal": "755"},
        h1="npm ERR! code EACCES — permission denied",
        title="npm ERR! code EACCES permission denied (global install) — Fix | DevArmory",
        meta="Fix \"npm ERR! code EACCES\" and \"permission denied, mkdir /usr/local/lib/node_modules\". Use a Node version manager or a user-owned npm prefix instead of sudo.",
        summary="npm tried to write somewhere your user cannot write, usually the system-wide global folder (<code>/usr/local/lib/node_modules</code>) or a cache folder created earlier with sudo.",
        causes=[
            "<code>npm install -g</code> with Node installed system-wide, so globals go to a root-owned folder.",
            "An earlier <code>sudo npm ...</code> left root-owned files in <code>~/.npm</code> or the project's <code>node_modules</code>.",
        ],
        fixes=[
            ("Best: use a Node version manager", "nvm, fnm or Volta install Node in your home folder, so global installs never need sudo.",
             """
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
nvm install --lts
npm install -g typescript
"""),
            ("Or give npm a user-owned global folder", None,
             """
mkdir -p ~/.npm-global
npm config set prefix ~/.npm-global
echo 'export PATH=~/.npm-global/bin:$PATH' >> ~/.zshrc
"""),
            ("Fix files left by sudo", None,
             """
sudo chown -R $(whoami) ~/.npm
sudo chown -R $(whoami) ./node_modules
"""),
        ],
        faqs=[
            ("Why not just use sudo npm install -g?", "Package install scripts then run as root, and it creates root-owned files that cause more EACCES errors later."),
            ("Should I chmod 777 the npm folder?", "No. Fix ownership with chown, or move globals to your home folder."),
            ("What about EPERM on Windows?", "Close editors or terminals that lock files in node_modules, and avoid running npm inside OneDrive-synced folders."),
        ],
        related=[("chmod Calculator", "/chmod-calculator/"), ("Why to avoid chmod 777", "/guides/chmod-777-security-risks/")],
    ),
    # ---------------------------------------------------------------- YAML
    dict(
        slug="yaml-mapping-values-are-not-allowed-here",
        tool="csv", preset={"tool": "csv", "csvMode": "yaml2json"},
        h1="YAML error: mapping values are not allowed here",
        title="YAML \"mapping values are not allowed here\" — Cause & Fix | DevArmory",
        meta="Fix the YAML error \"mapping values are not allowed here\" in Kubernetes, Docker Compose, GitHub Actions and Ansible. Usually a missing space, bad indentation or an unquoted colon.",
        summary="The parser found a <code>key: value</code> where a mapping cannot start: usually an unquoted colon inside a value, a missing space after a colon, or wrong indentation.",
        causes=[
            "An unquoted value containing <code>: </code>, such as <code>command: echo time: now</code> or a URL with a port in some contexts.",
            "Missing space after the colon: <code>image:nginx</code> on one line, then <code>ports: </code> indented wrongly below.",
            "A child key indented under a scalar value instead of under a mapping.",
        ],
        fixes=[
            ("Quote values that contain colons", None,
             """
# broken
command: echo started: now
# fixed
command: "echo started: now"
"""),
            ("Fix the indentation", None,
             """
# broken: 'ports' is indented under a scalar value
services:
  web:
    image: nginx
      ports:
        - "80:80"
# fixed
services:
  web:
    image: nginx
    ports:
      - "80:80"
"""),
            ("Find the exact line", "Paste the file into the YAML to JSON converter above. If it converts, the structure is valid; the JSON output also shows how each key was nested."),
        ],
        faqs=[
            ("Why does the error point at the wrong line?", "YAML reports the line where parsing failed, which is often one line after the real mistake. Check the line above too."),
            ("Do I need to quote port mappings?", "Yes in Docker Compose: write \"80:80\" in quotes. Unquoted values like 22:22 can be read as base-60 numbers by YAML 1.1 parsers."),
            ("Can tabs cause this?", "Tabs cause a different error (\"found character that cannot start any token\"). YAML indentation must be spaces."),
        ],
        related=[("YAML to JSON", "/yaml-to-json/"), ("JSON vs YAML", "/guides/json-vs-yaml/"), ("YAML vs TOML", "/guides/yaml-vs-toml/")],
    ),
    dict(
        slug="yaml-found-character-that-cannot-start-any-token",
        tool="csv", preset={"tool": "csv", "csvMode": "yaml2json"},
        h1="found character that cannot start any token (YAML)",
        title="YAML \"found character that cannot start any token\" — Fix | DevArmory",
        meta="Fix the YAML error \"found character that cannot start any token\". Caused by tab indentation, or values starting with @, ` or %. How to find and fix them.",
        summary="YAML hit a character it does not allow at that position. The two usual culprits are a <strong>tab</strong> used for indentation, or a value that starts with a reserved character like <code>@</code>, <code>`</code> or <code>%</code>.",
        causes=[
            "Tab characters for indentation (YAML only allows spaces).",
            "A plain value starting with <code>@</code> or <code>`</code>: <code>email: @admin</code>.",
            "Template syntax like <code>{{ var }}</code> or <code>%{var}</code> at the start of an unquoted value.",
        ],
        fixes=[
            ("Replace tabs with spaces", None,
             """
grep -nP '\\t' config.yml          # show lines containing tabs
sed -i 's/\\t/  /g' config.yml      # replace each tab with two spaces
"""),
            ("Quote values with reserved first characters", None,
             """
handle: "@devarmory"
cmd: "`date`"
image: "{{ registry }}/app:latest"
"""),
            ("Set your editor to spaces", "In VS Code, click \"Tab Size\" in the status bar and choose \"Indent Using Spaces\", then \"Convert Indentation to Spaces\"."),
        ],
        faqs=[
            ("Why can't YAML use tabs?", "The YAML spec forbids tabs for indentation because their width is ambiguous."),
            ("Which characters must be quoted at the start of a value?", "Quote values starting with @, `, %, !, &, *, {, [, |, >, #, or a quote character, and any value containing \": \" or \" #\"."),
            ("How do I check the whole file quickly?", "Paste it into the YAML to JSON converter above; it reports the first parse error."),
        ],
        related=[("YAML to JSON", "/yaml-to-json/"), ("JSON to YAML", "/json-to-yaml/"), ("YAML vs TOML", "/guides/yaml-vs-toml/")],
    ),
    # ---------------------------------------------------------------- JWT
    dict(
        slug="jwt-expired-tokenexpirederror",
        tool="jwt", preset={"tool": "jwt"},
        h1="TokenExpiredError: jwt expired",
        title="TokenExpiredError: jwt expired — Why & How to Fix | DevArmory",
        meta="Fix \"TokenExpiredError: jwt expired\" in Node (jsonwebtoken) and other libraries. Read the exp claim, refresh tokens correctly, and handle clock skew.",
        summary="The token's <code>exp</code> claim (a Unix timestamp in seconds) is in the past, so the library rejects it. This is expected behavior; the client needs a new token.",
        causes=[
            "The access token's lifetime ran out and the client did not refresh it.",
            "Clock skew between servers or containers, so a fresh token already looks expired.",
            "<code>exp</code> set in milliseconds instead of seconds, or <code>expiresIn</code> set too short (\"60\" = 60 seconds).",
        ],
        fixes=[
            ("Check the exp claim", "Paste the token into the JWT inspector above. It decodes <code>exp</code> and <code>iat</code> into readable dates locally, without sending the token anywhere."),
            ("Return 401 and refresh on the client", None,
             """
try {
  const payload = jwt.verify(token, publicKey);
} catch (err) {
  if (err.name === 'TokenExpiredError') {
    return res.status(401).json({ error: 'token_expired' });  // client refreshes
  }
  return res.status(401).json({ error: 'invalid_token' });
}
"""),
            ("Allow a little clock skew", None,
             """
jwt.verify(token, key, { clockTolerance: 30 });   // seconds
"""),
        ],
        faqs=[
            ("401 or 403 for an expired token?", "401. The client should get a new token. 403 is for valid tokens that lack permission; see our 401 vs 403 guide."),
            ("Can I just make tokens never expire?", "Avoid it. Use short-lived access tokens (5–15 minutes) plus a refresh token, so stolen tokens stop working quickly."),
            ("Is exp in seconds or milliseconds?", "Seconds since the Unix epoch. Date.now() is milliseconds, so divide by 1000."),
        ],
        related=[("JWT Inspector", "/jwt-inspector/"), ("JWT Decoder", "/jwt-decoder/"), ("401 vs 403", "/guides/http-401-vs-403/"), ("Epoch Converter", "/epoch-converter/")],
    ),
    dict(
        slug="jwt-invalid-signature",
        tool="jwt", preset={"tool": "jwt"},
        h1="JsonWebTokenError: invalid signature",
        title="JsonWebTokenError: invalid signature — JWT Fix | DevArmory",
        meta="Fix \"JsonWebTokenError: invalid signature\" (and \"jwt malformed\"). Wrong secret or key, HS256 vs RS256 mix-up, rotated keys, or a token altered in transit.",
        summary="The token decoded fine, but the signature does not match the key you verified it with. Either the key is wrong, the algorithm is different, or the token was changed.",
        causes=[
            "Verifying with a different secret than the one used to sign (different .env, staging vs production).",
            "Algorithm mix-up: the token is RS256 but you verify with an HS256 secret, or the reverse.",
            "Keys were rotated and the verifier still has the old public key or JWKS.",
            "The token was modified, or extra characters (quotes, <code>Bearer </code>, whitespace) were left on it.",
        ],
        fixes=[
            ("Inspect the header", "Paste the token into the JWT inspector above and check <code>alg</code> and <code>kid</code> in the header. They tell you which algorithm and key the issuer used."),
            ("Strip the Bearer prefix", None,
             """
const token = (req.headers.authorization || '').replace(/^Bearer\\s+/i, '').trim();
"""),
            ("Verify with the matching algorithm and key", None,
             """
// HS256: the same shared secret as the issuer
jwt.verify(token, process.env.JWT_SECRET, { algorithms: ['HS256'] });

// RS256: the issuer's PUBLIC key (PEM) or JWKS
jwt.verify(token, publicKeyPem, { algorithms: ['RS256'] });
"""),
        ],
        faqs=[
            ("What does \"jwt malformed\" mean instead?", "The string is not three Base64URL parts separated by dots. You probably passed undefined, the whole header value, or a quoted string."),
            ("Why pin the algorithms option?", "So an attacker cannot switch alg to a weaker one. Always pass the algorithm you expect."),
            ("HS256 or RS256?", "See our HS256 vs RS256 guide: RS256 lets many services verify without holding the signing secret."),
        ],
        related=[("JWT Inspector", "/jwt-inspector/"), ("JWT HS256 vs RS256", "/guides/jwt-hs256-vs-rs256/"), ("Base64 vs Base64URL", "/guides/base64-vs-base64url/")],
    ),
    # ---------------------------------------------------------------- Cron
    dict(
        slug="cron-job-not-running",
        tool="cron", preset={"tool": "cron", "cronExpr": "*/5 * * * *"},
        h1="Cron job not running? 8 common causes and fixes",
        title="Cron Job Not Running — 8 Common Causes & Fixes (crontab) | DevArmory",
        meta="Crontab job not running? Check the schedule, PATH, % signs, permissions, the cron service and logs. A checklist with copy-ready fixes.",
        summary="Most \"cron is not running my job\" problems are not cron at all: the job runs in a minimal environment with a different PATH, no shell profile and no terminal, so a command that works in your shell fails silently.",
        causes=[
            "The schedule is not what you think (check it in the cron explainer above).",
            "PATH is minimal (<code>/usr/bin:/bin</code>), so <code>node</code>, <code>python3</code> or <code>docker</code> are not found.",
            "Unescaped <code>%</code> in the command: cron turns it into a newline. Write <code>\\%</code>.",
            "Relative paths: the job runs from your home directory, not the script's folder.",
            "The script is not executable, or the crontab line has no trailing newline.",
            "The cron service is stopped, or you edited the wrong user's crontab.",
        ],
        fixes=[
            ("Log the output so you can see the error", None,
             """
*/5 * * * * /home/me/backup.sh >> /home/me/backup.log 2>&1
"""),
            ("Use absolute paths and set PATH", None,
             """
PATH=/usr/local/bin:/usr/bin:/bin
*/5 * * * * cd /home/me/app && /usr/local/bin/node job.js >> /tmp/job.log 2>&1
"""),
            ("Escape percent signs", None,
             """
0 2 * * * tar czf /backups/site-$(date +\\%F).tgz /var/www
"""),
            ("Check cron itself is running", None,
             """
systemctl status cron        # Debian/Ubuntu (crond on RHEL)
grep CRON /var/log/syslog    # or: journalctl -u cron
crontab -l                   # the current user's jobs
"""),
        ],
        faqs=[
            ("Which timezone does cron use?", "The server's system timezone (often UTC on cloud servers), not yours. Check with timedatectl."),
            ("Why does it work when I run it by hand?", "Your shell loads your profile, PATH and environment variables. Cron does not. Use absolute paths and define variables in the script."),
            ("How do I test the schedule?", "Paste the expression into the cron explainer above to see the next run times in plain English."),
        ],
        related=[("Cron Expression Explainer", "/cron-explainer/"), ("Every 5 minutes", "/cron-explainer/every-5-minutes/"), ("chmod 644 vs 755", "/guides/chmod-644-vs-755/")],
    ),
    # ---------------------------------------------------------------- Regex
    dict(
        slug="invalid-regular-expression-nothing-to-repeat",
        tool="regex", preset={"tool": "regex"},
        h1="SyntaxError: Invalid regular expression: Nothing to repeat",
        title="Invalid regular expression: Nothing to repeat — RegEx Fix | DevArmory",
        meta="Fix \"Invalid regular expression: Nothing to repeat\" (JavaScript) and \"nothing to repeat at position\" (Python). Escape *, +, ? and { when you mean them literally.",
        summary="A quantifier (<code>*</code>, <code>+</code>, <code>?</code> or <code>{n}</code>) appears where there is nothing before it to repeat, usually because you meant the literal character and forgot to escape it.",
        causes=[
            "A pattern starting with a quantifier: <code>/*.js/</code> or <code>/+1/</code>.",
            "Building a regex from user input or a filename with special characters: <code>new RegExp('c++')</code>.",
            "A double quantifier: <code>a**</code> or <code>a+*</code>.",
        ],
        fixes=[
            ("Escape the literal character", None,
             """
/\\*\\.js$/        // a literal "*.js"
/\\+1\\d{10}/      // a literal "+" before a phone number
"""),
            ("Escape user input before building a RegExp", None,
             """
const escapeRegExp = s => s.replace(/[.*+?^${}()|[\\]\\\\]/g, '\\\\$&');
const re = new RegExp(escapeRegExp(userText), 'i');
"""),
            ("Python", None,
             """
import re
pattern = re.compile(re.escape(user_text))
"""),
        ],
        faqs=[
            ("Is a glob like *.js a regex?", "No. In regex, * repeats the previous token. The regex for files ending in .js is \\.js$ (or .*\\.js$ for the whole name)."),
            ("Which characters need escaping?", ". * + ? ^ $ { } ( ) | [ ] \\ and / inside a JavaScript regex literal."),
            ("How can I test my pattern?", "Use the regex tester above. It shows the error or the matches live in your browser."),
        ],
        related=[("Regex Tester", "/regex-tester/"), ("Greedy vs Lazy", "/guides/regex-greedy-vs-lazy/")],
    ),
]

from error_pages2 import ERRORS2
ERRORS += ERRORS2


def _render(e):
    causes = "".join(f"<li>{c}</li>" for c in e["causes"])
    fixes = []
    for fx in e["fixes"]:
        heading, text, code = (tuple(fx) + (None,))[:3]
        part = f"<h3>{html_lib.escape(heading)}</h3>"
        if text:
            part += f"<p>{text}</p>"
        if code:
            part += _code(code)
        fixes.append(part)
    faqs = "".join(
        f'<div class="faq-item"><h4>{html_lib.escape(q)}</h4><p>{html_lib.escape(a)}</p></div>' for q, a in e["faqs"]
    )
    return f"""
              <p><strong>What it means:</strong> {e['summary']}</p>
              <h3>Common causes</h3>
              <ul>{causes}</ul>
              {''.join(fixes)}
              <h3>FAQ</h3>
              <div class="faq-grid">{faqs}</div>
              <p style="margin-top:18px;">More fixes: <a href="/errors/">all developer error fixes</a>.</p>
            """


_LABELS = {"json": "JSON", "curl": "HTTP & CORS", "httpstatus": "HTTP & CORS", "git": "Git", "chmod": "SSH, permissions & npm",
           "csv": "YAML", "jwt": "JWT", "cron": "Cron", "regex": "Regex"}


def _group(e):
    return e.get("group") or _LABELS[e["tool"]]


def get_error_pages():
    pages = []
    for idx, e in enumerate(ERRORS):
        others = [(o["h1"][:60] + ("…" if len(o["h1"]) > 60 else ""), f"/errors/{o['slug']}/")
                  for o in ERRORS if o is not e and _group(o) == _group(e)][:4]
        pages.append({
            "id": e["tool"],
            "slug": f"errors/{e['slug']}",
            "priority": "0.8",
            "title": e["title"],
            "meta_desc": e["meta"],
            "h1": e["h1"],
            "parent_name": "Developer Error Fixes",
            "parent_url": "https://devarmory.org/errors/",
            "preset": e["preset"],
            "article_title": "How to fix it",
            "article_body": _render(e),
            "related_title": "Related tools & fixes",
            "related_links": e["related"] + others,
        })

    # Hub page listing every error
    groups = {}
    for e in ERRORS:
        groups.setdefault(_group(e), []).append(e)
    body = ["<p>Exact error messages, what they mean, and copy-ready fixes. Each page links to the DevArmory tool that helps you check the fix, and everything runs in your browser.</p>"]
    for g, items in groups.items():
        lis = "".join(f'<li><a href="/errors/{e["slug"]}/">{html_lib.escape(e["h1"])}</a></li>' for e in items)
        body.append(f"<h3>{g}</h3><ul>{lis}</ul>")
    pages.append({
        "id": "cheatsheets",
        "slug": "errors",
        "priority": "0.8",
        "is_info": True,
        "title": "Developer Error Fixes — JSON, Git, Docker, Python, Node, CORS, SQL | DevArmory",
        "meta_desc": "Fixes for the error messages developers search most: JSON parse errors, CORS, git push rejected, Docker permission denied, ModuleNotFoundError, EADDRINUSE, npm, YAML, JWT and SQL errors.",
        "h1": "Developer Error Fixes",
        "article_title": "Fix common developer errors",
        "article_body": "\n".join(body),
    })
    return pages
