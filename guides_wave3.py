"""Wave 3 comparison guides (Dec 12, 2026).

Search Console showed /guides/git-merge-vs-rebase/ jumping to position 2-5 within three days
of going live, so these add more "X vs Y" guides on high-volume developer questions.
Each guide has three parts, wired in by wave2_pages.py, seo_enrich.py and boost_pages.py:
  GUIDES3 - the base page tuple (slug, tool panel, preset, title, summary, recommendation)
  TABLES3 - the side-by-side comparison table
  BOOST3  - search-matched title/meta, a short answer at the top, examples and FAQs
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


GUIDES3 = [
    ("git-fetch-vs-pull", "git", {"tool": "git"}, "Git Fetch vs Git Pull",
     "git fetch downloads new commits from the remote without touching your files. git pull runs git fetch and then merges (or rebases) those commits into your current branch.",
     "Run git fetch when you want to look before you change anything; use git pull --rebase to update a local branch you haven't shared."),
    ("git-revert-vs-reset", "git", {"tool": "git"}, "Git Revert vs Git Reset",
     "git revert adds a new commit that undoes an earlier one, so history is kept. git reset moves the branch pointer back, removing commits from the branch.",
     "Use git revert for anything already pushed to a shared branch; use git reset only for local commits nobody else has."),
    ("git-switch-vs-checkout", "git", {"tool": "git"}, "Git Switch vs Git Checkout",
     "git switch only changes branches. git checkout changes branches and also restores files, which made it easy to misuse; Git 2.23 split it into git switch and git restore.",
     "Use git switch for branches and git restore for files; git checkout still works and is fine in older scripts."),
    ("git-stash-pop-vs-apply", "git", {"tool": "git"}, "Git Stash Pop vs Git Stash Apply",
     "git stash pop applies the latest stash and deletes it from the stash list. git stash apply applies it and keeps it, so you can apply it again elsewhere.",
     "Use apply when you are not sure the changes will apply cleanly, then git stash drop once you are happy."),
    ("git-squash-vs-rebase-merge", "git", {"tool": "git"}, "Squash and Merge vs Rebase and Merge vs Merge Commit",
     "A merge commit keeps every branch commit plus a merge commit. Squash and merge turns the whole pull request into one commit. Rebase and merge replays each commit on top of main with no merge commit.",
     "Squash small feature PRs with messy commit messages; use a merge commit when individual commits matter or the branch is long-lived."),
    ("sql-union-vs-union-all", "sql", {"tool": "sql"}, "SQL UNION vs UNION ALL",
     "UNION combines two result sets and removes duplicate rows. UNION ALL combines them and keeps every row, which is faster because it skips the duplicate check.",
     "Default to UNION ALL and only use UNION when you actually need duplicates removed."),
    ("sql-delete-vs-truncate-vs-drop", "sql", {"tool": "sql"}, "SQL DELETE vs TRUNCATE vs DROP",
     "DELETE removes chosen rows and can use WHERE. TRUNCATE removes every row but keeps the table. DROP removes the table itself, structure and all.",
     "Use DELETE with a WHERE clause for specific rows, TRUNCATE to empty a table fast, and DROP only when the table should no longer exist."),
    ("http-put-vs-post", "curl", {"tool": "curl", "curlLang": "fetch"}, "HTTP PUT vs POST",
     "POST asks the server to create something or run an action, and the server usually picks the new URL. PUT sends the complete resource to a URL you choose, creating or replacing it.",
     "Use POST /items to create with a server-generated ID and PUT /items/42 to replace item 42 in full; PUT is idempotent, POST is not."),
    ("access-token-vs-refresh-token", "jwt", {"tool": "jwt"}, "Access Token vs Refresh Token",
     "An access token is short-lived and sent with every API request. A refresh token is long-lived, sent only to the auth server, and used to get a new access token.",
     "Keep access tokens to minutes, store refresh tokens in HttpOnly Secure cookies, and rotate refresh tokens on every use."),
    ("typescript-any-vs-unknown", "ts", {"tool": "ts", "tsMode": "interface"}, "TypeScript any vs unknown",
     "any turns type checking off, so you can do anything with the value. unknown accepts any value but makes you check its type before you use it.",
     "Use unknown for JSON, API responses and catch errors, then narrow it with typeof checks or a Zod schema; avoid any."),
]


TABLES3 = {
    "git-fetch-vs-pull": (["", "git fetch", "git pull"], [
        ["Downloads remote commits", "Yes", "Yes"],
        ["Changes your working files", "No", "Yes"],
        ["Updates your current branch", "No", "Yes (merge or rebase)"],
        ["Can cause conflicts", "Never", "Yes"],
        ["Safe to run any time", "Yes", "Commit or stash first"],
    ]),
    "git-revert-vs-reset": (["", "git revert", "git reset"], [
        ["How it undoes", "Adds a new opposite commit", "Moves the branch back"],
        ["History", "Kept", "Commits removed from the branch"],
        ["Safe after pushing", "Yes", "No (needs a force push)"],
        ["Undo the undo", "Revert the revert", "git reflog"],
    ]),
    "git-switch-vs-checkout": (["", "git switch", "git checkout"], [
        ["Change branch", "git switch main", "git checkout main"],
        ["Create and change branch", "git switch -c feature", "git checkout -b feature"],
        ["Restore a file", "No (use git restore)", "git checkout -- file"],
        ["Available since", "Git 2.23 (2019)", "Always"],
    ]),
    "git-stash-pop-vs-apply": (["", "git stash pop", "git stash apply"], [
        ["Applies the changes", "Yes", "Yes"],
        ["Removes the stash", "Yes, if it applied cleanly", "No"],
        ["On a conflict", "Stash is kept", "Stash is kept"],
        ["Apply to several branches", "No", "Yes"],
    ]),
    "git-squash-vs-rebase-merge": (["", "Merge commit", "Squash and merge", "Rebase and merge"], [
        ["Commits added to main", "All, plus a merge commit", "One", "All, rewritten"],
        ["History shape", "Branchy", "Linear", "Linear"],
        ["Keeps individual commits", "Yes", "No", "Yes"],
        ["Easy to revert whole PR", "Yes (revert -m 1)", "Yes (one commit)", "Harder (many commits)"],
    ]),
    "sql-union-vs-union-all": (["", "UNION", "UNION ALL"], [
        ["Duplicate rows", "Removed", "Kept"],
        ["Speed", "Slower (sort or hash)", "Faster"],
        ["Row count", "Can be fewer", "Sum of both queries"],
        ["Column rules", "Same count and compatible types", "Same count and compatible types"],
    ]),
    "sql-delete-vs-truncate-vs-drop": (["", "DELETE", "TRUNCATE", "DROP"], [
        ["Removes", "Chosen rows", "All rows", "The whole table"],
        ["WHERE clause", "Yes", "No", "No"],
        ["Table structure", "Kept", "Kept", "Gone"],
        ["Speed on big tables", "Slow (row by row)", "Fast", "Fast"],
        ["Fires row triggers", "Yes", "No", "No"],
        ["Resets auto-increment", "No", "Usually yes", "n/a"],
    ]),
    "http-put-vs-post": (["", "POST", "PUT"], [
        ["Typical use", "Create, or run an action", "Create or replace at a known URL"],
        ["URL", "Collection (/items)", "Exact resource (/items/42)"],
        ["Idempotent", "No", "Yes"],
        ["Body", "New data or command", "The full resource"],
        ["Usual success code", "201 Created", "200 OK or 204 No Content (201 if new)"],
    ]),
    "access-token-vs-refresh-token": (["", "Access token", "Refresh token"], [
        ["Sent to", "Your API, every request", "The auth server only"],
        ["Lifetime", "Minutes (5–60)", "Days or weeks"],
        ["Format", "Often a JWT", "Usually an opaque random string"],
        ["Where to store (web)", "Memory", "HttpOnly Secure cookie"],
        ["If stolen", "Works until it expires", "Revoke it and rotate"],
    ]),
    "typescript-any-vs-unknown": (["", "any", "unknown"], [
        ["Accepts any value", "Yes", "Yes"],
        ["Type checking", "Turned off", "On"],
        ["Call methods on it", "Allowed", "Only after narrowing"],
        ["Assign to string, number…", "Allowed", "Only after narrowing"],
        ["Best for", "Quick migration from JS", "JSON, API data, catch errors"],
    ]),
}


BOOST3 = {
    "guides/git-fetch-vs-pull": dict(
        title="Git Fetch vs Git Pull: Differences, Examples & When to Use Each | DevArmory",
        meta="git fetch vs git pull: fetch downloads remote commits without changing your files; pull fetches and then merges or rebases into your branch. Commands, examples and FAQs.",
        top=answer("<code>git fetch</code> downloads new commits from the remote and updates <code>origin/main</code>, but leaves your branch and files alone. <code>git pull</code> is <code>git fetch</code> followed by <code>git merge</code> (or <code>git rebase</code>), so it changes your current branch. Fetch to look; pull to update."),
        extra="".join([
            "<h3>What each command changes</h3>",
            code("""
