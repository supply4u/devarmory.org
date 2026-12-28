#!/usr/bin/env python3
"""Generate 4 additional tools (GZIP, List Comparer, Color Blindness Simulator, Image Converter/Compressor)."""
from pathlib import Path
import html
import re

from generate_tools_wave5 import PUBLIC, SHELL

TOOLS_W6 = [
    ("gzip-compress", "GZIP Compress & Decompress", "Compress text to Base64-encoded GZIP or decompress GZIP Base64 payloads locally in your browser.",
     """<div class="tool-card da-grid">
       <div class="da-row">
         <button id="btnC" class="btn-primary">Compress (Text → GZIP Base64)</button>
         <button id="btnD" class="btn-header">Decompress (GZIP Base64 → Text)</button>
         <span id="meta" style="color:var(--text-muted);font-size:0.85rem;"></span>
       </div>
       <textarea id="inp" class="da-area" placeholder="Enter plain text to compress, or Base64 GZIP string to decompress...">{"service":"devarmory","offline":true,"items":[1,2,3,4,5]}</textarea>
       <textarea id="out" class="da-area" readonly placeholder="Output..."></textarea>
     </div>""",
     """async function compressText(str) {
       const cs = new CompressionStream("gzip");
       const writer = cs.writable.getWriter();
       writer.write(new TextEncoder().encode(str));
       writer.close();
       const buf = new Uint8Array(await new Response(cs.readable).arrayBuffer());
       let bin = "";
       buf.forEach(b => bin += String.fromCharCode(b));
       return { b64: btoa(bin), bytes: buf.length };
     }
     async function decompressB64(b64) {
       const bin = atob(b64.trim());
       const bytes = Uint8Array.from(bin, c => c.charCodeAt(0));
       const ds = new DecompressionStream("gzip");
       const writer = ds.writable.getWriter();
       writer.write(bytes);
       writer.close();
       const buf = await new Response(ds.readable).arrayBuffer();
       return new TextDecoder().decode(buf);
     }
     async function doCompress() {
       try {
         const rawLen = new TextEncoder().encode(inp.value).length;
         const { b64, bytes } = await compressText(inp.value);
         out.value = b64;
         meta.textContent = `${rawLen} B → ${bytes} B gzip (${b64.length} Base64 chars)`;
       } catch (e) { out.value = "Error: " + e.message; }
     }
     async function doDecompress() {
       try {
         const txt = await decompressB64(inp.value);
         out.value = txt;
         meta.textContent = `Decompressed to ${txt.length} chars`;
       } catch (e) { out.value = "Invalid GZIP Base64: " + e.message; }
     }
     btnC.onclick = doCompress; btnD.onclick = doDecompress; doCompress();"""),

    ("list-comparer", "List Comparer & Set Diff", "Compare two line-separated lists to find common items, differences, and a deduplicated union.",
     """<div class="tool-card da-grid">
       <div class="da-row">
         <label style="display:flex;align-items:center;gap:6px;font-size:0.88rem;"><input id="ci" type="checkbox" /> Case-insensitive</label>
         <label style="display:flex;align-items:center;gap:6px;font-size:0.88rem;"><input id="tr" type="checkbox" checked /> Trim whitespace</label>
         <span id="stats" style="color:var(--accent-cyan);font-size:0.85rem;"></span>
       </div>
       <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;">
         <div><div style="font-size:0.8rem;color:var(--text-muted);margin-bottom:6px;">List A</div><textarea id="la" class="da-area">alpha\nbeta\ngamma\ndelta</textarea></div>
         <div><div style="font-size:0.8rem;color:var(--text-muted);margin-bottom:6px;">List B</div><textarea id="lb" class="da-area">beta\ndelta\nepsilon\nzeta</textarea></div>
       </div>
       <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;">
         <div><div style="font-size:0.8rem;color:var(--accent-cyan);margin-bottom:6px;">In Both (A ∩ B)</div><textarea id="both" class="da-area" readonly></textarea></div>
         <div><div style="font-size:0.8rem;color:var(--accent-cyan);margin-bottom:6px;">Only in A (A − B)</div><textarea id="onlyA" class="da-area" readonly></textarea></div>
         <div><div style="font-size:0.8rem;color:var(--accent-cyan);margin-bottom:6px;">Only in B (B − A)</div><textarea id="onlyB" class="da-area" readonly></textarea></div>
         <div><div style="font-size:0.8rem;color:var(--accent-cyan);margin-bottom:6px;">Unique Union (A ∪ B)</div><textarea id="union" class="da-area" readonly></textarea></div>
       </div>
     </div>""",
     """function parseList(txt) {
       return txt.split(/\\r?\\n/).map(s => tr.checked ? s.trim() : s).filter(Boolean);
     }
     function norm(s) { return ci.checked ? s.toLowerCase() : s; }
     function run() {
       const A = parseList(la.value), B = parseList(lb.value);
       const mapA = new Map(), mapB = new Map();
       A.forEach(x => { const k = norm(x); if (!mapA.has(k)) mapA.set(k, x); });
       B.forEach(x => { const k = norm(x); if (!mapB.has(k)) mapB.set(k, x); });
       const resBoth = [], resA = [], resB = [], resU = [];
       const seen = new Set();
       for (const [k, v] of mapA) {
         if (mapB.has(k)) resBoth.push(v); else resA.push(v);
         seen.add(k); resU.push(v);
       }
       for (const [k, v] of mapB) {
         if (!mapA.has(k)) resB.push(v);
         if (!seen.has(k)) { seen.add(k); resU.push(v); }
       }
       both.value = resBoth.join("\\n");
       onlyA.value = resA.join("\\n");
       onlyB.value = resB.join("\\n");
       union.value = resU.join("\\n");
       stats.textContent = `Both: ${resBoth.length} | Only A: ${resA.length} | Only B: ${resB.length} | Union: ${resU.length}`;
     }
     [la, lb, ci, tr].forEach(el => el.oninput = run); run();"""),

    ("color-blindness-simulator", "Color Blindness Simulator", "Preview how any hex color appears under Protanopia, Deuteranopia, Tritanopia, and Achromatopsia.",
     """<div class="tool-card da-grid">
       <div class="da-row">
         <input id="pick" type="color" value="#3b82f6" style="width:52px;height:40px;border:none;background:none;cursor:pointer;" />
         <input id="hex" class="da-input" style="width:160px;" value="#3b82f6" />
       </div>
       <div id="swatches" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;"></div>
     </div>""",
     """const MATRICES = {
       "Normal Vision": [1,0,0, 0,1,0, 0,0,1],
       "Protanopia (No Red)": [0.567,0.433,0, 0.558,0.442,0, 0,0.242,0.758],
       "Deuteranopia (No Green)": [0.625,0.375,0, 0.700,0.300,0, 0,0.300,0.700],
       "Tritanopia (No Blue)": [0.950,0.050,0, 0,0.433,0.567, 0,0.475,0.525],
       "Achromatopsia (Mono)": [0.299,0.587,0.114, 0.299,0.587,0.114, 0.299,0.587,0.114],
     };
     function hexToRgb(h) {
       const m = h.replace("#","").match(/^([0-9a-f]{6})$/i);
       if (!m) return null;
       const n = parseInt(m[1], 16);
       return [(n>>16)&255, (n>>8)&255, n&255];
     }
     const toHex = ([r,g,b]) => "#" + [r,g,b].map(v => Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,"0")).join("");
     function apply(rgb, m) {
       return [
         rgb[0]*m[0] + rgb[1]*m[1] + rgb[2]*m[2],
         rgb[0]*m[3] + rgb[1]*m[4] + rgb[2]*m[5],
         rgb[0]*m[6] + rgb[1]*m[7] + rgb[2]*m[8],
       ];
     }
     function run(fromPick) {
       if (fromPick) hex.value = pick.value;
       const rgb = hexToRgb(hex.value.trim());
       if (!rgb) return;
       pick.value = toHex(rgb);
       swatches.innerHTML = Object.entries(MATRICES).map(([name, mat]) => {
         const outHex = toHex(apply(rgb, mat));
         return `<div style="border:1px solid var(--border-subtle);border-radius:10px;overflow:hidden;background:rgba(15,23,42,0.5);">
           <div style="height:68px;background:${outHex};"></div>
           <div style="padding:10px;"><div style="font-weight:700;font-size:0.9rem;">${name}</div><code style="color:var(--accent-cyan);font-size:0.85rem;">${outHex}</code></div>
         </div>`;
       }).join("");
     }
     pick.oninput = () => run(true); hex.oninput = () => run(false); run(false);"""),

    ("image-converter-compressor", "Image Converter & Compressor", "Convert and compress PNG, JPEG, and WebP images locally using HTML5 Canvas — zero uploads.",
     """<div class="tool-card da-grid">
       <div class="da-row">
         <input id="file" type="file" accept="image/*" class="da-input" style="max-width:300px;" />
         <select id="fmt" class="da-input" style="width:150px;">
           <option value="image/webp">WebP</option>
           <option value="image/jpeg">JPEG</option>
           <option value="image/png">PNG</option>
         </select>
         <label style="display:flex;align-items:center;gap:8px;font-size:0.88rem;">Quality <input id="qual" type="range" min="10" max="100" value="82" /><span id="qVal">82%</span></label>
         <a id="dl" class="btn-primary" style="text-decoration:none;display:none;" download="converted">Download</a>
       </div>
       <div id="info" style="color:var(--accent-cyan);font-size:0.9rem;">Select an image file (or preview the built-in sample canvas) to convert &amp; compress locally.</div>
       <canvas id="cv" style="max-width:100%;border-radius:10px;border:1px solid var(--border-subtle);background:#0f172a;"></canvas>
     </div>""",
     """let loadedImg = null, origBytes = 0;
     function drawSample() {
       cv.width = 480; cv.height = 180;
       const ctx = cv.getContext("2d");
       const g = ctx.createLinearGradient(0, 0, 480, 180);
       g.addColorStop(0, "#1d4ed8"); g.addColorStop(1, "#0ea5e9");
       ctx.fillStyle = g; ctx.fillRect(0, 0, 480, 180);
       ctx.fillStyle = "#ffffff"; ctx.font = "bold 24px sans-serif";
       ctx.fillText("DevArmory Local Image Tool", 24, 96);
       exportImg();
     }
     function exportImg() {
       const mime = fmt.value;
       const q = (+qual.value) / 100;
       qVal.textContent = qual.value + "%";
       cv.toBlob(blob => {
         if (!blob) return;
         const ext = mime.split("/")[1];
         dl.href = URL.createObjectURL(blob);
         dl.download = `devarmory-converted.${ext}`;
         dl.style.display = "inline-flex";
         const kb = (blob.size / 1024).toFixed(1);
         info.textContent = origBytes
           ? `Original: ${(origBytes/1024).toFixed(1)} KB → Output (${ext.toUpperCase()}): ${kb} KB`
           : `Sample Canvas Output (${ext.toUpperCase()}): ${kb} KB`;
       }, mime, q);
     }
     file.onchange = () => {
       const f = file.files[0]; if (!f) return;
       origBytes = f.size;
       const img = new Image();
       img.onload = () => {
         cv.width = img.naturalWidth; cv.height = img.naturalHeight;
         cv.getContext("2d").drawImage(img, 0, 0);
         exportImg();
       };
       img.src = URL.createObjectURL(f);
     };
     fmt.onchange = exportImg; qual.oninput = exportImg; drawSample();"""),
]

