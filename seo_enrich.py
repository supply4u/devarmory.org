"""Extra, page-specific reference content for DevArmory's programmatic pages.

Each function returns an HTML fragment that build_all_seo.py / wave2_pages.py append to
a page's article. Everything here is computed from the page's own data (cron schedule,
chmod mode, CIDR prefix, HTTP code, regex pattern) so that every page carries reference
material that no sibling page repeats.
"""

import html
import ipaddress
import re
from datetime import date, datetime, timedelta

E = html.escape


def table(headers, rows):
    head = "".join(f"<th>{E(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="seo-table-wrap"><table class="seo-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def code(text):
    return f'<pre class="seo-code">{E(text)}</pre>'


def c(text):
    return f"<code>{E(str(text))}</code>"


# ==============================================================================
# CRON
# ==============================================================================
DOW_NAMES = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
DOW_ABBR = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
SYSTEMD_DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def _cron_field(field, lo, hi):
    vals = set()
    for part in field.split(","):
        step = 1
        if "/" in part:
            part, s = part.split("/")
            step = int(s)
        if part == "*":
            a, b = lo, hi
        elif "-" in part:
            a, b = (int(x) for x in part.split("-"))
        else:
            a = b = int(part)
        vals.update(range(a, b + 1, step))
    return vals


def _cron_sets(expr):
    m, h, dom, mon, dow = expr.split()
    return (_cron_field(m, 0, 59), _cron_field(h, 0, 23), _cron_field(dom, 1, 31),
            _cron_field(mon, 1, 12), {d % 7 for d in _cron_field(dow, 0, 7)}, dom, dow)


def _cron_day_matches(d, sets):
    _, _, doms, mons, dows, dom_raw, dow_raw = sets
    if d.month not in mons:
        return False
    cron_dow = (d.weekday() + 1) % 7
    dom_ok = d.day in doms
    dow_ok = cron_dow in dows
    if dom_raw != "*" and dow_raw != "*":
        return dom_ok or dow_ok
    return dom_ok and dow_ok


def cron_runs(expr, start, count):
    sets = _cron_sets(expr)
    mins, hours = sorted(sets[0]), sorted(sets[1])
    out = []
    d = start.date()
    while len(out) < count:
        if _cron_day_matches(d, sets):
            for h in hours:
                for m in mins:
                    t = datetime(d.year, d.month, d.day, h, m)
                    if t >= start:
                        out.append(t)
                        if len(out) == count:
                            return out
        d += timedelta(days=1)
    return out


def cron_runs_in_year(expr, year=2026):
    sets = _cron_sets(expr)
    per_day = len(sets[0]) * len(sets[1])
    days = 0
    d = date(year, 1, 1)
    while d.year == year:
        if _cron_day_matches(d, sets):
            days += 1
        d += timedelta(days=1)
    return days * per_day, days


def _describe_field(raw, unit, names=None):
    if raw == "*":
        return f"every {unit}"
    if raw.startswith("*/"):
        return f"every {raw[2:]} {unit}s"
    if names:
        def nm(v):
            return names[int(v) % len(names)]
        parts = []
        for p in raw.split(","):
            if "-" in p:
                a, b = p.split("-")
                parts.append(f"{nm(a)} through {nm(b)}")
            else:
                parts.append(nm(p))
        return ", ".join(parts)
    return f"{unit} {raw.replace(',', ', ')}"


def _eventbridge(expr):
    m, h, dom, mon, dow = expr.split()

    def step(x):
        return x.replace("*/", "0/")

    if dow == "*":
        eb_dow = "?"
    else:
        def conv(p):
            if "-" in p:
                a, b = p.split("-")
                return f"{DOW_ABBR[int(a) % 7]}-{DOW_ABBR[int(b) % 7]}"
            return DOW_ABBR[int(p) % 7]
        eb_dow = ",".join(conv(p) for p in dow.split(","))
    eb_dom = "?" if dow != "*" and dom == "*" else dom
    return f"cron({step(m)} {step(h)} {eb_dom} {mon} {eb_dow} *)"


def _systemd(expr):
    m, h, dom, mon, dow = expr.split()

    def tf(x, width=2):
        if x == "*":
            return "*"
        if x.startswith("*/"):
            return f"00/{x[2:]}"
        return ",".join(f"{int(p):0{width}d}" if "-" not in p else "..".join(f"{int(q):0{width}d}" for q in p.split("-")) for p in x.split(","))

    prefix = ""
    if dow != "*":
        parts = []
        for p in dow.split(","):
            if "-" in p:
                a, b = p.split("-")
                parts.append(f"{SYSTEMD_DOW[int(a) % 7]}..{SYSTEMD_DOW[int(b) % 7]}")
            else:
                parts.append(SYSTEMD_DOW[int(p) % 7])
        prefix = ",".join(parts) + " "
    return f"{prefix}*-{tf(mon)}-{tf(dom)} {tf(h)}:{tf(m)}:00"


def _hour_label(x):
    x = int(x)
    name = "midnight" if x == 0 else "noon" if x == 12 else f"{x % 12} {'AM' if x < 12 else 'PM'}"
    return f"{x} ({name})"


def cron_extra(expr, label, slug):
    m, h, dom, mon, dow = expr.split()
    start = datetime(2026, 1, 5, 0, 0)  # Monday
    runs = cron_runs(expr, start, 8)
    per_year, active_days = cron_runs_in_year(expr)
    per_day = len(_cron_sets(expr)[0]) * len(_cron_sets(expr)[1])
    gap = None
    if len(runs) > 1:
        gap = runs[1] - runs[0]

    rows = [
        ["Minute", c(m), E(_describe_field(m, "minute") if m != "0" else "at minute 0 (top of the hour)")],
        ["Hour", c(h), E("every hour" if h == "*" else (_describe_field(h, "hour") if h.startswith("*/") else
                                                          "during hour " + ", ".join(_hour_label(x) for x in h.split(","))))],
        ["Day of month", c(dom), E("any day of the month" if dom == "*" else f"day {dom.replace(',', ', ')} of the month")],
        ["Month", c(mon), E("every month" if mon == "*" else ", ".join(MONTHS[int(x) - 1] for x in mon.split(",")))],
        ["Day of week", c(dow), E("any day of the week" if dow == "*" else _describe_field(dow, "day", DOW_NAMES))],
    ]
    run_rows = [[E(t.strftime("%a %b %d, %Y")), c(t.strftime("%H:%M"))] for t in runs]

    stats = [
        f"<li><strong>Runs per active day:</strong> {per_day:,}</li>",
        f"<li><strong>Days it fires in 2026:</strong> {active_days} of 365</li>",
        f"<li><strong>Total runs in 2026:</strong> {per_year:,}</li>",
    ]
    if gap is not None and gap < timedelta(days=1):
        mins = int(gap.total_seconds() // 60)
        stats.append(f"<li><strong>Gap between consecutive runs:</strong> {mins} minute{'s' if mins != 1 else ''}</li>")

    k8s = f"""apiVersion: batch/v1
kind: CronJob
metadata:
  name: my-job
spec:
  schedule: "{expr}"
  timeZone: "Etc/UTC"
  concurrencyPolicy: Forbid
  jobTemplate:
    spec:
      template:
        spec:
          restartPolicy: OnFailure
          containers:
            - name: my-job
              image: alpine:3.20
              command: ["sh", "-c", "echo run"]"""

    celery = (f"crontab(minute='{m}', hour='{h}', day_of_month='{dom}', "
              f"month_of_year='{mon}', day_of_week='{dow}')")

    equivalents = table(
        ["Platform", f"{label} schedule"],
        [
            ["Linux crontab / cronie", c(f"{expr} /path/to/job.sh")],
            ["GitHub Actions", c(f"- cron: '{expr}'")],
            ["Kubernetes CronJob", c(f'schedule: "{expr}"')],
            ["AWS EventBridge Scheduler", c(_eventbridge(expr))],
            ["systemd timer (OnCalendar)", c(f"OnCalendar={_systemd(expr)}")],
            ["Spring @Scheduled (6 fields, seconds first)", c(f'@Scheduled(cron = "0 {expr}")')],
            ["Celery beat", c(celery)],
        ],
    )

    notes = []
    if m in ("*", "*/2") and h == "*":
        notes.append("<li><strong>GitHub Actions won't run this often.</strong> Scheduled workflows run at most once every 5 minutes, and runs can be delayed during busy periods, so use a long-running worker or a queue for minute-level jobs.</li>")
    if h not in ("*",) and not h.startswith("*/"):
        hrs = {int(x) for x in h.split(",")}
        if hrs & {1, 2, 3}:
            notes.append("<li><strong>Daylight-saving time:</strong> in zones that change clocks, the 1:00–3:00 AM hour is skipped or repeated once a year. Run the server (or set <code>CRON_TZ</code> / Kubernetes <code>timeZone</code>) in UTC if this job must fire exactly once per day.</li>")
    if dom not in ("*",) and dow == "*":
        notes.append("<li><strong>Day-of-month and day-of-week are OR'd:</strong> if you later add a weekday to this expression, the job fires when <em>either</em> field matches, not both.</li>")
    if dow != "*":
        notes.append(f"<li><strong>Weekday numbers:</strong> cron counts Sunday as 0 (or 7). AWS EventBridge counts Sunday as 1, which is why the EventBridge row above uses day names ({E(_eventbridge(expr).split()[4])}).</li>")
    notes.append("<li><strong>Overlapping runs:</strong> cron starts a new run even if the previous one is still going. Wrap the command with <code>flock -n /tmp/my-job.lock</code>, or set <code>concurrencyPolicy: Forbid</code> on Kubernetes.</li>")

    return f"""
          <h3>Field-by-Field Breakdown of <code>{E(expr)}</code></h3>
          {table(["Field", "Value", "Meaning"], rows)}
          <h3>Next 8 Runs (example, starting Monday Jan 5, 2026 00:00)</h3>
          {table(["Date", "Time"], run_rows)}
          <ul>{''.join(stats)}</ul>
          <h3>The Same Schedule on Other Platforms</h3>
          {equivalents}
          <h3>Kubernetes CronJob Manifest</h3>
          {code(k8s)}
          <h3>Things to Watch For</h3>
          <ul>{''.join(notes)}</ul>
"""


# ==============================================================================
# CHMOD
# ==============================================================================
def _sym(d):
    d = int(d)
    return ("r" if d & 4 else "-") + ("w" if d & 2 else "-") + ("x" if d & 1 else "-")


def _sym_assign(octal):
    parts = []
    for who, d in zip("ugo", octal):
        s = _sym(d).replace("-", "")
        parts.append(f"{who}={s}")
    return ",".join(parts)


def _file_meaning(d):
    d = int(d)
    bits = []
    if d & 4:
        bits.append("read contents")
    if d & 2:
        bits.append("modify contents")
    if d & 1:
        bits.append("run it as a program")
    return ", ".join(bits) if bits else "no access"


def _dir_meaning(d):
    d = int(d)
    if d == 0:
        return "no access"
    if not d & 1:
        if d & 4:
            return "list file names only; can't enter it or open files (write has no effect without x)"
        return "nothing usable (write has no effect without x)"
    bits = ["enter (cd) and open files by name"]
    if d & 4:
        bits.insert(0, "list files")
    if d & 2:
        bits.append("create, rename and delete files")
    return ", ".join(bits)


def chmod_extra(octal):
    who = ["Owner (u)", "Group (g)", "Others (o)"]
    rows = []
    for w, d in zip(who, octal):
        di = int(d)
        rows.append([E(w), c(d), "✔" if di & 4 else "✘", "✔" if di & 2 else "✘", "✔" if di & 1 else "✘",
                     E(_file_meaning(d)), E(_dir_meaning(d))])
    sym = "".join(_sym(d) for d in octal)
    umask_dir = "".join(str(7 - int(d)) for d in octal)
    file_ok = all(int(d) & 1 == 0 for d in octal)
    umask_lines = [f"<li>New <strong>directories</strong> get <code>{octal}</code> when the umask is <code>0{umask_dir}</code>.</li>"]
    if file_ok:
        umask_file = "".join(str(6 - int(d)) for d in octal)
        if all(0 <= 6 - int(d) for d in octal):
            umask_lines.append(f"<li>New <strong>files</strong> get <code>{octal}</code> when the umask is <code>0{umask_file}</code> (files start from 666, so no umask can add execute bits).</li>")
    else:
        umask_lines.append(f"<li>New files can never be created as <code>{octal}</code> through umask alone because files start from 666 (no execute). Run <code>chmod {octal}</code> after creating them.</li>")

    snippets = f"""# Symbolic form of the same mode
chmod {_sym_assign(octal)} file

# Apply to files only, or directories only, under a tree
find /path -type f -exec chmod {octal} {{}} +
find /path -type d -exec chmod {octal} {{}} +

# Check the current mode
stat -c '%a %A %n' file        # Linux
stat -f '%Lp %Sp %N' file      # macOS

# Set it from code
python3 -c "import os; os.chmod('file', 0o{octal})"
node -e "require('fs').chmodSync('file', 0o{octal})"

# Dockerfile (BuildKit)
COPY --chmod={octal} app.sh /usr/local/bin/app.sh"""

    return f"""
          <h3>Permission Matrix for {octal}</h3>
          {table(["Who", "Digit", "Read", "Write", "Execute", "On a file", "On a directory"], rows)}
          <p><code>ls -l</code> shows it as <code>-{sym}</code> for a file and <code>d{sym}</code> for a directory.</p>
          <h3>umask That Produces {octal}</h3>
          <ul>{''.join(umask_lines)}</ul>
          <h3>Commands &amp; Code</h3>
          {code(snippets)}
"""


# ==============================================================================
# CIDR
# ==============================================================================
def cidr_extra(prefix):
    net = ipaddress.IPv4Network(f"10.0.0.0/{prefix}", strict=False)
    total = net.num_addresses
    mask_int = int(net.netmask)
    mask_bin = ".".join(f"{(mask_int >> s) & 255:08b}" for s in (24, 16, 8, 0))
    sample = ipaddress.IPv4Network(f"192.168.1.0/{prefix}" if prefix >= 24 else f"10.0.0.0/{prefix}", strict=False)
    if prefix >= 31:
        first, last = sample.network_address, sample.broadcast_address
        bcast = "none (RFC 3021)" if prefix == 31 else "n/a (single host)"
    else:
        first, last = sample.network_address + 1, sample.broadcast_address - 1
        bcast = str(sample.broadcast_address)
    sample_rows = [
        ["Network address", c(sample.network_address)],
        ["First usable host", c(first)],
        ["Last usable host", c(last)],
        ["Broadcast address", E(bcast) if prefix >= 31 else c(bcast)],
        ["Subnet mask (binary)", c(mask_bin)],
        ["Host bits", E(str(32 - prefix))],
    ]

    fit_rows = []
    for parent in (8, 16, 24):
        if prefix >= parent:
            fit_rows.append([E(f"/{parent}"), E(f"{2 ** (prefix - parent):,} × /{prefix} subnets fit inside one /{parent}")])
        else:
            fit_rows.append([E(f"/{parent}"), E(f"one /{prefix} contains {2 ** (parent - prefix):,} × /{parent} networks")])

    cloud = []
    if 16 <= prefix <= 28:
        cloud.append(["AWS VPC subnet", E(f"{total - 5:,} usable (AWS reserves 5 addresses per subnet)")])
    else:
        cloud.append(["AWS VPC subnet", E("not allowed (AWS subnets must be /16 to /28)")])
    if 8 <= prefix <= 29:
        cloud.append(["Azure VNet subnet", E(f"{total - 5:,} usable (Azure reserves 5 addresses)")])
        cloud.append(["Google Cloud subnet", E(f"{total - 4:,} usable (GCP reserves 4 addresses)")])
    else:
        cloud.append(["Azure VNet subnet", E("not allowed (Azure subnets must be /8 to /29)")])
        cloud.append(["Google Cloud subnet", E("not allowed (GCP subnets must be /8 to /29)")])

    neighbors = []
    for p in (prefix - 1, prefix, prefix + 1):
        if 0 <= p <= 32:
            n = ipaddress.IPv4Network(f"10.0.0.0/{p}", strict=False)
            usable = 1 if p == 32 else (2 if p == 31 else n.num_addresses - 2)
            if p == prefix:
                label = f"<strong>/{p}</strong>"
            elif 1 <= p <= 7:  # these pages canonicalize to the main calculator
                label = f"/{p}"
            else:
                label = f'<a href="/cidr-calculator/slash-{p}/">/{p}</a>'
            neighbors.append([label, c(n.netmask), E(f"{n.num_addresses:,}"), E(f"{usable:,}")])

    return f"""
          <h3>Example Range: {E(str(sample))}</h3>
          {table(["Property", "Value"], sample_rows)}
          <h3>How /{prefix} Fits With Other Sizes</h3>
          {table(["Compared with", "Result"], fit_rows)}
          {table(["Prefix", "Mask", "Total IPs", "Usable hosts"], neighbors)}
          <h3>Usable Addresses in Cloud Networks</h3>
          {table(["Platform", f"/{prefix} subnet"], cloud)}
"""


# ==============================================================================
# HTTP STATUS
# ==============================================================================
RFC = {
    100: "RFC 9110 §15.2.1", 101: "RFC 9110 §15.2.2", 102: "RFC 2518 (WebDAV)", 103: "RFC 8297",
    200: "RFC 9110 §15.3.1", 201: "RFC 9110 §15.3.2", 202: "RFC 9110 §15.3.3", 204: "RFC 9110 §15.3.5",
    206: "RFC 9110 §15.3.7", 301: "RFC 9110 §15.4.2", 302: "RFC 9110 §15.4.3", 303: "RFC 9110 §15.4.4",
    304: "RFC 9110 §15.4.5", 307: "RFC 9110 §15.4.8", 308: "RFC 9110 §15.4.9", 400: "RFC 9110 §15.5.1",
    401: "RFC 9110 §15.5.2", 402: "RFC 9110 §15.5.3", 403: "RFC 9110 §15.5.4", 404: "RFC 9110 §15.5.5",
    405: "RFC 9110 §15.5.6", 406: "RFC 9110 §15.5.7", 408: "RFC 9110 §15.5.9", 409: "RFC 9110 §15.5.10",
    410: "RFC 9110 §15.5.11", 413: "RFC 9110 §15.5.14", 414: "RFC 9110 §15.5.15", 415: "RFC 9110 §15.5.16",
    418: "RFC 2324 / RFC 9110 §15.5.19", 422: "RFC 9110 §15.5.21", 425: "RFC 8470", 426: "RFC 9110 §15.5.22",
    428: "RFC 6585", 429: "RFC 6585", 431: "RFC 6585", 451: "RFC 7725", 500: "RFC 9110 §15.6.1",
    501: "RFC 9110 §15.6.2", 502: "RFC 9110 §15.6.3", 503: "RFC 9110 §15.6.4", 504: "RFC 9110 §15.6.5",
    505: "RFC 9110 §15.6.6", 507: "RFC 4918 (WebDAV)", 508: "RFC 5842 (WebDAV)", 511: "RFC 6585",
}
HEURISTIC_CACHEABLE = {200, 203, 204, 206, 300, 301, 308, 404, 405, 410, 414, 501}
RETRY_SAFE = {408, 429, 502, 503, 504}
CODE_HEADERS = {
    101: ["Upgrade: websocket", "Connection: Upgrade"],
    103: ["Link: </app.css>; rel=preload; as=style"],
    201: ["Location: /api/orders/8421"],
    202: ["Location: /api/jobs/77/status"],
    206: ["Content-Range: bytes 0-1023/146515", "Accept-Ranges: bytes"],
    301: ["Location: https://example.com/new-path"],
    302: ["Location: https://example.com/login"],
    303: ["Location: /orders/8421"],
    304: ['ETag: "33a64df5"', "Cache-Control: max-age=3600"],
    307: ["Location: https://api.example.com/v2/orders"],
    308: ["Location: https://api.example.com/v2/orders"],
    401: ['WWW-Authenticate: Bearer realm="api", error="invalid_token"'],
    405: ["Allow: GET, POST"],
    413: ["Connection: close"],
    426: ["Upgrade: HTTP/2", "Connection: Upgrade"],
    429: ["Retry-After: 60", "RateLimit-Limit: 100", "RateLimit-Remaining: 0"],
    451: ['Link: <https://example.org/legal>; rel="blocked-by"'],
    503: ["Retry-After: 120"],
}
CLASS_NAME = {1: "Informational", 2: "Success", 3: "Redirection", 4: "Client error", 5: "Server error"}


def http_extra(code_num, name):
    cls = code_num // 100
    headers = CODE_HEADERS.get(code_num, [])
    body = ""
    if cls in (4, 5):
        headers = headers + ["Content-Type: application/problem+json"]
        body = ('\n\n{\n  "type": "about:blank",\n  "title": "' + name + '",\n  "status": ' + str(code_num) + ',\n'
                '  "detail": "Describe what went wrong and how to fix it."\n}')
    elif code_num in (200, 201, 202):
        headers = headers + ["Content-Type: application/json"]
        body = '\n\n{ "ok": true }'
    raw = f"HTTP/1.1 {code_num} {name}\n" + "\n".join(headers) + body

    facts = [
        ["Class", E(f"{cls}xx — {CLASS_NAME[cls]}")],
        ["Defined in", E(RFC.get(code_num, "IANA HTTP Status Code Registry"))],
        ["Cacheable by default", E("Yes (heuristically cacheable per RFC 9110)" if code_num in HEURISTIC_CACHEABLE else "No — only with explicit Cache-Control/Expires")],
        ["Safe to retry automatically", E("Yes, with backoff (honor Retry-After if present)" if code_num in RETRY_SAFE else ("Not applicable" if cls in (1, 2, 3) else "No — fix the request or server first"))],
    ]
    if 300 <= code_num < 400 and code_num != 304:
        keeps = code_num in (307, 308)
        facts.append(["Keeps POST as POST on redirect", E("Yes" if keeps else ("No — client switches to GET" if code_num == 303 else "Not guaranteed — most clients switch POST to GET"))])
        facts.append(["Permanent", E("Yes" if code_num in (301, 308) else "No")])

    if cls == 3 and code_num != 304:
        express = f"res.redirect({code_num}, 'https://example.com/new-path');"
        fastapi = f"return RedirectResponse('https://example.com/new-path', status_code={code_num})"
        nginx = f"return {code_num} https://example.com$request_uri;"
    elif cls in (4, 5):
        express = f"res.status({code_num}).json({{ title: '{name}' }});"
        fastapi = f"raise HTTPException(status_code={code_num}, detail='{name}')"
        nginx = f"return {code_num};"
    else:
        express = f"res.status({code_num}).end();"
        fastapi = f"return Response(status_code={code_num})"
        nginx = f"return {code_num};" if cls != 1 else "# 1xx responses are sent by the server/proxy, not by return"

    snippets = f"""// Express (Node.js)
{express}

# FastAPI (Python)
{fastapi}

# Nginx
{nginx}

# See it from the command line
curl -s -o /dev/null -w '%{{http_code}}\\n' https://example.com/path"""

    return f"""
          <h3>HTTP {code_num} at a Glance</h3>
          {table(["Property", "Value"], facts)}
          <h3>Example {code_num} Response</h3>
          {code(raw)}
          <h3>Returning {code_num} From Your Server</h3>
          {code(snippets)}
"""


# ==============================================================================
# REGEX
# ==============================================================================
def regex_extra(pattern, flags, sample):
    py_flags = []
    if "i" in flags:
        py_flags.append("re.IGNORECASE")
    if "m" in flags:
        py_flags.append("re.MULTILINE")
    py_flag_arg = (", " + " | ".join(py_flags)) if py_flags else ""
    py_pat = pattern.replace("\\/", "/")
    uses_lookaround = bool(re.search(r"\(\?<?[=!]", pattern))

    matches_html = ""
    try:
        fl = 0
        if "i" in flags:
            fl |= re.IGNORECASE
        if "m" in flags:
            fl |= re.MULTILINE
        found = [m.group(0) for m in re.finditer(py_pat, sample, fl) if m.group(0).strip()]
        if found:
            rows = [[E(str(i + 1)), c(m)] for i, m in enumerate(found[:12])]
            matches_html = f"""
          <h3>Matches in the Sample Text</h3>
          <p>Running the pattern over the sample text pre-loaded above finds {len(found)} match{'es' if len(found) != 1 else ''}:</p>
          {table(["#", "Match"], rows)}"""
    except re.error:
        pass

    js_flags = flags if "g" in flags else flags + "g"
    java_flags = " | ".join(f for f in (["Pattern.CASE_INSENSITIVE"] if "i" in flags else []) + (["Pattern.MULTILINE"] if "m" in flags else [])) or "0"
    go_note = ("// Go's RE2 engine has no lookahead/lookbehind, so this exact pattern\n"
               "// will not compile in Go; validate with extra code instead.") if uses_lookaround else (
        f'var re = regexp.MustCompile(`{"(?i)" if "i" in flags else ""}{"(?m)" if "m" in flags else ""}{py_pat}`)\nmatches := re.FindAllString(input, -1)')
    php_pat = pattern.replace("/", "\\/").replace("\\\\/", "\\/")

    snippets = f"""// JavaScript
const re = /{pattern}/{js_flags};
const matches = input.match(re) ?? [];

# Python
import re
matches = re.findall(r"{py_pat}", text{py_flag_arg})

// Go
{go_note}

// PHP
preg_match_all('/{php_pat}/{flags.replace('g', '')}', $input, $matches);

// Java
Pattern p = Pattern.compile("{py_pat.replace(chr(92), chr(92) * 2).replace('"', chr(92) + '"')}", {java_flags});"""

    engine_rows = [
        ["JavaScript (V8)", E("Yes")],
        ["Python re", E("Yes")],
        ["PCRE / PHP", E("Yes")],
        ["Java", E("Yes")],
        ["Go (RE2)", E("No — uses lookaround" if uses_lookaround else "Yes")],
    ]

    return f"""{matches_html}
          <h3>Use This Pattern in Your Language</h3>
          {code(snippets)}
          <h3>Engine Support</h3>
          {table(["Engine", "Works as written"], engine_rows)}
"""


# ==============================================================================
# GUIDES: comparison tables (hand-written per guide)
# ==============================================================================
GUIDE_TABLES = {
    "http-401-vs-403": (["", "401 Unauthorized", "403 Forbidden"], [
        ["Meaning", "Not authenticated", "Authenticated but not allowed"],
        ["Typical cause", "Missing, expired or malformed token / API key", "Role, scope, ownership or IP rule denies access"],
        ["Will logging in again help?", "Yes", "No (same user is still denied)"],
        ["Required header", "WWW-Authenticate", "None"],
        ["Client action", "Refresh token or redirect to sign-in", "Show 'no access' or request permission"],
    ]),
    "http-301-vs-302": (["", "301 Moved Permanently", "302 Found"], [
        ["Permanent?", "Yes", "No"],
        ["Search engines index", "The new URL", "The original URL"],
        ["Browser caching", "Cached aggressively", "Not cached unless headers say so"],
        ["POST handling", "Most clients switch to GET", "Most clients switch to GET"],
        ["Use for", "Domain moves, HTTPS, slug changes", "Login redirects, A/B tests, short promos"],
    ]),
    "http-307-vs-308": (["", "307 Temporary Redirect", "308 Permanent Redirect"], [
        ["Permanent?", "No", "Yes"],
        ["Method & body preserved", "Yes", "Yes"],
        ["Older equivalent", "302 (without method guarantee)", "301 (without method guarantee)"],
        ["Cached by default", "No", "Yes"],
        ["Use for", "Temporary API rerouting, maintenance", "Permanent API or webhook endpoint moves"],
    ]),
    "http-400-vs-422": (["", "400 Bad Request", "422 Unprocessable Content"], [
        ["Problem", "Request can't be parsed", "Request parsed but fails validation"],
        ["Example", "Broken JSON, wrong Content-Type", "email field isn't an email, quantity < 1"],
        ["Response body", "Short parse error", "Field-level error list"],
        ["Typical source", "Framework/body parser", "Schema validation (Zod, Pydantic, Joi)"],
    ]),
    "http-502-vs-503-vs-504": (["", "502 Bad Gateway", "503 Service Unavailable", "504 Gateway Timeout"], [
        ["Who reports it", "Proxy / load balancer", "Server or proxy", "Proxy / load balancer"],
        ["What happened", "Upstream sent an invalid or no response", "Server is overloaded or in maintenance", "Upstream didn't answer in time"],
        ["First thing to check", "Is the app process running and on the right port?", "Capacity, deploys, Retry-After", "Slow queries and proxy timeouts"],
        ["Retry?", "Yes, with backoff", "Yes, after Retry-After", "Yes, with backoff"],
    ]),
    "http-put-vs-patch": (["", "PUT", "PATCH"], [
        ["Sends", "The full resource", "Only the fields to change"],
        ["Missing fields", "Reset or removed", "Left unchanged"],
        ["Idempotent", "Yes", "Not guaranteed"],
        ["Common body format", "application/json", "application/merge-patch+json or JSON Patch"],
        ["Example", "PUT /users/7 with the whole user", 'PATCH /users/7 {"status":"active"}'],
    ]),
    "http-get-vs-post": (["", "GET", "POST"], [
        ["Purpose", "Read data", "Create or trigger an action"],
        ["Data location", "URL query string", "Request body"],
        ["Cacheable / bookmarkable", "Yes", "No (by default)"],
        ["Safe & idempotent", "Yes", "No"],
        ["Appears in server logs", "Yes, full URL", "Body usually not logged"],
    ]),
    "chmod-644-vs-755": (["", "644 (rw-r--r--)", "755 (rwxr-xr-x)"], [
        ["Owner", "Read, write", "Read, write, execute"],
        ["Group & others", "Read", "Read, execute"],
        ["Use on", "Regular files: HTML, CSS, images, configs", "Directories and scripts"],
        ["Directory effect", "Others can't enter it", "Others can enter and list it"],
    ]),
    "chmod-600-vs-400": (["", "600 (rw-------)", "400 (r--------)"], [
        ["Owner can edit", "Yes", "No (must chmod first)"],
        ["Others", "No access", "No access"],
        ["Accepted by OpenSSH", "Yes", "Yes"],
        ["Best for", "Keys and .env files you update", "Downloaded keys you never edit (AWS .pem)"],
    ]),
    "chmod-755-vs-775": (["", "755", "775"], [
        ["Group can write", "No", "Yes"],
        ["Others", "Read, execute", "Read, execute"],
        ["Use on", "Single-owner app and web folders", "Folders a deploy group shares"],
        ["Risk", "Low", "Anyone in the group can change files"],
    ]),
    "chmod-777-security-risks": (["", "777", "Safer choice"], [
        ["Directories", "Anyone can add, delete or replace files", "755, or 775 for a shared group"],
        ["Files", "Anyone can modify or execute", "644 for files, 755 for scripts"],
        ["Real fix for 'permission denied'", "Hides the problem", "chown the files to the user that runs the app"],
        ["Upload folders", "Lets uploaded scripts be executed", "Owned by the app user, no execute, served as static"],
    ]),
    "json-vs-yaml": (["", "JSON", "YAML"], [
        ["Comments", "Not allowed", "# comments"],
        ["Syntax", "Braces, brackets, quotes", "Indentation"],
        ["Parsing speed", "Fast, built into every language", "Slower, needs a library"],
        ["Gotchas", "Trailing commas are errors", "Tabs, 'no' becoming false, deep nesting"],
        ["Typical use", "APIs, data exchange", "Kubernetes, Docker Compose, CI pipelines"],
    ]),
    "json-vs-csv": (["", "JSON", "CSV"], [
        ["Structure", "Nested objects and arrays", "Flat rows and columns"],
        ["Types", "String, number, boolean, null", "Everything is text"],
        ["Opens in Excel/Sheets", "No (needs import)", "Yes"],
        ["Size", "Larger (repeated keys)", "Compact"],
        ["Use for", "APIs, documents, configs", "Reports and spreadsheet exports"],
    ]),
    "yaml-vs-toml": (["", "YAML", "TOML"], [
        ["Nesting", "Indentation", "[table] headers"],
        ["Typed values", "Inferred (can surprise)", "Explicit dates, ints, floats"],
        ["Whitespace-sensitive", "Yes", "No"],
        ["Common in", "Kubernetes, GitHub Actions, Ansible", "Cargo.toml, pyproject.toml, Hugo"],
    ]),
    "typescript-interface-vs-type": (["", "interface", "type"], [
        ["Object shapes", "Yes", "Yes"],
        ["Unions & tuples", "No", "Yes"],
        ["Declaration merging", "Yes", "No"],
        ["Extending", "extends", "& intersection"],
        ["Mapped/conditional types", "No", "Yes"],
    ]),
    "typescript-vs-zod": (["", "TypeScript types", "Zod schemas"], [
        ["When checked", "Compile time only", "Runtime"],
        ["Validates API/form input", "No", "Yes"],
        ["Produces a TS type", "It is the type", "z.infer<typeof schema>"],
        ["Bundle cost", "None", "Small runtime library"],
    ]),
    "jwt-hs256-vs-rs256": (["", "HS256", "RS256"], [
        ["Key type", "One shared secret", "Private key signs, public key verifies"],
        ["Who can verify", "Anyone holding the secret (who can also sign)", "Anyone with the public key (cannot sign)"],
        ["Key distribution", "Secret must be copied to every verifier", "Publish a JWKS endpoint"],
        ["Best for", "A single backend", "Multiple services or third parties"],
    ]),
    "jwt-vs-session-cookies": (["", "JWT", "Server session"], [
        ["State", "Stateless, data inside token", "Session stored on the server"],
        ["Revoke instantly", "Hard (needs denylist or short expiry)", "Yes, delete the session"],
        ["Horizontal scaling", "Easy", "Needs shared store (Redis)"],
        ["Size per request", "Larger header", "Small cookie ID"],
    ]),
    "base64-vs-base64url": (["", "Base64", "Base64URL"], [
        ["Characters 62 & 63", "+ and /", "- and _"],
        ["Padding", "= required", "Usually omitted"],
        ["Safe in URLs/filenames", "No", "Yes"],
        ["Used by", "Email (MIME), data: URIs", "JWTs, URL hashes, WebAuthn"],
    ]),
    "base64-vs-encryption": (["", "Base64", "Encryption (e.g. AES-GCM)"], [
        ["Needs a key", "No", "Yes"],
        ["Anyone can reverse it", "Yes", "No"],
        ["Purpose", "Safe text transport of bytes", "Confidentiality"],
        ["Size change", "About +33%", "Small fixed overhead (IV + tag)"],
    ]),
    "sha256-vs-md5": (["", "MD5", "SHA-256"], [
        ["Output size", "128 bits (32 hex chars)", "256 bits (64 hex chars)"],
        ["Collision resistant", "No (broken)", "Yes"],
        ["Use for", "Non-security checksums only", "Integrity, signatures, HMAC"],
        ["Passwords", "Never", "Never on its own (use Argon2id or bcrypt)"],
    ]),
    "uuid-v4-vs-uuid-v7": (["", "UUID v4", "UUID v7"], [
        ["Contents", "122 random bits", "48-bit ms timestamp + random bits"],
        ["Sortable by time", "No", "Yes"],
        ["Database index locality", "Poor (random inserts)", "Good (append-like)"],
        ["Leaks creation time", "No", "Yes"],
    ]),
    "utc-vs-unix-epoch": (["", "ISO-8601 UTC", "Unix epoch"], [
        ["Example", "2026-01-05T09:30:00Z", "1767605400"],
        ["Human readable", "Yes", "No"],
        ["Date math", "Parse first", "Simple integer math"],
        ["Timezone ambiguity", "None with Z suffix", "None (always UTC)"],
    ]),
    "unix-timestamp-seconds-vs-milliseconds": (["", "Seconds", "Milliseconds"], [
        ["Digits today", "10", "13"],
        ["Example", "1767605400", "1767605400000"],
        ["Used by", "Unix, PostgreSQL to_timestamp, JWT exp", "JavaScript Date.now(), Java"],
        ["Convert", "× 1000 → ms", "÷ 1000 → seconds"],
    ]),
    "cidr-slash-24-vs-slash-16": (["", "/24", "/16"], [
        ["Subnet mask", "255.255.255.0", "255.255.0.0"],
        ["Total addresses", "256", "65,536"],
        ["Usable hosts", "254", "65,534"],
        ["Typical use", "One subnet / LAN", "Whole VPC split into /24s"],
    ]),
    "private-ipv4-ranges-rfc1918": (["Range", "CIDR", "Addresses"], [
        ["10.0.0.0 – 10.255.255.255", "10.0.0.0/8", "16,777,216"],
        ["172.16.0.0 – 172.31.255.255", "172.16.0.0/12", "1,048,576"],
        ["192.168.0.0 – 192.168.255.255", "192.168.0.0/16", "65,536"],
        ["100.64.0.0 – 100.127.255.255 (CGNAT, RFC 6598)", "100.64.0.0/10", "4,194,304"],
    ]),
    "regex-greedy-vs-lazy": (["", "Greedy .*", "Lazy .*?"], [
        ["Matches", "As much as possible", "As little as possible"],
        ['On "<a><b>" with <.*>', "<a><b>", "<a>"],
        ["Backtracking", "Backs off from the end", "Grows from the start"],
        ["Often better", "", "Or a negated class like [^>]*"],
    ]),
    "sql-inner-join-vs-left-join": (["", "INNER JOIN", "LEFT JOIN"], [
        ["Rows returned", "Only matching pairs", "Every left row"],
        ["Unmatched right side", "Dropped", "Filled with NULL"],
        ["Users with zero orders", "Excluded", "Included"],
        ["Filter gotcha", "", "WHERE on a right-table column turns it back into an inner join"],
    ]),
    "sql-where-vs-having": (["", "WHERE", "HAVING"], [
        ["Filters", "Rows", "Groups"],
        ["Runs", "Before GROUP BY", "After GROUP BY"],
        ["Can use COUNT/SUM", "No", "Yes"],
        ["Example", "WHERE status = 'paid'", "HAVING COUNT(*) > 5"],
    ]),
    "git-merge-vs-rebase": (["", "merge", "rebase"], [
        ["History", "Keeps branches and a merge commit", "Linear, commits rewritten"],
        ["Rewrites commit hashes", "No", "Yes"],
        ["Safe on shared branches", "Yes", "No"],
        ["Conflict resolution", "Once", "Per replayed commit"],
    ]),
    "git-reset-soft-vs-hard": (["", "--soft", "--mixed (default)", "--hard"], [
        ["Moves HEAD", "Yes", "Yes", "Yes"],
        ["Staging area", "Kept staged", "Unstaged", "Discarded"],
        ["Working files", "Kept", "Kept", "Discarded"],
        ["Recover with", "git reflog", "git reflog", "git reflog (committed work only)"],
    ]),
    "webp-vs-png-vs-jpeg": (["", "WebP", "PNG", "JPEG"], [
        ["Compression", "Lossy or lossless", "Lossless", "Lossy"],
        ["Transparency", "Yes", "Yes", "No"],
        ["Typical size vs JPEG", "25–35% smaller", "Much larger for photos", "Baseline"],
        ["Best for", "Most web images", "Screenshots, logos, sharp edges", "Photos where WebP isn't an option"],
    ]),
}


from guides_wave3 import TABLES3
GUIDE_TABLES.update(TABLES3)


def guide_extra(slug):
    spec = GUIDE_TABLES.get(slug)
    if not spec:
        return ""
    headers, rows = spec
    return f"""
          <h3>Side-by-Side Comparison</h3>
          {table(headers, [[E(x) for x in r] for r in rows])}
"""