git fetch origin
# updates origin/main (your view of the remote)
# your local main and your files are untouched

git pull origin main
# = git fetch origin + git merge origin/main
# your local main now includes the new commits
"""),
            "<h3>Look before you pull</h3>",
            code("""
git fetch origin
git log --oneline main..origin/main   # commits you don't have yet
git diff main origin/main             # what they change
git merge origin/main                 # or: git rebase origin/main
"""),
            "<h3>Useful settings</h3>",
            code("""
# make git pull rebase instead of creating merge commits
git config --global pull.rebase true

# refuse to pull if it can't fast-forward
git config --global pull.ff only

# remove local references to branches deleted on the remote
git fetch --prune
"""),
            faqs([
                ("Is git fetch safe?", "Yes. It only downloads data and updates remote-tracking branches like origin/main. It never changes your working files or your local branches."),
                ("Why does git pull create a merge commit?", "Because by default pull merges. If you and the remote both have new commits, Git joins them with a merge commit. Use git pull --rebase or set pull.rebase true to avoid it."),
                ("What does git pull --rebase do?", "It fetches, then replays your local commits on top of the remote branch instead of merging, which keeps history linear."),
                ("How do I fetch every remote branch?", "git fetch --all downloads from every remote. Add --prune to clean up branches that were deleted on the remote."),
            ]),
        ]),
    ),
    "guides/git-revert-vs-reset": dict(
        title="Git Revert vs Git Reset: How to Undo a Commit Safely | DevArmory",
        meta="git revert vs git reset: revert adds a new commit that undoes an old one and is safe after pushing; reset moves the branch back and rewrites history. Examples for every case.",
        top=answer("<code>git revert &lt;hash&gt;</code> creates a new commit that undoes an earlier commit, so history stays intact and it is safe on shared branches. <code>git reset</code> moves your branch back to an earlier commit, removing the later ones from the branch. Pushed already? Revert. Still local? Reset is fine."),
        extra="".join([
            "<h3>Undo the last commit</h3>",
            table(["Goal", "Command"], [
                ["Undo a pushed commit, keep history", "<code>git revert HEAD</code>"],
                ["Undo a local commit, keep the changes staged", "<code>git reset --soft HEAD~1</code>"],
                ["Undo a local commit, keep the changes unstaged", "<code>git reset HEAD~1</code>"],
                ["Undo a local commit and throw the changes away", "<code>git reset --hard HEAD~1</code>"],
                ["Undo a pushed merge commit", "<code>git revert -m 1 &lt;merge-hash&gt;</code>"],
            ]),
            "<h3>Revert several commits</h3>",
            code("""