for slug, title, desc, body, script in TOOLS_W6:
    d = PUBLIC / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(
        SHELL.format(title=html.escape(title), heading=html.escape(title), desc=html.escape(desc), slug=slug, body=body, script=script),
        encoding="utf-8",
    )

skip = {"about", "contact", "cookies", "privacy", "s4u-apps", "tools"}
all_dirs = sorted([p.name for p in PUBLIC.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name not in skip])
cards_html = "\n".join(
    f'<a class="tool-card" href="/{html.escape(name)}/" style="text-decoration:none;color:inherit;display:block;"><div class="card-title">{html.escape(name.replace("-", " ").title())}</div><div style="color:var(--text-muted);font-size:0.85rem;margin-top:6px;">/{html.escape(name)}/ →</div></a>'
    for name in all_dirs
)
(PUBLIC / "tools" / "index.html").write_text(
    SHELL.format(
        title=f"All {len(all_dirs)} Developer Tools & References",
        heading=f"All {len(all_dirs)} Developer Tools & References",
        desc="Browse every offline-ready developer tool, converter, and reference sheet on DevArmory.",
        slug="tools",
        body=f'''<section class="tool-card" style="margin-bottom:18px;">
          <div class="card-title">About DevArmory &amp; Privacy</div>
          <p style="margin:8px 0 0;color:var(--text-muted);line-height:1.6;">DevArmory is a suite of {len(all_dirs)} free developer utilities and reference sheets built for everyday coding workflows—formatting, converting, validating, debugging, and encoding data in seconds. Every tool runs 100% locally in your browser memory, so your JSON, JWTs, keys, and configs stay on your device and are never uploaded to external servers.</p>
        </section>
        <div class="hub-pills" id="hubCatPills" style="min-height:40px;margin-bottom:12px;"></div>
        <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:12px;margin:8px 0 14px;">
          <div id="hubCountLabel" style="font-size:0.85rem;color:var(--text-muted);font-weight:600;">Showing all tools</div>
          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:10px;flex:1;justify-content:flex-end;">
            <input type="text" class="text-field" id="hubSearchInput" style="flex:1;min-width:220px;max-width:380px;padding:7px 12px;font-size:0.85rem;border-radius:8px;" placeholder="Filter {len(all_dirs)} tools (e.g. json, cidr, sql)..." aria-label="Filter all DevArmory tools">
            <div style="display:flex;align-items:center;gap:8px;">
              <label for="hubSortSelect" style="font-size:0.8rem;color:var(--text-muted);font-weight:600;">Sort:</label>
              <select id="hubSortSelect" class="text-field" style="padding:7px 12px;font-size:0.85rem;border-radius:8px;width:auto;">
                <option value="category">By Category (New First)</option>
                <option value="newest">Newest First</option>
                <option value="az">A → Z</option>
                <option value="za">Z → A</option>
              </select>
            </div>
          </div>
        </div>
        <div class="hub-grid" id="hubToolsGrid"></div>''',
        script="",
    ).replace(
        "</body>",
        '  <script src="/tools-catalog.js?v=1.1" defer></script>\n  <script src="/tools-v2.js?v=2.9" defer></script>\n  <script src="/enhancements.js?v=7" defer></script>\n  </body>',
    ),
    encoding="utf-8",
)

sm_path = PUBLIC / "sitemap.xml"
sm_text = sm_path.read_text(encoding="utf-8")
existing = set(re.findall(r"<loc>([^<]+)</loc>", sm_text))
new_entries = [f"  <url><loc>https://devarmory.org/{name}/</loc></url>" for name in [*all_dirs, "tools", "extensions"] if f"https://devarmory.org/{name}/" not in existing]
if new_entries:
    sm_text = sm_text.replace("</urlset>", "\n".join(new_entries) + "\n</urlset>")
    sm_path.write_text(sm_text, encoding="utf-8")

print(f"Wave 6 complete. Total tool/ref dirs: {len(all_dirs)}. Added {len(new_entries)} sitemap URLs.")
