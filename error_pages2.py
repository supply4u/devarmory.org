"""Second batch of DevArmory error-fix pages (Dec 13, 2026).

Same format as error_pages.ERRORS. "group" sets the hub heading when the
tool id alone doesn't say it (e.g. Python errors shown with the cheat sheets panel).
"""

ERRORS2 = [
    # ------------------------------------------------------- Docker & ports
    dict(
        slug="docker-permission-denied-docker-sock",
        tool="chmod", preset={"tool": "chmod", "chmodOctal": "660"}, group="Docker & servers",
        h1="Got permission denied while trying to connect to the Docker daemon socket",
        title="Docker: Permission Denied on /var/run/docker.sock — Fix | DevArmory",
        meta="Fix \"Got permission denied while trying to connect to the Docker daemon socket at unix:///var/run/docker.sock\". Add your user to the docker group, apply it without logging out, and why not to chmod 666 the socket.",
        summary="Your user is not allowed to talk to the Docker daemon. The socket <code>/var/run/docker.sock</code> is owned by root and the <code>docker</code> group, and your user is in neither.",
        causes=[
            "Your user was never added to the <code>docker</code> group after installing Docker.",
            "You were added to the group, but your current shell session started before that, so it doesn't have the new group yet.",
            "Docker was installed as a snap or rootless setup with a different socket path.",
            "Someone changed the socket's owner or permissions.",
        ],
        fixes=[
            ("Add your user to the docker group", "Then start a new login session (log out and back in, or use <code>newgrp</code> in the current shell).",
             """
sudo groupadd docker 2>/dev/null || true
sudo usermod -aG docker $USER
newgrp docker          # or log out and back in
docker run hello-world
"""),
            ("Check the socket owner and your groups", "The socket should be <code>srw-rw---- root docker</code>, and <code>docker</code> should appear in your groups.",
             """
ls -l /var/run/docker.sock
id -nG
"""),
            ("Don't chmod 666 the socket", "Making the socket world-writable gives every local user root-equivalent access. Use the group, or run rootless Docker if you can't have root access at all."),
        ],
        faqs=[
            ("Is adding my user to the docker group safe?", "It's the documented way, but members of the docker group effectively have root on that machine. Only add trusted users."),
            ("Why does it work with sudo but not without?", "sudo runs the command as root, which can always open the socket. Without sudo, your user needs to be in the docker group."),
            ("Do I need to reboot?", "No. A new login session or newgrp docker is enough for the group change to apply."),
        ],
        related=[("chmod Calculator", "/chmod-calculator/"), ("chmod 777 security risks", "/guides/chmod-777-security-risks/")],
    ),
    dict(
        slug="cannot-connect-to-the-docker-daemon",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="Docker & servers",
        h1="Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?",
        title="Cannot Connect to the Docker Daemon — Is the Docker Daemon Running? Fix | DevArmory",
        meta="Fix \"Cannot connect to the Docker daemon at unix:///var/run/docker.sock. Is the docker daemon running?\" on Linux, macOS and WSL: start the service, check DOCKER_HOST and the active context.",
        summary="The docker command (the client) can't reach the Docker engine (the daemon). Either the daemon isn't running, or the client is looking for it in the wrong place.",
        causes=[
            "The Docker service isn't started (Linux) or Docker Desktop isn't open (macOS, Windows).",
            "<code>DOCKER_HOST</code> or the active <code>docker context</code> points to a socket or host that doesn't exist.",
            "On WSL, Docker Desktop's WSL integration is off for your distro.",
            "The daemon crashed on startup, often because of a bad <code>/etc/docker/daemon.json</code>.",
        ],
        fixes=[
            ("Start the daemon (Linux)", None,
             """
sudo systemctl start docker
sudo systemctl enable docker      # start on boot
sudo systemctl status docker      # look for errors if it won't start
"""),
            ("Check where the client is connecting", "Clear a stale DOCKER_HOST and switch back to the default context.",
             """
echo $DOCKER_HOST
docker context ls
unset DOCKER_HOST
docker context use default
"""),
            ("Read the daemon log if it won't start", "A typo in daemon.json is a common reason the service fails.",
             """
sudo journalctl -u docker --no-pager | tail -50
sudo cat /etc/docker/daemon.json   # must be valid JSON
"""),
        ],
        faqs=[
            ("I'm on a Mac. How do I start the daemon?", "Open Docker Desktop (or start Colima or OrbStack if you use those) and wait until it says the engine is running."),
            ("How is this different from \"permission denied\" on docker.sock?", "Permission denied means the daemon is running but your user can't use it. \"Cannot connect\" means nothing is listening where the client looked."),
            ("Docker works with sudo but this error shows without it. Why?", "Your user may have a different DOCKER_HOST or context than root. Compare docker context ls with and without sudo."),
        ],
        related=[("JSON Validator (check daemon.json)", "/json-validator/")],
    ),
    dict(
        slug="eaddrinuse-address-already-in-use",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="Docker & servers",
        h1="Error: listen EADDRINUSE: address already in use :::3000",
        title="EADDRINUSE: Address Already in Use — Find & Kill the Process on a Port | DevArmory",
        meta="Fix \"Error: listen EADDRINUSE: address already in use\" (and \"port is already allocated\"). Find what is using the port on macOS, Linux or Windows, stop it, or pick another port.",
        summary="Another process is already listening on that port, so your server can't bind to it. Usually it's an old copy of your own dev server that didn't shut down.",
        causes=[
            "A previous run of your app is still running in another terminal or in the background.",
            "Nodemon, a test runner or an IDE started a second copy.",
            "A Docker container is publishing the same port (<code>port is already allocated</code>).",
            "Another program uses that port by default (for example AirPlay Receiver on macOS uses port 5000 and 7000).",
        ],
        fixes=[
            ("Find and stop the process (macOS / Linux)", None,
             """
lsof -i :3000              # shows the PID
kill <PID>                 # or kill -9 <PID> if it won't stop
# one-liner:
kill $(lsof -t -i :3000)
"""),
            ("Find and stop the process (Windows)", None,
             """
netstat -ano | findstr :3000
taskkill /PID <PID> /F
"""),
            ("Free a port used by Docker, or use another port", None,
             """
docker ps --filter publish=3000
docker stop <container>
PORT=3001 npm start
"""),
        ],
        faqs=[
            ("Why is the port still in use after I closed the terminal?", "The process may have been detached or orphaned. Use lsof or netstat to find its PID and stop it."),
            ("What does :::3000 mean?", "It's the IPv6 \"any address\" (::) on port 3000, which on most systems also covers IPv4."),
            ("Why is port 5000 in use on my Mac?", "macOS AirPlay Receiver listens on 5000 and 7000. Turn it off in System Settings > General > AirDrop & Handoff, or use another port."),
        ],
        related=[("HTTP Status Codes", "/http-status-codes/")],
    ),
    dict(
        slug="docker-no-space-left-on-device",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="Docker & servers",
        h1="Docker: no space left on device",
        title="Docker \"No Space Left on Device\" — How to Free Disk Space | DevArmory",
        meta="Fix \"no space left on device\" during docker build or pull. See what Docker is using, prune images, build cache and volumes safely, and grow Docker Desktop's disk.",
        summary="The disk (or Docker Desktop's virtual disk) that holds Docker's images, containers and build cache is full. Docker never deletes old images or cache on its own.",
        causes=[
            "Old images and dangling layers from many builds.",
            "A large build cache from BuildKit.",
            "Stopped containers and unused volumes.",
            "Docker Desktop's virtual disk limit is reached even though the Mac or PC has free space.",
            "Huge container log files under <code>/var/lib/docker/containers</code>.",
        ],
        fixes=[
            ("See what is using the space", None, "docker system df"),
            ("Remove unused data", "Start with the safe commands. <code>-a</code> also removes images no container uses, and <code>--volumes</code> deletes data in unused volumes, so check first.",
             """
docker container prune      # stopped containers
docker image prune          # dangling images
docker builder prune        # build cache
docker system prune -a      # all unused images too
docker volume ls            # check before removing volumes
"""),
            ("Cap container log size", "Add log rotation in /etc/docker/daemon.json, then restart Docker.",
             """
{
  "log-driver": "json-file",
  "log-opts": { "max-size": "10m", "max-file": "3" }
}
"""),
        ],
        faqs=[
            ("Will docker system prune delete my data?", "Not volumes, unless you add --volumes. It removes stopped containers, unused networks, dangling images and build cache, and with -a every image not used by a container."),
            ("I have free disk space but still get this error. Why?", "On Docker Desktop, Docker uses a virtual disk with its own size limit. Increase it in Settings > Resources, or prune."),
            ("Can inodes cause this error?", "Yes. If df -i shows 100% inode use, you're out of inodes even with free bytes, usually from millions of tiny files."),
        ],
        related=[("JSON Validator (check daemon.json)", "/json-validator/")],
    ),
    # ------------------------------------------------------------- Python
    dict(
        slug="python-modulenotfounderror-no-module-named",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="Python",
        h1="ModuleNotFoundError: No module named '...'",
        title="ModuleNotFoundError: No module named — Python Fix (pip, venv, PATH) | DevArmory",
        meta="Fix Python \"ModuleNotFoundError: No module named\". The package is installed for a different Python than the one running your code. How to check, install correctly and fix venv and IDE settings.",
        summary="Python can't find the package in any folder on its import path. In almost every case the package is installed, just for a different Python interpreter or virtual environment than the one running your script.",
        causes=[
            "<code>pip</code> and <code>python</code> point to different interpreters (for example pip for Python 3.11, python is 3.12).",
            "Your virtual environment isn't activated, or your IDE uses a different interpreter.",
            "The import name differs from the pip name (<code>pip install opencv-python</code> but <code>import cv2</code>; <code>beautifulsoup4</code> → <code>bs4</code>; <code>Pillow</code> → <code>PIL</code>).",
            "Your own file is named like the package (for example <code>requests.py</code>), or you're running a script from the wrong folder so a local package isn't on the path.",
        ],
        fixes=[
            ("Install with the same Python that runs your code", "Using <code>python -m pip</code> guarantees pip belongs to that interpreter.",
             """
python -c "import sys; print(sys.executable)"
python -m pip install requests
"""),
            ("Use a virtual environment and activate it", None,
             """
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
python -m pip install -r requirements.txt
"""),
            ("Point your IDE at the same interpreter", "In VS Code use \"Python: Select Interpreter\" and choose <code>.venv</code>; in PyCharm set the project interpreter. Jupyter needs the kernel from the same environment.",
             """
python -m pip install ipykernel
python -m ipykernel install --user --name myproject
"""),
        ],
        faqs=[
            ("pip says the package is already installed. Why can't Python find it?", "pip installed it for another interpreter. Run python -m pip show <package> with the exact python you use to run the script."),
            ("Why does it work in the terminal but not in VS Code?", "VS Code is using a different interpreter. Select the one in your virtual environment from the status bar."),
            ("How do I fix \"No module named\" for my own package?", "Run from the project root with python -m package.module, or install your project in editable mode with pip install -e . so it's on the path."),
        ],
        related=[("JSON to Pydantic", "/json-to-pydantic/"), ("cURL to Python", "/curl-to-python/")],
    ),
    dict(
        slug="pip-error-externally-managed-environment",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="Python",
        h1="error: externally-managed-environment",
        title="pip error: externally-managed-environment — How to Fix (PEP 668) | DevArmory",
        meta="Fix pip \"error: externally-managed-environment\" on Ubuntu, Debian, Homebrew and macOS. Use a venv, pipx or the system package instead of --break-system-packages.",
        summary="Your operating system manages this Python install (PEP 668), so pip refuses to install packages into it. Installing into the system Python could break OS tools that depend on it.",
        causes=[
            "Running <code>pip install</code> with the system Python on Ubuntu 23.04+, Debian 12+, Fedora or similar.",
            "Using Homebrew's Python on macOS, which is also marked as externally managed.",
            "A virtual environment isn't active, so pip targets the system interpreter.",
        ],
        fixes=[
            ("Use a virtual environment (best for projects)", None,
             """
python3 -m venv .venv
source .venv/bin/activate
pip install requests
"""),
            ("Use pipx for command-line tools", "pipx gives each tool its own environment and puts the command on your PATH.",
             """
sudo apt install pipx      # or: brew install pipx
pipx ensurepath
pipx install httpie
"""),
            ("Use the OS package when one exists", None,
             """
sudo apt install python3-requests
"""),
        ],
        faqs=[
            ("Should I use --break-system-packages?", "Only if you understand the risk. It can overwrite packages your OS depends on. A venv or pipx is the safe fix."),
            ("Does this affect Docker images?", "Yes, on Debian- or Ubuntu-based images. Create a venv in the image, or use the official python image, which isn't externally managed."),
            ("What is PEP 668?", "A Python standard that lets OS distributions mark their Python as externally managed so pip won't change it."),
        ],
        related=[("JSON to Pydantic", "/json-to-pydantic/")],
    ),
    dict(
        slug="python-unicodedecodeerror-utf-8-codec-cant-decode-byte",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="Python",
        h1="UnicodeDecodeError: 'utf-8' codec can't decode byte 0x.. in position ..: invalid start byte",
        title="UnicodeDecodeError: 'utf-8' codec can't decode byte — Python Fix | DevArmory",
        meta="Fix Python \"UnicodeDecodeError: 'utf-8' codec can't decode byte ... invalid start byte\". Find the file's real encoding (often cp1252 or UTF-16), open it correctly, and handle bad bytes.",
        summary="Python tried to read bytes as UTF-8, but the file isn't UTF-8. Bytes like <code>0x92</code>, <code>0x96</code> or <code>0xe9</code> usually mean Windows-1252/Latin-1 text; <code>0xff</code> at position 0 usually means UTF-16.",
        causes=[
            "A CSV or text file saved by Excel or an old Windows program in Windows-1252 (cp1252).",
            "A UTF-16 file (starts with bytes <code>0xff 0xfe</code>), common from PowerShell or some exports.",
            "Reading a binary file (image, zip, gzip) in text mode.",
            "Mixed encodings in one file.",
        ],
        fixes=[
            ("Open the file with the correct encoding", None,
             """
with open('data.csv', encoding='cp1252') as f:      # Excel / Windows text
    text = f.read()
# UTF-16:      encoding='utf-16'
# UTF-8 + BOM: encoding='utf-8-sig'
import pandas as pd
df = pd.read_csv('data.csv', encoding='cp1252')
"""),
            ("Detect the encoding", "Check with the <code>file</code> command, or with the charset-normalizer library.",
             """
file -I data.csv
python -m pip install charset-normalizer
normalizer data.csv
"""),
            ("Keep going past bad bytes", "If you only need most of the text, replace undecodable bytes instead of crashing.",
             """
open('data.csv', encoding='utf-8', errors='replace')
"""),
            ("Read binary files in binary mode", None, "with open('image.png', 'rb') as f:\n    data = f.read()"),
        ],
        faqs=[
            ("What does \"invalid start byte\" mean?", "That byte can't begin a UTF-8 character, so the data is in another encoding or isn't text."),
            ("Is latin-1 a safe fallback?", "latin-1 never raises an error because every byte maps to a character, but it can silently show the wrong characters. Prefer the real encoding."),
            ("How do I avoid this when saving CSV from Excel?", "Choose \"CSV UTF-8 (Comma delimited)\" in Excel's Save As dialog."),
        ],
        related=[("Base64 Encoder / Decoder", "/base64-encoder/"), ("JSON ↔ CSV Converter", "/json-csv-converter/")],
    ),
    dict(
        slug="ssl-certificate-verify-failed-unable-to-get-local-issuer-certificate",
        tool="curl", preset={"tool": "curl", "curlLang": "python"}, group="Python",
        h1="[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate",
        title="SSL: CERTIFICATE_VERIFY_FAILED Unable to Get Local Issuer Certificate — Fix | DevArmory",
        meta="Fix \"SSL: CERTIFICATE_VERIFY_FAILED unable to get local issuer certificate\" in Python, pip and requests on macOS, Linux, Windows and corporate proxies, without disabling verification.",
        summary="Python couldn't build a chain from the server's certificate to a trusted root certificate. Either your Python has no CA bundle, or something in between (a corporate proxy or antivirus) is presenting its own certificate.",
        causes=[
            "On macOS, the python.org installer's certificates were never installed.",
            "A corporate proxy or antivirus intercepts HTTPS with its own root certificate that Python doesn't trust.",
            "The server is misconfigured and doesn't send its intermediate certificate.",
            "An old <code>certifi</code> package with an outdated CA list.",
        ],
        fixes=[
            ("macOS: run the certificate installer", "Replace 3.12 with your Python version.",
             """
open "/Applications/Python 3.12/Install Certificates.command"
"""),
            ("Update certifi, or point Python at your company's CA", "Ask IT for the root certificate file (.pem) if you're behind a proxy.",
             """
python -m pip install --upgrade certifi
export REQUESTS_CA_BUNDLE=/path/to/company-root.pem   # requests
export SSL_CERT_FILE=/path/to/company-root.pem        # urllib, httpx
pip config set global.cert /path/to/company-root.pem  # pip
"""),
            ("Check if the server sends its full chain", "If <code>openssl</code> shows \"unable to get local issuer certificate\" from every machine, the server needs to be fixed.",
             """
openssl s_client -connect example.com:443 -servername example.com </dev/null
"""),
        ],
        faqs=[
            ("Can I just set verify=False?", "It makes the error go away by turning off HTTPS protection, which exposes you to interception. Use it only for a quick local test, never in production."),
            ("Why does curl work but Python doesn't?", "curl uses the operating system's certificate store; Python often uses its own bundle (certifi). Point Python at the same CA file."),
            ("Why does it only fail at work?", "Corporate networks often inspect HTTPS with their own root certificate. Add that certificate to Python's trust settings."),
        ],
        related=[("cURL to Python", "/curl-to-python/"), ("cURL to Code", "/curl-to-code/")],
    ),
    # ------------------------------------------------------ JavaScript & Node
    dict(
        slug="typeerror-cannot-read-properties-of-undefined-reading",
        tool="json", preset={"tool": "json"}, group="JavaScript & Node",
        h1="TypeError: Cannot read properties of undefined (reading '...')",
        title="TypeError: Cannot Read Properties of Undefined (Reading) — Fix | DevArmory",
        meta="Fix \"TypeError: Cannot read properties of undefined (reading 'map')\" and similar. Find which value is undefined, handle loading state, and use optional chaining safely.",
        summary="You accessed a property on something that is <code>undefined</code>. In <code>user.profile.name</code>, if <code>user.profile</code> is undefined, reading <code>.name</code> throws. The name in the message is the property you tried to read, not the undefined value.",
        causes=[
            "Data from an API hasn't arrived yet (first render in React, before <code>fetch</code> resolves).",
            "The API response has a different shape than you expected, for example <code>data.items</code> vs <code>data.results</code>.",
            "An array index past the end (<code>arr[5]</code> when there are 3 items).",
            "A typo in a property name, or a function that forgot to <code>return</code>.",
        ],
        fixes=[
            ("Log the real shape of the data", "Paste the logged JSON into the formatter above to see the exact structure.",
             """
console.log(JSON.stringify(data, null, 2));
"""),
            ("Guard with optional chaining and defaults", None,
             """
const name = user?.profile?.name ?? 'Unknown';
const items = data?.items ?? [];
items.map(i => i.id);
"""),
            ("Handle loading state in React", None,
             """
const [items, setItems] = useState([]);       // start with [] not undefined
if (!items.length) return <p>Loading…</p>;
return items.map(i => <Row key={i.id} {...i} />);
"""),
        ],
        faqs=[
            ("What does (reading 'map') mean?", "Your code called .map on a value that is undefined, so the array you expected doesn't exist yet or has a different name."),
            ("What's the difference with \"Cannot read properties of null\"?", "Same problem, but the value is null, often from document.querySelector or getElementById finding no element."),
            ("Is optional chaining always the right fix?", "It stops the crash, but if the value should always exist, find out why it's missing instead of hiding it."),
        ],
        related=[("JSON Formatter", "/json-formatter/"), ("JSON to TypeScript", "/json-to-typescript/"), ("TypeScript vs Zod", "/guides/typescript-vs-zod/")],
    ),
    dict(
        slug="cannot-use-import-statement-outside-a-module",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="JavaScript & Node",
        h1="SyntaxError: Cannot use import statement outside a module",
        title="Cannot Use Import Statement Outside a Module — Node, Jest & Browser Fix | DevArmory",
        meta="Fix \"SyntaxError: Cannot use import statement outside a module\" in Node.js, Jest, ts-node and the browser: \"type\": \"module\", .mjs, script type=module, and Jest transforms.",
        summary="The file uses ES module syntax (<code>import</code>/<code>export</code>), but it's being run as a CommonJS script or a classic browser script, which doesn't understand <code>import</code>.",
        causes=[
            "Node.js treats <code>.js</code> files as CommonJS unless <code>package.json</code> has <code>\"type\": \"module\"</code>.",
            "A browser <code>&lt;script&gt;</code> tag is missing <code>type=\"module\"</code>.",
            "Jest runs files as CommonJS and isn't transforming ESM code (yours or a dependency's).",
            "ts-node or TypeScript is compiling to CommonJS while the file is treated as ESM, or the reverse.",
        ],
        fixes=[
            ("Node.js: mark the project as ESM, or rename the file", None,
             """
// package.json
{ "type": "module" }
// or rename the file to .mjs
"""),
            ("Browser: load it as a module", None,
             """
<script type="module" src="/app.js"></script>
"""),
            ("Jest: transform ESM, or use require", "Make sure Babel or ts-jest transforms your files, and allow transforming ESM-only packages in node_modules.",
             """
// jest.config.js
module.exports = {
  transform: { '^.+\\\\.[jt]sx?$': 'babel-jest' },
  transformIgnorePatterns: ['/node_modules/(?!(some-esm-package)/)'],
};
"""),
        ],
        faqs=[
            ("Should I switch everything to ESM?", "For new Node projects, yes, it's the standard. Existing CommonJS projects can stay as they are and use dynamic import() for ESM-only packages."),
            ("What about \"require is not defined in ES module scope\"?", "That's the reverse: the file is ESM, so use import, or rename it to .cjs to keep require."),
            ("Why does a dependency cause this in Jest?", "Some packages ship only ESM. Jest skips transforming node_modules by default, so add that package to transformIgnorePatterns' exceptions."),
        ],
        related=[("JSON Validator (check package.json)", "/json-validator/")],
    ),
    dict(
        slug="javascript-heap-out-of-memory",
        tool="cheatsheets", preset={"tool": "cheatsheets"}, group="JavaScript & Node",
        h1="FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory",
        title="JavaScript Heap Out of Memory — Node.js Fix (max-old-space-size) | DevArmory",
        meta="Fix Node.js \"FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory\" in builds and scripts: raise --max-old-space-size, and find the real cause.",
        summary="Node.js used all of the memory its V8 engine is allowed for JavaScript objects and crashed. Large builds (webpack, Next.js, TypeScript, Angular) hit this, and so do scripts that load huge files or leak memory.",
        causes=[
            "A big production build with source maps on a machine or CI runner with little memory.",
            "Reading a large file or API response into memory all at once.",
            "A memory leak: arrays, caches or listeners that keep growing.",
            "An older Node version with a lower default heap limit.",
        ],
        fixes=[
            ("Raise the heap limit for this run", "The value is in MB. Keep it below the machine's real RAM.",
             """
NODE_OPTIONS=--max-old-space-size=4096 npm run build
# Windows PowerShell:
$env:NODE_OPTIONS="--max-old-space-size=4096"; npm run build
"""),
            ("Set it permanently for a script", None,
             """
// package.json
"scripts": { "build": "node --max-old-space-size=4096 ./node_modules/.bin/vite build" }
"""),
            ("Stream large data instead of loading it all", None,
             """
import { createReadStream } from 'node:fs';
import readline from 'node:readline';
for await (const line of readline.createInterface({ input: createReadStream('big.ndjson') })) {
  handle(JSON.parse(line));
}
"""),
        ],
        faqs=[
            ("How much memory should I give Node?", "4096 MB fixes most builds. Don't set it higher than the RAM on the machine or CI runner, or the OS will kill the process instead."),
            ("It only fails in CI. Why?", "CI runners often have 2–7 GB of RAM shared with other steps. Raise the limit, turn off production source maps, or use a bigger runner."),
            ("How do I find a memory leak?", "Run node --inspect, open chrome://inspect, and compare heap snapshots over time to see which objects keep growing."),
        ],
        related=[("JSON Minifier", "/json-minifier/")],
    ),
    dict(
        slug="objects-are-not-valid-as-a-react-child",
        tool="json", preset={"tool": "json"}, group="JavaScript & Node",
        h1="Error: Objects are not valid as a React child (found: object with keys {...})",
        title="Objects Are Not Valid as a React Child — Cause & Fix | DevArmory",
        meta="Fix React \"Objects are not valid as a React child (found: object with keys ...)\". Render a property instead of the whole object, map arrays, format dates, and await promises.",
        summary="You put a plain object (or a Promise or Date) directly inside JSX. React can render strings, numbers, elements and arrays of those, but it doesn't know how to show a whole object.",
        causes=[
            "Rendering <code>{user}</code> instead of <code>{user.name}</code>.",
            "Rendering an API response object, or an error object, directly.",
            "Rendering a <code>Date</code> object instead of a formatted string.",
            "An async component or function returned a Promise that ended up in JSX.",
        ],
        fixes=[
            ("Render a property, or map the array", None,
             """
<p>{user.name}</p>
<ul>{items.map(i => <li key={i.id}>{i.title}</li>)}</ul>
"""),
            ("Format dates and show objects as text for debugging", None,
             """
<span>{createdAt.toLocaleDateString()}</span>
<pre>{JSON.stringify(data, null, 2)}</pre>
"""),
            ("Await data before rendering", "Fetch in an effect or a data library and store the result in state, instead of rendering the Promise.",
             """
const [data, setData] = useState(null);
useEffect(() => { fetch('/api').then(r => r.json()).then(setData); }, []);
"""),
        ],
        faqs=[
            ("What do the keys in the message tell me?", "They're the object's keys, such as {id, name, email}. Search your JSX for where that object is rendered."),
            ("Why does it happen with error messages?", "Rendering {error} puts the Error object in JSX. Use {error.message} instead."),
            ("Can I render an object as JSON?", "Yes, for debugging: {JSON.stringify(obj)} turns it into a string React can render."),
        ],
        related=[("JSON Formatter", "/json-formatter/"), ("JSON to TypeScript", "/json-to-typescript/")],
    ),
    dict(
        slug="typeerror-failed-to-fetch",
        tool="curl", preset={"tool": "curl", "curlLang": "fetch"}, group="JavaScript & Node",
        h1="TypeError: Failed to fetch",
        title="TypeError: Failed to Fetch — Causes (CORS, Network, HTTPS) & Fixes | DevArmory",
        meta="Fix JavaScript \"TypeError: Failed to fetch\" (\"NetworkError when attempting to fetch resource\" in Firefox). Check CORS, mixed content, server down, ad blockers and wrong URLs.",
        summary="The browser couldn't complete the request at all, so there's no response and no status code. The real reason is hidden for security, but the DevTools Console and Network tab show it.",
        causes=[
            "A CORS error: the server didn't send <code>Access-Control-Allow-Origin</code> for your site.",
            "Mixed content: an HTTPS page calling an <code>http://</code> API.",
            "The server is down, the URL or port is wrong, or DNS fails.",
            "An ad blocker or browser extension blocked the request.",
            "An invalid or self-signed certificate on the API.",
        ],
        fixes=[
            ("Read the real error in DevTools", "Open the Console and Network tabs. The failed request shows CORS, blocked:mixed-content, ERR_CONNECTION_REFUSED or ERR_BLOCKED_BY_CLIENT."),
            ("Test the same request outside the browser", "If curl works, the server is fine and the problem is CORS, mixed content or an extension.",
             """
curl -i https://api.example.com/items
"""),
            ("Fix CORS on the server", None,
             """
// Express
import cors from 'cors';
app.use(cors({ origin: 'https://your-site.com' }));
"""),
        ],
        faqs=[
            ("Why don't I get a status code?", "Failed to fetch means no response reached your code. Anything with a status code, even 500, resolves the fetch promise instead."),
            ("Does Failed to fetch always mean CORS?", "No. CORS is common, but a server that's down, a wrong URL, mixed content and ad blockers give the same message."),
            ("Why does it work in Postman?", "Postman isn't a browser, so CORS and mixed-content rules don't apply."),
        ],
        related=[("cURL to Fetch", "/curl-to-fetch/"), ("CORS error fix", "/errors/cors-no-access-control-allow-origin-header/")],
    ),
    # ------------------------------------------------------------------ Git
    dict(
        slug="git-fatal-not-a-git-repository",
        tool="git", preset={"tool": "git"},
        h1="fatal: not a git repository (or any of the parent directories): .git",
        title="fatal: not a git repository (or any of the parent directories) — Fix | DevArmory",
        meta="Fix \"fatal: not a git repository (or any of the parent directories): .git\". You're in the wrong folder, the repo was never initialized, or .git is missing. How to check and fix each.",
        summary="Git looked in the current folder and every parent folder for a <code>.git</code> directory and didn't find one, so it doesn't know which repository you mean.",
        causes=[
            "You're in the wrong folder, often the parent of the project you cloned.",
            "The project was downloaded as a ZIP, so it has no <code>.git</code> folder.",
            "The repository was never initialized with <code>git init</code>.",
            "The <code>.git</code> folder was deleted, or <code>GIT_DIR</code> points somewhere else.",
        ],
        fixes=[
            ("Check where you are", None,
             """
pwd
ls -la            # look for .git
cd my-project     # move into the cloned folder
"""),
            ("Start a new repository", None,
             """
git init
git add .
git commit -m "Initial commit"
"""),
            ("Connect a ZIP download to its remote", None,
             """
git init
git remote add origin https://github.com/user/repo.git
git fetch origin
git reset --mixed origin/main
"""),
        ],
        faqs=[
            ("Why can't I see the .git folder?", "It's hidden. Use ls -la in a terminal, or show hidden files in Finder (Cmd+Shift+.) or Explorer."),
            ("I get this inside Docker or CI. Why?", "The .git folder wasn't copied into the image (it's often in .dockerignore) or the CI checkout was shallow or skipped."),
            ("Does git init delete my files?", "No. It only creates an empty .git folder; your files stay as they are."),
        ],
        related=[("Git Cheat Sheet", "/git-cheat-sheet/")],
    ),
    dict(
        slug="git-error-src-refspec-main-does-not-match-any",
        tool="git", preset={"tool": "git"},
        h1="error: src refspec main does not match any",
        title="error: src refspec main does not match any — Git Push Fix | DevArmory",
        meta="Fix git \"error: src refspec main does not match any\" (or master). There's no commit yet, or your branch has a different name. How to check and push correctly.",
        summary="You asked Git to push a branch called <code>main</code> (or <code>master</code>), but no local branch by that name exists, usually because nothing has been committed yet or the branch has another name.",
        causes=[
            "No commit has been made yet, so the branch doesn't exist.",
            "Your local branch is <code>master</code> but you pushed <code>main</code>, or the other way round.",
            "A typo or wrong case in the branch name.",
        ],
        fixes=[
            ("Make the first commit, then push", None,
             """
git add .
git commit -m "Initial commit"
git push -u origin main
"""),
            ("Check the branch name and push that", None,
             """
git branch            # the * marks your current branch
git push -u origin master
"""),
            ("Rename master to main", None,
             """
git branch -M main
git push -u origin main
"""),
        ],
        faqs=[
            ("Why does Git create master but GitHub uses main?", "Older Git versions default to master. Set your default with git config --global init.defaultBranch main."),
            ("I committed but still get the error. Why?", "Check git log. If the commit failed (for example no user.email set), there's still no branch."),
            ("What is a refspec?", "It's the source:destination pair Git pushes, like main:main. \"src refspec main\" means the source branch main wasn't found locally."),
        ],
        related=[("Git Cheat Sheet", "/git-cheat-sheet/")],
    ),
    dict(
        slug="git-support-for-password-authentication-was-removed",
        tool="git", preset={"tool": "git"},
        h1="remote: Support for password authentication was removed on August 13, 2021",
        title="GitHub: Support for Password Authentication Was Removed — Fix (Token or SSH) | DevArmory",
        meta="Fix GitHub \"Support for password authentication was removed\" and \"Authentication failed\". Use a personal access token, GitHub CLI or SSH keys, and clear old saved passwords.",
        summary="GitHub no longer accepts your account password for Git over HTTPS. You need a personal access token, the GitHub CLI's login, or SSH keys.",
        causes=[
            "Typing your GitHub account password when Git asks for a password.",
            "An old password saved in macOS Keychain, Windows Credential Manager or a credential helper.",
            "Scripts or CI that embed a username and password in the remote URL.",
        ],
        fixes=[
            ("Easiest: log in with the GitHub CLI", "It creates a token and configures Git for you.",
             """
gh auth login
gh auth setup-git
"""),
            ("Or use a personal access token as the password", "Create a token in GitHub Settings > Developer settings > Personal access tokens, then paste it when Git asks for a password. Clear the old saved password first.",
             """
# macOS: remove the old entry
printf "protocol=https\\nhost=github.com\\n" | git credential-osxkeychain erase
# Windows: Control Panel > Credential Manager > remove github.com
"""),
            ("Or switch the remote to SSH", None,
             """
git remote set-url origin git@github.com:user/repo.git
ssh -T git@github.com
"""),
        ],
        faqs=[
            ("Which token permissions do I need?", "For a fine-grained token, give it Contents: Read and write on the repositories you push to. For a classic token, the repo scope."),
            ("Why does Git keep using my old password?", "A credential helper saved it. Remove the github.com entry from your keychain or credential manager, then try again."),
            ("Is SSH better than a token?", "Both are secure. SSH avoids token expiry; tokens work through firewalls that block port 22."),
        ],
        related=[("Git Cheat Sheet", "/git-cheat-sheet/"), ("Permission denied (publickey)", "/errors/ssh-permission-denied-publickey/")],
    ),
    # ------------------------------------------------------------- HTTP
    dict(
        slug="err-too-many-redirects",
        tool="httpstatus", preset={"tool": "httpstatus", "httpQuery": "301"}, group="HTTP & CORS",
        h1="ERR_TOO_MANY_REDIRECTS: This page isn't working — redirected you too many times",
        title="ERR_TOO_MANY_REDIRECTS — Fix a Redirect Loop (Cloudflare, WordPress, nginx) | DevArmory",
        meta="Fix \"ERR_TOO_MANY_REDIRECTS\" / \"redirected you too many times\". Trace the loop with curl, then fix the usual causes: Cloudflare Flexible SSL, HTTP/HTTPS or www rules, and WordPress URLs.",
        summary="The page redirects to a URL that redirects back (directly or through several steps), so the browser gives up after about 20 redirects.",
        causes=[
            "Cloudflare SSL set to <strong>Flexible</strong> while the origin server also forces HTTPS: Cloudflare requests HTTP, the server redirects to HTTPS, forever.",
            "Conflicting www and non-www rules (one sends www → bare domain, another sends it back).",
            "WordPress Site Address and WordPress Address disagree with the server's redirect.",
            "An app behind a proxy that doesn't trust <code>X-Forwarded-Proto</code>, so it thinks every request is HTTP.",
            "A stale cookie or cached 301 in the browser.",
        ],
        fixes=[
            ("Trace the loop", "Each Location header shows where the next hop goes; look for the URL that repeats.",
             """
curl -sIL https://example.com | grep -iE '^(HTTP|location)'
"""),
            ("Cloudflare: use Full (strict) SSL", "SSL/TLS > Overview > Full (strict). This requires a valid certificate on the origin (a free Cloudflare Origin Certificate works)."),
            ("nginx: redirect HTTP to HTTPS only once", None,
             """
server {
    listen 80;
    server_name example.com www.example.com;
    return 301 https://example.com$request_uri;
}
"""),
        ],
        faqs=[
            ("Why does it work in a private window?", "Your normal browser has a cached 301 or a cookie that triggers the loop. Clear cookies and cache for that site."),
            ("How do I fix it in WordPress?", "Make the Site Address and WordPress Address the same scheme and host (Settings > General, or WP_HOME and WP_SITEURL in wp-config.php)."),
            ("Do redirect loops hurt SEO?", "Yes. Google can't reach the page, so it drops out of the index until the loop is fixed."),
        ],
        related=[("301 Moved Permanently", "/http-status-codes/301-moved-permanently/"), ("301 vs 302", "/guides/http-301-vs-302/")],
    ),
    dict(
        slug="nginx-504-gateway-time-out-upstream-timed-out",
        tool="httpstatus", preset={"tool": "httpstatus", "httpQuery": "504"}, group="HTTP & CORS",
        h1="504 Gateway Time-out — upstream timed out (110: Connection timed out) while reading response header from upstream",
        title="nginx 504 Gateway Time-out: upstream timed out (110) — Fix | DevArmory",
        meta="Fix nginx \"504 Gateway Time-out\" and \"upstream timed out (110: Connection timed out) while reading response header from upstream\". Find the slow request, then raise proxy timeouts if needed.",
        summary="nginx forwarded the request to your app (the upstream) and waited, by default 60 seconds, without getting a response, so it gave up and returned 504.",
        causes=[
            "A slow endpoint: a long database query, report or external API call.",
            "The app is overloaded, out of workers, or stuck.",
            "A long upload or export that legitimately takes more than 60 seconds.",
            "Network or firewall problems between nginx and the upstream.",
        ],
        fixes=[
            ("Find the slow request", "The nginx error log shows which URL timed out; time it directly against the app.",
             """
sudo tail -f /var/log/nginx/error.log
curl -o /dev/null -s -w '%{time_total}\\n' http://127.0.0.1:3000/slow-endpoint
"""),
            ("Raise the timeouts if the request is meant to be long", None,
             """
location /api/ {
    proxy_pass http://127.0.0.1:3000;
    proxy_connect_timeout 10s;
    proxy_send_timeout    300s;
    proxy_read_timeout    300s;
}
# PHP-FPM: fastcgi_read_timeout 300s;
"""),
            ("Move long work out of the request", "Return 202 Accepted with a job ID and process it in a background worker, so no request needs minutes."),
        ],
        faqs=[
            ("What's the difference between 502 and 504?", "502 means the upstream sent an invalid response or refused the connection. 504 means it didn't answer in time."),
            ("Does raising proxy_read_timeout fix it?", "Only if the request is supposed to be slow. If the app is stuck or overloaded, it just makes users wait longer."),
            ("Are there other timeouts to change?", "Yes: the app server (Gunicorn --timeout, PHP max_execution_time), and any load balancer or CDN in front, such as Cloudflare's 100-second limit."),
        ],
        related=[("504 Gateway Timeout", "/http-status-codes/504-gateway-timeout/"), ("502 vs 503 vs 504", "/guides/http-502-vs-503-vs-504/")],
    ),
    # ------------------------------------------------------------------ SQL
    dict(
        slug="mysql-error-1045-access-denied-for-user",
        tool="sql", preset={"tool": "sql"}, group="SQL",
        h1="ERROR 1045 (28000): Access denied for user 'root'@'localhost' (using password: YES)",
        title="MySQL ERROR 1045 (28000): Access Denied for User — Fix | DevArmory",
        meta="Fix MySQL \"ERROR 1045 (28000): Access denied for user 'root'@'localhost'\". Wrong password, wrong host, or auth_socket on Ubuntu. How to check users and reset the root password.",
        summary="MySQL rejected the login. The combination of user, host and password didn't match an account, or that account uses a different authentication method.",
        causes=[
            "Wrong password, or <code>using password: NO</code> when the account needs one.",
            "The account exists for a different host: <code>'app'@'localhost'</code> is not the same account as <code>'app'@'%'</code>.",
            "On Ubuntu and Debian, root uses <code>auth_socket</code>, so it only works with <code>sudo mysql</code>, not a password.",
            "Connecting to <code>127.0.0.1</code> (TCP) vs <code>localhost</code> (socket) matches a different account.",
        ],
        fixes=[
            ("Log in as root via sudo and check the accounts", None,
             """
sudo mysql
SELECT user, host, plugin FROM mysql.user;
"""),
            ("Create an app user (don't use root in apps)", None,
             """
CREATE USER 'app'@'localhost' IDENTIFIED BY 'a-strong-password';
GRANT ALL PRIVILEGES ON mydb.* TO 'app'@'localhost';
FLUSH PRIVILEGES;
"""),
            ("Set a password for root, if you need one", "This switches root from auth_socket to password login on MySQL 8.",
             """
ALTER USER 'root'@'localhost' IDENTIFIED WITH caching_sha2_password BY 'new-password';
"""),
        ],
        faqs=[
            ("What does \"using password: NO\" mean?", "The client didn't send a password at all. Add -p to the mysql command or set the password in your app's config."),
            ("Why does sudo mysql work but mysql -u root -p doesn't?", "Root uses the auth_socket plugin, which logs you in by your Linux user instead of a password."),
            ("I forgot the root password. What now?", "Use sudo mysql if root uses auth_socket. Otherwise restart MySQL with --skip-grant-tables, reset the password with ALTER USER, and restart normally."),
        ],
        related=[("SQL Formatter", "/sql-formatter/")],
    ),
    dict(
        slug="postgres-error-relation-does-not-exist",
        tool="sql", preset={"tool": "sql"}, group="SQL",
        h1="ERROR: relation \"users\" does not exist",
        title="PostgreSQL ERROR: relation does not exist — Causes & Fix | DevArmory",
        meta="Fix PostgreSQL \"ERROR: relation ... does not exist\". Case-sensitive quoted names, wrong schema or search_path, wrong database, or migrations that never ran.",
        summary="PostgreSQL can't find a table (or view or sequence) with that exact name in the schemas it searches. The table may exist, but under different capitalization, in another schema, or in another database.",
        causes=[
            "The table was created with quotes and capital letters (<code>\"Users\"</code>), but you query <code>users</code>; unquoted names are folded to lowercase.",
            "The table is in another schema (for example <code>app.users</code>) that isn't in your <code>search_path</code>.",
            "You're connected to a different database than the one with the table.",
            "Migrations haven't run on this environment yet.",
        ],
        fixes=[
            ("Find where the table really is", None,
             """
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_name ILIKE 'users';
SELECT current_database(), current_schema();
"""),
            ("Use the exact name and schema", None,
             """
SELECT * FROM "Users";          -- created with quotes and capitals
SELECT * FROM app.users;        -- in another schema
SET search_path TO app, public;
"""),
            ("Run your migrations", None,
             """
npx prisma migrate deploy
# or: python manage.py migrate / rails db:migrate / alembic upgrade head
"""),
        ],
        faqs=[
            ("Why does Postgres care about capital letters?", "Unquoted identifiers are converted to lowercase. A table created as \"Users\" with quotes must always be referenced with quotes and the same case."),
            ("The table shows in pgAdmin but my app can't find it. Why?", "The app is probably connected to another database or uses a different schema or user. Compare current_database() and search_path in both."),
            ("Can permissions cause this error?", "Usually permissions give \"permission denied for table\". But if the user lacks USAGE on a schema, tables in it can appear not to exist."),
        ],
        related=[("SQL Formatter", "/sql-formatter/"), ("INNER JOIN vs LEFT JOIN", "/guides/sql-inner-join-vs-left-join/")],
    ),
]