# revert a range, one revert commit per original commit
git revert OLDEST_HASH^..NEWEST_HASH

# or stage all the reverts and make a single commit
git revert --no-commit OLDEST_HASH^..NEWEST_HASH
git commit -m "Revert feature X"
"""),
            "<h3>Recover from a bad reset</h3>",
            code("""
git reflog                 # find the commit you were on before the reset
git reset --hard abc1234   # go back to it
"""),
            faqs([
                ("Does git revert delete the commit?", "No. The original commit stays in history and a new commit is added that applies the opposite changes."),
                ("Can I undo a git revert?", "Yes. Revert the revert commit: git revert <hash-of-the-revert>."),
                ("Why is git reset dangerous after pushing?", "Reset removes commits from your branch. If others already pulled them, you must force-push and they end up with diverged history."),
                ("What happens to uncommitted changes with reset --hard?", "They are deleted and are not in the reflog. Commit or stash anything you want to keep before running it."),
            ]),
        ]),
    ),
    "guides/git-switch-vs-checkout": dict(
        title="Git Switch vs Git Checkout: What's the Difference? | DevArmory",
        meta="git switch vs git checkout: switch only changes branches, checkout also restores files. Equivalent commands, git restore, detached HEAD and when to use each.",
        top=answer("<code>git switch</code> does one job: change branches. <code>git checkout</code> changes branches <em>and</em> restores files, so one typo could overwrite your work. Since Git 2.23 the two jobs are split into <code>git switch</code> (branches) and <code>git restore</code> (files). Both old and new commands still work."),
        extra="".join([
            "<h3>Old command, new command</h3>",
            table(["Task", "git checkout", "New way"], [
                ["Change branch", "<code>git checkout main</code>", "<code>git switch main</code>"],
                ["Create a branch and change to it", "<code>git checkout -b feat</code>", "<code>git switch -c feat</code>"],
                ["Go back to the previous branch", "<code>git checkout -</code>", "<code>git switch -</code>"],
                ["Discard changes to a file", "<code>git checkout -- app.js</code>", "<code>git restore app.js</code>"],
                ["Unstage a file", "<code>git reset app.js</code>", "<code>git restore --staged app.js</code>"],
                ["Look at an old commit", "<code>git checkout abc123</code>", "<code>git switch --detach abc123</code>"],
            ]),
            "<h3>Track a remote branch</h3>",
            code("""
