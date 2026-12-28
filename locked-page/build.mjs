// Builds public/locked/index.html and public/locked/.htaccess.
// Run after changing anything in this folder or the JSON converters in public/app.js:
//   node locked-page/build.mjs
// Always upload BOTH files together: the rule in .htaccess holds fingerprints of the page's code.
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const pub = path.join(here, '..', 'public');
const read = (f) => fs.readFileSync(path.join(here, f), 'utf8').trim();
const app = fs.readFileSync(path.join(pub, 'app.js'), 'utf8');

// The same converters the main site uses, so results always match.
const start = app.indexOf('  function inferShape(samples)');
const zod = app.indexOf('  function jsonToZod(');
const end = app.indexOf('\n  }\n', zod) + 5;
if (start < 0 || zod < start || end < zod) throw new Error('Could not find the converters in app.js');
const worker = `'use strict';\n${app.slice(start, end)}\n${read('worker.js')}`;

const safe = (s) => s.replace(/<\/(script)/gi, '<\\/$1').replace(/<!--/g, '<\\!--');
const script = safe(`const WORKER_SOURCE = ${JSON.stringify(worker)};\n${read('page.js')}`);
const style = read('style.css');
const hash = (s) => `'sha256-${createHash('sha256').update(s, 'utf8').digest('base64')}'`;

const rules = ["default-src 'none'", `script-src ${hash(script)}`, `style-src ${hash(style)}`, 'worker-src blob:',
  'img-src data:', "connect-src 'none'", "form-action 'none'", "base-uri 'none'"];
const meta = rules.join('; ');
const header = [...rules, "frame-ancestors 'none'"].join('; ');
const icon = 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(pub, 'icon.svg')).toString('base64');
const values = { META_CSP: meta, SHOWN_CSP: header.replaceAll('; ', ';\n'), ICON: icon, STYLE: style, SCRIPT: script };
const html = read('page.html').replace(/\{\{(\w+)\}\}/g, (_, k) => values[k]) + '\n';

fs.mkdirSync(path.join(pub, 'locked'), { recursive: true });
fs.writeFileSync(path.join(pub, 'locked', 'index.html'), html);
fs.writeFileSync(path.join(pub, 'locked', '.htaccess'), `# Made by locked-page/build.mjs. Upload together with index.html.
<IfModule mod_headers.c>
  Header always set Content-Security-Policy "${header}"
  Header always set Referrer-Policy "no-referrer"
  Header always set X-Frame-Options "DENY"
</IfModule>
`);
console.log('Built public/locked/', html.length, 'characters');