git fetch
git switch feature-login        # creates a local branch tracking origin/feature-login
"""),
            faqs([
                ("Is git checkout deprecated?", "No. It still works and is not going away. git switch and git restore are simply clearer, safer alternatives."),
                ("Why did git switch say 'a branch is expected'?", "You gave it a commit hash or tag. Use git switch --detach <hash> to look at an old commit."),
                ("Which Git version has git switch?", "Git 2.23 and later (released August 2019). Check yours with git --version."),
            ]),
        ]),
    ),
    "guides/git-stash-pop-vs-apply": dict(
        title="Git Stash Pop vs Apply: Differences and Examples | DevArmory",
        meta="git stash pop vs git stash apply: pop applies the stash and deletes it, apply keeps it. How to list, apply a specific stash, handle conflicts and recover a dropped stash.",
        top=answer("<code>git stash pop</code> applies your most recent stash and removes it from the list. <code>git stash apply</code> applies it and keeps it, so you can reuse it or retry. If pop hits a conflict, Git keeps the stash anyway."),
        extra="".join([
            "<h3>Everyday stash commands</h3>",
            code("""
git stash                      # save tracked changes and clean the working tree
git stash -u                   # include untracked files too
git stash push -m "wip login"  # save with a message
git stash list                 # stash@{0}, stash@{1}, ...
git stash show -p stash@{1}    # see what a stash contains
git stash apply stash@{1}      # apply a specific stash, keep it
git stash pop                  # apply the latest stash, then drop it
git stash drop stash@{1}       # delete one stash
"""),
            "<h3>When the stash won't apply cleanly</h3>",
            "<p>Resolve the conflicts as you would for a merge, then <code>git add</code> the files. The stash is still in the list; drop it yourself with <code>git stash drop</code> once you are done.</p>",
            "<h3>Recover a dropped stash</h3>",
            code("""
git fsck --no-reflog | grep "dangling commit"
git stash apply <hash>
"""),
            faqs([
                ("Does git stash save untracked files?", "Not by default. Use git stash -u to include untracked files, or -a to include ignored files as well."),
                ("Can I stash just one file?", "Yes: git stash push path/to/file."),
                ("How do I turn a stash into a branch?", "git stash branch new-branch creates a branch from the commit you were on, applies the stash there and drops it if it applied cleanly."),
            ]),
        ]),
    ),
    "guides/git-squash-vs-rebase-merge": dict(
        title="Squash and Merge vs Rebase and Merge vs Merge Commit (GitHub) | DevArmory",
        meta="GitHub's three merge buttons compared: create a merge commit, squash and merge, rebase and merge. What lands on main, history shape, reverting, and which to choose.",
        top=answer("<strong>Merge commit</strong> keeps every commit from the pull request and adds a merge commit. <strong>Squash and merge</strong> combines the whole pull request into a single commit on main. <strong>Rebase and merge</strong> re-applies each commit on top of main with no merge commit. Squash is the most popular choice for small feature PRs."),
        extra="".join([
            "<h3>What main looks like afterwards</h3>",
            code("""
Branch commits:  D "wip"  E "fix typo"  F "add tests"

Merge commit:     ...C---------M        (D, E, F kept, plus merge commit M)
                      \\       /
                       D--E--F

Squash and merge: ...C---S              (S = D+E+F as one commit)

Rebase and merge: ...C---D'--E'--F'     (copies of D, E, F, new hashes)
"""),
            "<h3>The same thing on the command line</h3>",
            code("""
# merge commit
git switch main && git merge --no-ff feature

# squash and merge
git switch main && git merge --squash feature && git commit

# rebase and merge
git switch feature && git rebase main
git switch main && git merge --ff-only feature
"""),
            faqs([
                ("Which merge method should my team use?", "Squash for small PRs where only the end result matters; merge commits for long-lived branches or when each commit is meaningful; rebase and merge when you want linear history and clean individual commits."),
                ("Why does my branch look unmerged after a squash?", "Squash creates a brand new commit, so Git doesn't see your branch commits on main. Delete the branch after merging instead of reusing it."),
                ("Can I restrict which buttons appear on GitHub?", "Yes. In the repository settings under Pull Requests, untick the merge methods you don't want to allow."),
            ]),
        ]),
    ),
    "guides/sql-union-vs-union-all": dict(
        title="SQL UNION vs UNION ALL: Differences, Performance & Examples | DevArmory",
        meta="UNION vs UNION ALL in SQL: UNION removes duplicate rows, UNION ALL keeps them and is faster. Examples, rules for columns, ORDER BY placement and common mistakes.",
        top=answer("<code>UNION</code> stacks two query results and removes duplicate rows. <code>UNION ALL</code> stacks them and keeps everything. Because removing duplicates needs a sort or hash step, <code>UNION ALL</code> is faster; use it unless you really need duplicates gone."),
        extra="".join([
            "<h3>Example</h3>",
            code("""
-- customers in both lists appear once
SELECT email FROM newsletter
UNION
SELECT email FROM customers;

-- every row from both lists, duplicates included
SELECT email FROM newsletter
UNION ALL
SELECT email FROM customers;
"""),
            "<h3>Rules both follow</h3>",
            "<ul><li>Each SELECT needs the same number of columns, in the same order, with compatible types.</li><li>Column names come from the first SELECT.</li><li><code>ORDER BY</code> goes once, at the very end, and sorts the combined result.</li></ul>",
            code("""
SELECT id, name, 'user' AS kind FROM users
UNION ALL
SELECT id, name, 'team' AS kind FROM teams
ORDER BY name;
"""),
            faqs([
                ("Is UNION ALL always faster?", "In practice, yes. UNION has to compare rows to remove duplicates, which costs time and memory on large results."),
                ("Does UNION remove duplicates within a single query too?", "Yes. UNION removes all duplicate rows from the combined result, including duplicates that came from the same SELECT."),
                ("UNION vs JOIN?", "UNION stacks rows from two queries on top of each other. JOIN puts columns from two tables side by side based on a matching key."),
            ]),
        ]),
    ),
    "guides/sql-delete-vs-truncate-vs-drop": dict(
        title="SQL DELETE vs TRUNCATE vs DROP: Differences Explained | DevArmory",
        meta="DELETE vs TRUNCATE vs DROP: DELETE removes chosen rows, TRUNCATE empties the table, DROP removes the table. Speed, rollback, triggers, auto-increment and examples.",
        top=answer("<code>DELETE FROM t WHERE ...</code> removes the rows you choose. <code>TRUNCATE TABLE t</code> removes every row in one fast operation but keeps the table. <code>DROP TABLE t</code> deletes the table itself, with its columns, indexes and data."),
        extra="".join([
            "<h3>Examples</h3>",
            code("""
DELETE FROM orders WHERE created_at < '2025-01-01';   -- chosen rows
TRUNCATE TABLE session_cache;                          -- every row, table kept
DROP TABLE IF EXISTS temp_import;                      -- the table is gone
"""),
            "<h3>Can I undo it?</h3>",
            table(["Database", "DELETE", "TRUNCATE", "DROP"], [
                ["PostgreSQL", "Yes, inside a transaction", "Yes, inside a transaction", "Yes, inside a transaction"],
                ["MySQL (InnoDB)", "Yes, inside a transaction", "No (implicit commit)", "No (implicit commit)"],
                ["SQL Server", "Yes, inside a transaction", "Yes, inside a transaction", "Yes, inside a transaction"],
                ["Oracle", "Yes, until COMMIT", "No", "Recycle bin (FLASHBACK)"],
            ]),
            "<p>Always run a <code>SELECT COUNT(*)</code> with the same <code>WHERE</code> clause before a big <code>DELETE</code>.</p>",
            faqs([
                ("Why is TRUNCATE faster than DELETE?", "DELETE removes rows one at a time and logs each one. TRUNCATE deallocates the table's data pages in one step."),
                ("Can I TRUNCATE a table with foreign keys pointing to it?", "Usually not. MySQL and SQL Server refuse; PostgreSQL needs TRUNCATE ... CASCADE, which also empties the referencing tables."),
                ("Does DELETE free disk space?", "Not immediately. The space is reused by the table; run VACUUM (PostgreSQL) or OPTIMIZE TABLE (MySQL) to reclaim it."),
            ]),
        ]),
    ),
    "guides/http-put-vs-post": dict(
        title="PUT vs POST: Differences, Idempotency & REST Examples | DevArmory",
        meta="HTTP PUT vs POST: POST creates a resource at a server-chosen URL or runs an action; PUT creates or replaces a resource at a URL you choose and is idempotent. REST examples and status codes.",
        top=answer("Use <strong>POST</strong> to create something when the server picks its ID (<code>POST /users</code>), or to trigger an action. Use <strong>PUT</strong> to create or fully replace a resource at a URL you already know (<code>PUT /users/42</code>). Sending the same PUT twice gives the same result; sending the same POST twice can create two records."),
        extra="".join([
            "<h3>REST examples</h3>",
            code("""
# create - server assigns the id
POST /api/users
{"name": "Ada", "email": "ada@example.com"}
-> 201 Created
-> Location: /api/users/42

# replace user 42 completely
PUT /api/users/42
{"name": "Ada Lovelace", "email": "ada@example.com"}
-> 200 OK (or 204 No Content)

# change one field only - that's PATCH, not PUT
PATCH /api/users/42
{"name": "Ada Lovelace"}
"""),
            "<h3>The same requests with fetch</h3>",
            code("""
await fetch('/api/users', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: 'Ada' })
});

await fetch('/api/users/42', {
  method: 'PUT',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ name: 'Ada Lovelace', email: 'ada@example.com' })
});
"""),
            faqs([
                ("What does idempotent mean?", "Repeating the request has the same effect as sending it once. PUT, DELETE and GET are idempotent; POST is not."),
                ("Does PUT remove fields I leave out?", "It should. PUT replaces the whole resource, so missing fields are reset or removed. Use PATCH to change only some fields."),
                ("Can PUT create a resource?", "Yes. If nothing exists at that URL, the server may create it and return 201 Created."),
                ("Why do some APIs use POST for everything?", "It's simpler for clients and proxies, but you lose the retry safety that idempotent PUT gives you."),
            ]),
        ]),
    ),
    "guides/access-token-vs-refresh-token": dict(
        title="Access Token vs Refresh Token: How They Work Together | DevArmory",
        meta="Access token vs refresh token explained: short-lived access tokens call your API, long-lived refresh tokens get new access tokens. Lifetimes, storage, rotation and the refresh flow.",
        top=answer("An <strong>access token</strong> is short-lived (minutes) and goes with every API request, usually as <code>Authorization: Bearer ...</code>. A <strong>refresh token</strong> is long-lived (days or weeks), goes only to the auth server, and is swapped for a new access token when the old one expires. Short access tokens limit the damage if one leaks."),
        extra="".join([
            "<h3>The refresh flow</h3>",
            code("""
1. Log in            -> auth server returns access_token (15 min) + refresh_token (30 days)
2. Call the API      -> Authorization: Bearer <access_token>
3. API returns 401   -> access token expired
4. POST /oauth/token
   grant_type=refresh_token&refresh_token=<refresh_token>
                     -> new access_token (+ a new refresh_token if rotation is on)
5. Retry the API call
"""),
            "<h3>Where to keep them in a web app</h3>",
            table(["Token", "Recommended", "Avoid"], [
                ["Access token", "In memory (a JS variable)", "localStorage (readable by any XSS)"],
                ["Refresh token", "HttpOnly, Secure, SameSite cookie", "localStorage or a readable cookie"],
            ]),
            "<h3>Refresh token rotation</h3>",
            "<p>With rotation, each refresh returns a new refresh token and invalidates the old one. If an old token is used again, the auth server knows it was stolen and can revoke the whole session.</p>",
            faqs([
                ("Why not just use a long-lived access token?", "Access tokens are usually checked without calling the auth server, so they can't be revoked quickly. Keeping them short limits how long a stolen one works."),
                ("Is a refresh token a JWT?", "It can be, but it's usually an opaque random string stored on the auth server so it can be revoked."),
                ("How long should tokens last?", "Common choices are 5–15 minutes for access tokens and 7–30 days for refresh tokens, with rotation."),
                ("Can I decode my access token?", "If it's a JWT, yes. Paste it into the JWT decoder to read its claims and exp time; decoding does not verify the signature."),
            ]),
        ]),
    ),
    "guides/typescript-any-vs-unknown": dict(
        title="TypeScript any vs unknown: Differences and When to Use Each | DevArmory",
        meta="TypeScript any vs unknown: any switches type checking off, unknown forces you to narrow the type first. Examples with JSON.parse, catch errors, type guards and Zod.",
        top=answer("Both accept any value. With <code>any</code>, TypeScript stops checking, so mistakes slip through. With <code>unknown</code>, TypeScript makes you check the type (with <code>typeof</code>, <code>instanceof</code>, a type guard or a schema) before you can use it. Prefer <code>unknown</code>."),
        extra="".join([
            "<h3>The difference in one example</h3>",
            code("""
const a: any = JSON.parse(input);
a.user.name.toUpperCase();      // compiles, crashes at runtime if user is missing

const u: unknown = JSON.parse(input);
u.user;                          // error: 'u' is of type 'unknown'

if (typeof u === 'object' && u !== null && 'user' in u) {
  // now TypeScript lets you use it
}
"""),
            "<h3>Narrowing unknown with Zod</h3>",
            code("""
import { z } from 'zod';

const User = z.object({ name: z.string(), age: z.number() });

const data: unknown = await res.json();
const user = User.parse(data);   // throws if the shape is wrong
user.name.toUpperCase();         // fully typed
"""),
            "<h3>Catch clause errors</h3>",
            code("""
try {
  run();
} catch (err) {                  // err is unknown with useUnknownInCatchVariables (on in strict)
  if (err instanceof Error) console.error(err.message);
}
"""),
            faqs([
                ("When is any acceptable?", "While migrating JavaScript to TypeScript, or for a truly untyped third-party value you'll replace soon. Turn on noImplicitAny so it never appears by accident."),
                ("unknown vs never?", "unknown is the type every value fits into. never is the type no value fits into, used for code that can't be reached."),
                ("unknown vs object?", "object only accepts non-primitive values. unknown also accepts strings, numbers, null and undefined."),
            ]),
        ]),
    ),
}

assert set(TABLES3) == {g[0] for g in GUIDES3}
assert set(BOOST3) == {f"guides/{g[0]}" for g in GUIDES3}
