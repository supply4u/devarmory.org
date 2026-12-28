import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const PUBLIC_DIR = path.join(ROOT, 'public');
const EXT_DIR = path.join(ROOT, 'chrome-extension');

function loadAppContext() {
  const elements = new Map();
  const windowListeners = {};
  const makeEl = (id = '') => ({
    id,
    value: '',
    textContent: '',
    innerHTML: '',
    checked: true,
    disabled: false,
    style: {},
    classList: {
      add() {},
      remove() {},
      toggle() {},
      contains() { return false; }
    },
    listeners: {},
    attributes: {},
    addEventListener(type, fn) { (this.listeners[type] ||= []).push(fn); },
    setAttribute(name, value) { this.attributes[name] = value; },
    getAttribute() { return null; },
    querySelector() { return null; },
    querySelectorAll() { return []; },
    appendChild() {}
  });

  const getEl = (id) => {
    if (!elements.has(id)) elements.set(id, makeEl(id));
    return elements.get(id);
  };

  const sandbox = {
    TextEncoder,
    TextDecoder,
    Uint8Array,
    URL,
    Blob,
    crypto: globalThis.crypto,
    Set,
    Map,
    Array,
    Object,
    Number,
    String,
    Boolean,
    Math,
    Date,
    RegExp,
    JSON,
    Error,
    parseInt,
    parseFloat,
    isNaN,
    encodeURIComponent,
    decodeURIComponent,
    btoa: (str) => Buffer.from(str, 'binary').toString('base64'),
    atob: (b64) => Buffer.from(b64, 'base64').toString('binary'),
    setTimeout: () => 1,
    clearTimeout: () => {},
    setInterval: () => 1,
    clearInterval: () => {},
    localStorage: {
      getItem: () => null,
      setItem: () => {},
      removeItem: () => {}
    },
    navigator: { clipboard: { writeText: async () => {} } },
    document: {
      getElementById: getEl,
      querySelector: () => null,
      querySelectorAll: () => [],
      createElement: (tag) => makeEl(tag),
      addEventListener: () => {},
      body: makeEl('body'),
      activeElement: { tagName: 'BODY' }
    }
  };
  sandbox.window = {
    ...sandbox,
    location: { protocol: 'https:', pathname: '/', hash: '', href: 'https://devarmory.org/' },
    addEventListener: (type, fn) => { (windowListeners[type] ||= []).push(fn); },
    scrollTo: () => {}
  };
  sandbox.window.window = sandbox.window;

  const ctx = vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(path.join(PUBLIC_DIR, 'app.js'), 'utf8'), ctx);
  vm.runInContext(fs.readFileSync(path.join(PUBLIC_DIR, 'tools-v2.js'), 'utf8'), ctx);
  return { da: sandbox.window.__DA_TEST__, v2: sandbox.window.__DA_V2_TEST__, startApp: () => windowListeners.DOMContentLoaded.forEach((fn) => fn()) };
}

const { da, v2 } = loadAppContext();

test('JSON converters generate valid TypeScript, Zod, Go, Pydantic, and SQL schemas', () => {
  const sample = JSON.stringify({
    id: '550e8400-e29b-41d4-a716-446655440000',
    userEmail: 'dev@devarmory.org',
    website: 'https://devarmory.org',
    loginCount: 42,
    isActive: true
  });

  const ts = da.jsonToTypeScript(sample, 'Account', 'interface');
  assert.match(ts, /export interface Account/);
  assert.match(ts, /loginCount: number;/);

  const zod = da.jsonToZod(sample, 'Account');
  assert.match(zod, /z\.string\(\)\.uuid\(\)/);
  assert.match(zod, /z\.string\(\)\.email\(\)/);
  assert.match(zod, /z\.string\(\)\.url\(\)/);
  assert.match(zod, /z\.number\(\)\.int\(\)/);

  const go = da.jsonToGoStruct(sample, 'Account');
  assert.match(go, /type Account struct/);
  assert.match(go, /UserEmail string `json:"userEmail"`/);

  const py = da.jsonToPydantic(sample, 'Account');
  assert.match(py, /class Account\(BaseModel\):/);
  assert.match(py, /user_email: str = Field\(alias="userEmail"\)/);

  const sql = da.jsonToSqlTable(sample, 'Account');
  assert.match(sql, /CREATE TABLE account/i);
  assert.match(sql, /id VARCHAR\(255\) NOT NULL PRIMARY KEY/);
});

const jsonOut = (fn, value, root = 'Order') => da[fn](JSON.stringify(value), root);
const hasLine = (code, line) =>
  assert.ok(code.split('\n').some((l) => l.trim() === line), `Expected line "${line}" in:\n${code}`);

test('A key missing from some array objects is generated as optional in every mode', () => {
  const nested = { items: [{ sku: 'x', qty: 2 }, { sku: 'y' }] };
  const rows = nested.items;

  const zod = jsonOut('jsonToZod', nested);
  hasLine(zod, 'sku: z.string(),');
  hasLine(zod, 'qty: z.number().int().optional(),');
  hasLine(jsonOut('jsonToZod', rows), 'qty: z.number().int().optional(),');

  const ts = jsonOut('jsonToTypeScript', nested);
  hasLine(ts, 'sku: string;');
  hasLine(ts, 'qty?: number;');

  for (const input of [nested, rows]) {
    const go = jsonOut('jsonToGoStruct', input);
    hasLine(go, 'Sku string `json:"sku"`');
    hasLine(go, 'Qty *int64 `json:"qty,omitempty"`');

    const py = jsonOut('jsonToPydantic', input);
    hasLine(py, 'sku: str');
    hasLine(py, 'qty: Optional[int] = None');
  }

  const sql = jsonOut('jsonToSqlTable', rows);
  hasLine(sql, 'sku VARCHAR(255) NOT NULL,');
  hasLine(sql, 'qty INTEGER');
});

test('A key that first appears in a later array object is not dropped', () => {
  const rows = [{ sku: 'x' }, { sku: 'y', giftNote: 'hi' }];
  hasLine(jsonOut('jsonToZod', rows), 'giftNote: z.string().optional(),');
  hasLine(jsonOut('jsonToTypeScript', rows), 'giftNote?: string;');
  hasLine(jsonOut('jsonToGoStruct', rows), 'GiftNote *string `json:"giftNote,omitempty"`');
  hasLine(jsonOut('jsonToPydantic', rows), 'gift_note: Optional[str] = Field(default=None, alias="giftNote")');
  hasLine(jsonOut('jsonToSqlTable', rows), 'gift_note VARCHAR(255)');
});

test('A key that is null in some array objects is nullable, not optional', () => {
  const rows = [{ qty: null }, { qty: 2 }];
  hasLine(jsonOut('jsonToZod', rows), 'qty: z.number().int().nullable(),');
  hasLine(jsonOut('jsonToTypeScript', rows), 'qty: number | null;');
  hasLine(jsonOut('jsonToGoStruct', rows), 'Qty *int64 `json:"qty"`');
  hasLine(jsonOut('jsonToPydantic', rows), 'qty: Optional[int]');
  hasLine(jsonOut('jsonToSqlTable', rows), 'qty INTEGER');

  const both = [{ qty: null }, { qty: 2 }, {}];
  hasLine(jsonOut('jsonToZod', both), 'qty: z.number().int().nullable().optional(),');
  hasLine(jsonOut('jsonToTypeScript', both), 'qty?: number | null;');
});

test('A key that is always null keeps an open type and valid syntax', () => {
  const value = { lastLogin: null };
  hasLine(jsonOut('jsonToZod', value), 'lastLogin: z.null(),');
  hasLine(jsonOut('jsonToTypeScript', value), 'lastLogin: any;');
  hasLine(jsonOut('jsonToGoStruct', value), 'LastLogin any `json:"lastLogin"`');
  hasLine(jsonOut('jsonToPydantic', value), 'last_login: Optional[Any] = Field(default=None, alias="lastLogin")');
  hasLine(jsonOut('jsonToSqlTable', value), 'last_login TEXT');
});

test('Mixed types across array objects become unions or a safe wide type', () => {
  const rows = [{ ref: 1, price: 5 }, { ref: 'A1', price: 5.5 }];
  const zod = jsonOut('jsonToZod', rows);
  hasLine(zod, 'ref: z.union([z.number().int(), z.string()]),');
  hasLine(zod, 'price: z.number(),');
  hasLine(jsonOut('jsonToTypeScript', rows), 'ref: number | string;');
  const go = jsonOut('jsonToGoStruct', rows);
  hasLine(go, 'Ref any `json:"ref"`');
  hasLine(go, 'Price float64 `json:"price"`');
  const py = jsonOut('jsonToPydantic', rows);
  hasLine(py, 'ref: Union[int, str]');
  hasLine(py, 'price: float');
  hasLine(py, 'from typing import Any, Optional, Union');
  const sql = jsonOut('jsonToSqlTable', rows);
  hasLine(sql, 'ref TEXT NOT NULL,');
  hasLine(sql, 'price DOUBLE PRECISION NOT NULL');
});

test('Array elements that are mixed or null are reflected in the element type', () => {
  const value = { tags: ['a', null], vals: [1, 'x'] };
  const zod = jsonOut('jsonToZod', value);
  hasLine(zod, 'tags: z.array(z.string().nullable()),');
  hasLine(zod, 'vals: z.array(z.union([z.number().int(), z.string()])),');
  const ts = jsonOut('jsonToTypeScript', value);
  hasLine(ts, 'tags: (string | null)[];');
  hasLine(ts, 'vals: (number | string)[];');
  hasLine(jsonOut('jsonToGoStruct', value), 'Tags []*string `json:"tags"`');
  hasLine(jsonOut('jsonToPydantic', value), 'tags: list[Optional[str]]');
});

test('Objects and arrays nested inside array objects are merged too', () => {
  const rows = [{ to: { city: 'A', zip: '1' }, tags: [] }, { to: { city: 'B' }, tags: ['x'] }];
  const zod = jsonOut('jsonToZod', rows);
  hasLine(zod, 'zip: z.string().optional(),');
  hasLine(zod, 'tags: z.array(z.string()),');
  const ts = jsonOut('jsonToTypeScript', rows);
  hasLine(ts, 'zip?: string;');
  hasLine(ts, 'tags: string[];');
  hasLine(jsonOut('jsonToGoStruct', rows), 'Zip *string `json:"zip,omitempty"`');
  hasLine(jsonOut('jsonToPydantic', rows), 'zip: Optional[str] = None');
});

test('Zod string formats are kept only when every sample matches', () => {
  hasLine(jsonOut('jsonToZod', [{ c: 'a@b.co' }, { c: 'c@d.co' }]), 'c: z.string().email(),');
  hasLine(jsonOut('jsonToZod', [{ c: 'a@b.co' }, { c: 'none' }]), 'c: z.string(),');
});

test('SQL id is a primary key only when every row has one', () => {
  hasLine(jsonOut('jsonToSqlTable', [{ id: 1 }, { id: 2 }]), 'id INTEGER NOT NULL PRIMARY KEY');
  hasLine(jsonOut('jsonToSqlTable', [{ id: 1, a: 1 }, { a: 2 }]), 'id INTEGER,');
});

// Every generated type name must be declared once, and every name used must be declared.
const declaredNames = (code, re) => {
  const names = [...code.matchAll(re)].map((m) => m[1]);
  assert.equal(new Set(names).size, names.length, `Duplicate type name in:\n${code}`);
  return names;
};

test('TypeScript for a root array names the array and its items separately', () => {
  const rows = [{ id: 1, name: 'a' }, { id: 2 }];
  for (const mode of ['interface', 'type']) {
    const ts = da.jsonToTypeScript(JSON.stringify(rows), 'UserProfile', mode);
    hasLine(ts, 'export type UserProfile = UserProfileItem[];');
    hasLine(ts, 'name?: string;');
    assert.deepEqual(declaredNames(ts, /export (?:type|interface) (\w+)/g), ['UserProfile', 'UserProfileItem']);
  }
  hasLine(jsonOut('jsonToTypeScript', rows, 'Users'), 'export type Users = User[];');
  hasLine(jsonOut('jsonToTypeScript', [[{ id: 1 }]], 'Grid'), 'export type Grid = GridItem[][];');
  hasLine(jsonOut('jsonToTypeScript', [1, null], 'Scores'), 'export type Scores = (number | null)[];');
  hasLine(jsonOut('jsonToTypeScript', [], 'Rows'), 'export type Rows = any[];');
});

test('The root type keeps its name when a nested key has the same name', () => {
  const value = { order: { id: 1 }, total: 2 };
  const ts = jsonOut('jsonToTypeScript', value);
  hasLine(ts, 'export interface Order {');
  hasLine(ts, 'order: Order2;');
  hasLine(jsonOut('jsonToGoStruct', value), 'Order Order2 `json:"order"`');
  hasLine(jsonOut('jsonToPydantic', value), 'order: Order2');
});

test('Different nested objects that share a key name get their own Go and Pydantic types', () => {
  const value = { user: { meta: { age: 1 } }, post: { meta: { views: 2, tag: 'x' } }, copy: { meta: { age: 3 } } };
  const go = jsonOut('jsonToGoStruct', value);
  assert.deepEqual(declaredNames(go, /type (\w+) struct/g).sort(), ['Copy', 'Meta', 'Meta2', 'Order', 'Post', 'User']);
  hasLine(go, 'Views int64 `json:"views"`');
  const py = jsonOut('jsonToPydantic', value);
  assert.deepEqual(declaredNames(py, /class (\w+)\(/g).sort(), ['Copy', 'Meta', 'Meta2', 'Order', 'Post', 'User']);
  hasLine(py, 'views: int');
  // A key called "field" must not replace the imported Field.
  hasLine(jsonOut('jsonToPydantic', { field: { x: 1 } }), 'field: Field2');
});

test('Go, Pydantic and SQL give unusual JSON keys valid names', () => {
  const value = { _id: 'a', class: 'b', '2fa': true, model_config: 1, list: [1], 'q"t': 1, '': 1, '-': 1, order: 1, id: 2 };
  const py = jsonOut('jsonToPydantic', value);
  hasLine(py, 'id_2: str = Field(alias="_id")');
  hasLine(py, 'id: int');
  hasLine(py, 'class_: str = Field(alias="class")');
  hasLine(py, 'field_2fa: bool = Field(alias="2fa")');
  hasLine(py, 'model_config_: int = Field(alias="model_config")');
  hasLine(py, 'list_: list[int] = Field(alias="list")');
  hasLine(py, 'q_t: int = Field(alias="q\\"t")');
  hasLine(jsonOut('jsonToPydantic', { _id: 'a' }), 'id: str = Field(alias="_id")');
  const go = jsonOut('jsonToGoStruct', value);
  hasLine(go, 'Id string `json:"_id"`');
  hasLine(go, 'Id2 int64 `json:"id"`');
  hasLine(go, 'Field2fa bool `json:"2fa"`');
  hasLine(go, 'ModelConfig int64 `json:"model_config"`');
  hasLine(go, 'Field2 int64 `json:"-,"`');
  assert.match(go, /\/\/ Skipped "q\\"t"/);
  const sql = jsonOut('jsonToSqlTable', value, 'user');
  hasLine(sql, 'CREATE TABLE "user" (');
  hasLine(sql, '"order" INTEGER NOT NULL,');
  hasLine(sql, '"2fa" BOOLEAN NOT NULL,');
});

test('Keys that clean up to the same name stay separate', () => {
  const value = { 'first-name': 'a', first_name: 'b' };
  hasLine(jsonOut('jsonToPydantic', value), 'first_name: str');
  hasLine(jsonOut('jsonToPydantic', value), 'first_name_2: str = Field(alias="first-name")');
  hasLine(jsonOut('jsonToGoStruct', value), 'FirstName2 string `json:"first_name"`');
  hasLine(jsonOut('jsonToSqlTable', value), 'first_name_2 VARCHAR(255) NOT NULL,');
});

const live = loadAppContext();
live.startApp();

test('Editing the JSON refreshes the converter output without a button click', () => {
  const { dom } = live.da;
  dom.tsMode.value = 'zod';
  dom.tsJsonInput.value = '[{"id":1,"qty":2},{"id":2}]';
  dom.tsOutput.value = 'stale';
  (dom.tsJsonInput.listeners.input || []).forEach((fn) => fn({ target: dom.tsJsonInput }));
  assert.match(dom.tsOutput.value, /qty: z\.number\(\)\.int\(\)\.optional\(\)/);

  dom.tsJsonInput.value = '';
  dom.tsJsonInput.listeners.input.forEach((fn) => fn({ target: dom.tsJsonInput }));
  assert.equal(dom.tsOutput.value, '');
});

test('The converter output title follows the selected mode', () => {
  const { dom } = live.da;
  const titles = {
    interface: 'Generated TypeScript Types',
    type: 'Generated TypeScript Types',
    zod: 'Generated Zod Schema',
    go: 'Generated Go Struct',
    pydantic: 'Generated Pydantic Model',
    sql: 'Generated SQL Table'
  };
  for (const [mode, title] of Object.entries(titles)) {
    dom.tsMode.value = mode;
    dom.tsMode.listeners.change.forEach((fn) => fn({ target: dom.tsMode }));
    assert.equal(dom.tsOutputTitle?.textContent, title);
  }
});

test('Every page with the converter has an output title that matches its button', () => {
  const pages = fs.readdirSync(PUBLIC_DIR, { recursive: true }).filter((f) => f.endsWith('.html'));
  let checked = 0;
  for (const page of pages) {
    const html = fs.readFileSync(path.join(PUBLIC_DIR, page), 'utf8');
    const button = html.match(/id="btnGenTs">Generate ([^<]+)</);
    if (!button) continue;
    const name = button[1] === 'TypeScript' ? 'TypeScript Types' : button[1];
    assert.ok(html.includes(`<span id="tsOutputTitle">Generated ${name}</span>`), `${page} output title`);
    checked++;
  }
  assert.ok(checked >= 9, `checked ${checked} pages`);
});

test('cURL parser extracts URL, HTTP method, headers, and multiline continuation', () => {
  const cmd = `curl -X POST 'https://api.devarmory.org/v1/items' \\
    -H 'Authorization: Bearer secret_123' \\
    -H "Content-Type: application/json" \\
    -d '{"name":"wrench"}'`;
  const parsed = da.parseCurl(cmd);
  assert.equal(parsed.url, 'https://api.devarmory.org/v1/items');
  assert.equal(parsed.method, 'POST');
  assert.equal(parsed.headers['Authorization'], 'Bearer secret_123');
  assert.equal(parsed.headers['Content-Type'], 'application/json');
  assert.equal(parsed.data, '{"name":"wrench"}');
});

test('UTF-8 Base64 encode/decode handles emojis, Unicode, and Base64URL without deprecated escape()', () => {
  const input = '⚔️ DevArmory — 日本語 & Café 🚀';
  da.dom.base64Input.value = input;
  da.base64Encode();
  const encoded = da.dom.base64Output.value;
  assert.ok(encoded.length > 10);

  // Test URL-safe Base64 without padding
  da.dom.base64Input.value = encoded.replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
  da.base64Decode();
  assert.equal(da.dom.base64Output.value, input);
});

test('Cron matcher & Color Studio helpers handle edge cases accurately', () => {
  assert.equal(da.matchCronField(15, '*/5'), true);
  assert.equal(da.matchCronField(14, '*/5'), false);
  assert.equal(da.matchCronField(3, '1-5'), true);
  assert.equal(da.matchCronField(0, '7', true), true); // Sunday 0 == 7

  assert.deepEqual({ ...da.hexToRgb('#0f8') }, { r: 0, g: 255, b: 136 });
  assert.equal(da.rgbToHex(7, 9, 14), '#07090e');
});

test('XSS & HTML-escaping guards neutralize script tags, quote breakouts, and preserve <container>', () => {
  assert.equal(
    v2.escHtml('docker logs -f --tail 100 <container>'),
    'docker logs -f --tail 100 &lt;container&gt;'
  );
  assert.equal(
    v2.escHtml('<img src=x onerror="alert(1)">'),
    '&lt;img src=x onerror=&quot;alert(1)&quot;&gt;'
  );

  da.dom.markdownInput.value = [
    '# Heading <script>alert(1)</script>',
    '[Safe](https://devarmory.org/json-formatter/)',
    '[Breakout](https://evil.example/"onmouseover="alert(1))'
  ].join('\n\n');
  da.renderMarkdown();
  const html = da.dom.markdownPreview.innerHTML;
  assert.ok(!html.includes('<script>'), 'Raw <script> must be escaped');
  assert.ok(!/<a[^>]*onmouseover/i.test(html), 'Quote breakout in markdown URL must not inject attributes');
  assert.ok(html.includes('href="https://devarmory.org/json-formatter/"'));
});

test('Service Worker cache manifest matches index.html versioned assets', () => {
  const swSrc = fs.readFileSync(path.join(PUBLIC_DIR, 'sw.js'), 'utf8');
  const indexHtml = fs.readFileSync(path.join(PUBLIC_DIR, 'index.html'), 'utf8');
  const m = swSrc.match(/const ASSETS = \[([\s\S]*?)\];/);
  assert.ok(m, 'ASSETS array found in sw.js');
  const assets = Array.from(m[1].matchAll(/'([^']+)'/g), (x) => x[1]);

  for (const asset of assets) {
    const cleanRel = asset.split('?')[0].replace(/^\//, '') || 'index.html';
    assert.ok(fs.existsSync(path.join(PUBLIC_DIR, cleanRel)), `Cached asset ${cleanRel} exists on disk`);
    if (asset.includes('?v=')) {
      assert.ok(indexHtml.includes(asset), `index.html references exact SW cached version ${asset}`);
    }
  }
});

test('Chrome Extension MV3 bundle stays 100% synced and passes strict MV3 CSP checks', () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(EXT_DIR, 'manifest.json'), 'utf8'));
  assert.equal(manifest.manifest_version, 3);

  for (const shared of ['app.js', 'tools-v2.js', 'enhancements.js', 'style.css', 'qr-code.js', 'icon.svg']) {
    const pubBuf = fs.readFileSync(path.join(PUBLIC_DIR, shared));
    const extBuf = fs.readFileSync(path.join(EXT_DIR, shared));
    assert.ok(pubBuf.equals(extBuf), `chrome-extension/${shared} matches public/${shared} byte-for-byte`);
  }

  const extHtml = fs.readFileSync(path.join(EXT_DIR, 'index.html'), 'utf8');
  assert.ok(!/\son[a-z]+\s*=/i.test(extHtml), 'No inline on*= event handlers in MV3 extension HTML');
  assert.ok(!/<script[^>]+src=["']https?:/i.test(extHtml), 'No remote script tags in MV3 extension HTML');
  assert.ok(!extHtml.includes('var(--border)'), 'No unresolved var(--border) in MV3 extension HTML');
});

test('Every script, style and icon the extension page loads is packaged with it', () => {
  const html = fs.readFileSync(path.join(EXT_DIR, 'index.html'), 'utf8');
  const refs = [...html.matchAll(/<(?:script|img)\b[^>]*\ssrc="([^"]+)"/g), ...html.matchAll(/<link\b(?=[^>]*rel="(?:stylesheet|icon|apple-touch-icon)")[^>]*\shref="([^"]+)"/g)].map((m) => m[1]);
  assert.ok(refs.includes('extension.js'), 'extension.js is loaded');
  for (const ref of refs) {
    assert.ok(!/^(\/|https?:)/.test(ref), `${ref} is a relative path`);
    assert.ok(fs.existsSync(path.join(EXT_DIR, ref)), `${ref} is packaged`);
  }
  assert.ok(!html.includes('google-adsense-account'), 'No ad account tag in the extension');
});

test('Extension follows Chrome Web Store rules: short description, no affiliate links, no ad space', () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(EXT_DIR, 'manifest.json'), 'utf8'));
  assert.ok(manifest.description.length <= 132, `description is ${manifest.description.length} characters, limit 132`);
  const html = fs.readFileSync(path.join(EXT_DIR, 'index.html'), 'utf8');
  assert.ok(!/amazon\.|Amazon Associate/i.test(html), 'No Amazon affiliate links or text');
  assert.ok(!html.includes('da-web-ad'), 'No website ad section');
});

test('Privacy policy names every tool input the site saves and covers the extension', () => {
  const app = fs.readFileSync(path.join(PUBLIC_DIR, 'app.js'), 'utf8');
  const fields = app.match(/PERSIST_FIELDS = \[([^\]]+)\]/)[1].match(/\w+/g);
  const names = { json: 'JSON Formatter', diff: 'Diff', curl: 'cURL to Code', sql: 'SQL Formatter', markdown: 'Markdown Studio', base64: 'Base64', regex: 'Regex Sandbox', ts: 'JSON to TypeScript' };
  for (const page of ['privacy', 'cookies']) {
    const policy = fs.readFileSync(path.join(PUBLIC_DIR, page, 'index.html'), 'utf8').split('2. Local Storage Usage')[1].split('<h3>')[0];
    for (const field of fields) {
      const key = Object.keys(names).find((k) => field.startsWith(k));
      assert.ok(key && policy.includes(names[key]), `${page} page says ${field} is saved`);
    }
    assert.ok(fs.readFileSync(path.join(PUBLIC_DIR, page, 'index.html'), 'utf8').includes('DevArmory Chrome Extension</h3>'));
  }
});

test('Pages do not say input is never stored when the tool saves it in the browser', () => {
  const pages = fs.readdirSync(PUBLIC_DIR, { recursive: true }).filter((f) => String(f).endsWith('index.html'));
  const wrong = pages.filter((f) => /never leave browser memory|browser memory and nothing is logged or stored/i.test(fs.readFileSync(path.join(PUBLIC_DIR, f), 'utf8')));
  assert.deepEqual(wrong, []);
});

function runExtensionScript() {
  const handlers = {};
  const calls = { opened: [], clicked: [], copied: [], toCopy: [] };
  const navItem = { getAttribute: () => '/regex-tester/', click: () => calls.clicked.push('regex') };
  const classes = new Set();
  const toggle = { clicks: 0, click() { this.clicks++; classes.add('mobile-open'); } };
  const sidebar = {
    classes,
    classList: { remove: (c) => classes.delete(c), contains: (c) => classes.has(c) },
    querySelector: () => toggle
  };
  const clipboard = { writeText: async (text) => { calls.copied.push(text); } };
  const window = { open: (url) => calls.opened.push(url), copyText: (text) => calls.toCopy.push(text) };
  const context = {
    window,
    location: { origin: 'chrome-extension://abc' },
    navigator: { clipboard },
    document: {
      addEventListener: (type, fn) => { handlers[type] = fn; },
      getElementById: () => null,
      querySelector: (sel) => (sel.includes('sidebar') ? sidebar : null),
      querySelectorAll: (sel) => (sel.includes('nav-item') ? [navItem] : [])
    }
  };
  vm.runInNewContext(fs.readFileSync(path.join(EXT_DIR, 'extension.js'), 'utf8'), context);
  const click = (href, defaultPrevented = false) => {
    const event = {
      defaultPrevented,
      preventDefault() { this.defaultPrevented = true; },
      target: { closest: (sel) => (sel.startsWith('a[') ? { getAttribute: () => href } : null) }
    };
    handlers.click(event);
    return event;
  };
  return { calls, click, clipboard, handlers, sidebar, toggle };
}

test('Extension links open the built-in tool, or the website when there is none', () => {
  const { calls, click } = runExtensionScript();
  assert.ok(click('/regex-tester/').defaultPrevented);
  assert.deepEqual(calls.clicked, ['regex']);
  assert.ok(click('/guides/').defaultPrevented);
  assert.deepEqual(calls.opened, ['https://devarmory.org/guides/']);
  click('/regex-tester/', true);
  assert.equal(calls.clicked.length, 1, 'links the app already handled are left alone');
});

test('Result cards copy their value in the extension, where inline handlers are blocked', () => {
  const { calls, handlers } = runExtensionScript();
  const card = { lastElementChild: { textContent: '10.0.0.0' } };
  handlers.click({ defaultPrevented: false, preventDefault() {}, target: { closest: (sel) => (sel === '.v2-kv-card' ? card : null) } });
  assert.deepEqual(calls.toCopy, ['10.0.0.0']);
});

test('Opening the tools menu shows its tool list, and closing the list closes the menu', () => {
  const makeNode = () => {
    const classes = new Set();
    const listeners = {};
    return {
      classes, listeners, dataset: {}, style: {},
      classList: {
        add: (c) => classes.add(c), remove: (c) => classes.delete(c), contains: (c) => classes.has(c),
        toggle: (c) => (classes.has(c) ? classes.delete(c) : classes.add(c))
      },
      addEventListener: (type, fn) => { (listeners[type] ||= []).push(fn); },
      appendChild() {}, insertBefore() {}
    };
  };
  const sidebar = makeNode();
  // The collapse button app.js adds to the sidebar header
  const collapse = { click() { sidebar.classList.toggle('mobile-open'); sidebar.listeners.click?.forEach((fn) => fn({ target: { closest: (sel) => (sel === '.mobile-menu-toggle' ? collapse : null) } })); } };
  sidebar.querySelector = () => collapse;
  const topInfo = makeNode();
  const byId = {};
  const document = {
    readyState: 'complete',
    body: makeNode(),
    createElement: () => makeNode(),
    getElementById: (id) => (id === 'daFloatingDock' ? {} : byId[id] || null),
    querySelector: (sel) => ({ 'aside.sidebar': sidebar, '.current-tool-info': topInfo })[sel] || null,
    querySelectorAll: () => []
  };
  document.body.appendChild = (el) => { byId[el.id] = el; };
  topInfo.insertBefore = (el) => { byId[el.id] = el; };
  vm.runInNewContext(fs.readFileSync(path.join(PUBLIC_DIR, 'enhancements.js'), 'utf8'), {
    window: {}, document, location: { hash: '', pathname: '/' }, navigator: {}, setTimeout: () => 0
  });
  const open = () => byId.daDrawerBtn.listeners.click.forEach((fn) => fn({}));

  open();
  assert.ok(sidebar.classes.has('da-open'));
  assert.ok(sidebar.classes.has('mobile-open'), 'tool list is expanded');

  collapse.click();
  assert.ok(!sidebar.classes.has('da-open'), 'closing the list closes the menu');
  assert.ok(!byId.daDrawerBackdrop.classes.has('da-open'));

  open();
  byId.daDrawerBackdrop.listeners.click.forEach((fn) => fn({}));
  open();
  assert.ok(sidebar.classes.has('da-open') && sidebar.classes.has('mobile-open'), 'reopens with the list showing');
});

test('Share links copied in the extension point to the website', async () => {
  const { calls, clipboard } = runExtensionScript();
  await clipboard.writeText('chrome-extension://abc/json-to-zod/#share=x');
  await clipboard.writeText('{"a":1}');
  assert.deepEqual(calls.copied, ['https://devarmory.org/json-to-zod/#share=x', '{"a":1}']);
});

const GA_OFF = 'ga-disable-G-VFVBTRQMST';

// Runs consent.js in a fake browser. `google` is what Google's consent platform exposes, if it loads.
function runConsent({ timeZone = 'America/New_York', url = 'https://devarmory.org/json-formatter/', google = null, tcf = null, gpc = false, optedOut = false } = {}) {
  const scripts = [];
  const events = {};
  const timers = [];
  const store = new Map(optedOut ? [['da_analytics_opt_out', '1']] : []);
  const button = { listeners: {}, textContent: '', addEventListener(type, fn) { this.listeners[type] = fn; } };
  const status = { textContent: '' };
  const document = {
    cookie: '_ga=1',
    readyState: 'loading',
    head: { append: (el) => scripts.push(el) },
    createElement: () => ({}),
    querySelector: (sel) => ({ '[data-analytics-toggle]': button, '[data-analytics-status]': status })[sel] || null,
    addEventListener: (type, fn) => { (events[type] ||= []).push(fn); }
  };
  const window = { location: new URL(url), googlefc: google || undefined };
  if (tcf) window.__tcfapi = (cmd, ver, cb) => cb(tcf, true);
  window.addEventListener = document.addEventListener;
  vm.runInNewContext(fs.readFileSync(path.join(PUBLIC_DIR, 'consent.js'), 'utf8'), {
    window, document, URL, URLSearchParams, Date,
    navigator: { globalPrivacyControl: gpc },
    localStorage: { getItem: (k) => store.get(k) ?? null, setItem: (k, v) => store.set(k, v), removeItem: (k) => store.delete(k) },
    Intl: { DateTimeFormat: () => ({ resolvedOptions: () => ({ timeZone }) }) },
    setTimeout: (fn) => { timers.push(fn); return timers.length; }
  });
  const flush = () => { while (timers.length) timers.shift()(); };
  const fire = (key) => { for (const item of window.googlefc.callbackQueue) item[key]?.(); flush(); };
  const load = () => { for (const type of ['DOMContentLoaded', 'load']) (events[type] || []).forEach((fn) => fn({})); flush(); };
  return { window, scripts, store, button, status, load, fire, layer: () => window.dataLayer.map((a) => Array.from(a)), running: () => scripts.length > 0 && window[GA_OFF] === false };
}

const MODE = { CONSENT_MODE_PURPOSE_STATUS_UNKNOWN: 0, CONSENT_MODE_PURPOSE_STATUS_GRANTED: 1, CONSENT_MODE_PURPOSE_STATUS_DENIED: 2, CONSENT_MODE_PURPOSE_STATUS_NOT_APPLICABLE: 3, CONSENT_MODE_PURPOSE_STATUS_NOT_CONFIGURED: 4 };
const googleSays = (status) => ({ ConsentModePurposeStatusEnum: MODE, getGoogleConsentModeValues: () => ({ analyticsStoragePurposeConsentStatus: status }) });

test('Analytics starts without a consent message only where none is required', () => {
  for (const timeZone of ['America/New_York', 'America/Indiana/Knox', 'Pacific/Honolulu', 'Australia/Sydney', 'Pacific/Auckland']) {
    const page = runConsent({ timeZone });
    assert.ok(!page.running(), 'waits for the page to load');
    page.load();
    assert.ok(page.running(), `${timeZone} is counted`);
  }
  for (const timeZone of ['Europe/Berlin', 'Europe/London', 'Europe/Zurich', 'Atlantic/Reykjavik', 'America/Toronto', 'America/Sao_Paulo', 'America/Martinique', 'Asia/Tokyo', 'UTC', undefined]) {
    const page = runConsent({ timeZone: timeZone ?? '' });
    page.load();
    assert.equal(page.scripts.length, 0, `${timeZone} loads nothing from Google Analytics`);
  }
});

test('A consent answer from Google decides, whatever the time zone', () => {
  const agreed = runConsent({ timeZone: 'Europe/Berlin', google: googleSays(1) });
  agreed.load(); agreed.fire('CONSENT_MODE_DATA_READY');
  assert.ok(agreed.running());

  for (const status of [0, 2]) {
    const refused = runConsent({ google: googleSays(status) });
    refused.load(); refused.fire('CONSENT_MODE_DATA_READY');
    assert.ok(!refused.running(), `status ${status} keeps analytics off`);
  }

  // A visitor covered by the GDPR whose device is set to US time, before answering
  const traveller = runConsent({ google: googleSays(3), tcf: { gdprApplies: true, eventStatus: 'cmpuishown' } });
  traveller.load(); traveller.fire('CONSENT_DATA_READY');
  assert.ok(!traveller.running());
});

test('An answer that arrives after analytics started switches it off', () => {
  const google = { ConsentModePurposeStatusEnum: MODE };
  const page = runConsent({ google });
  page.load();
  assert.ok(page.running());
  google.getGoogleConsentModeValues = () => ({ analyticsStoragePurposeConsentStatus: 2 });
  page.fire('CONSENT_MODE_DATA_READY');
  assert.ok(!page.running());
});

test('Analytics respects every opt-out', () => {
  const states = { usstatesoptout: { InitialUsStatesOptOutStatusEnum: { UNKNOWN: 0, DOES_NOT_APPLY: 1, NOT_OPTED_OUT: 2, OPTED_OUT: 3 }, getInitialUsStatesOptOutStatus: () => 3 } };
  const us = runConsent({ google: states });
  us.load(); us.fire('INITIAL_US_STATES_OPT_OUT_DATA_READY');
  assert.ok(!us.running(), 'US state opt-out');

  const gpc = runConsent({ gpc: true });
  gpc.load();
  assert.equal(gpc.scripts.length, 0, 'Global Privacy Control');

  const saved = runConsent({ optedOut: true });
  saved.load();
  assert.equal(saved.scripts.length, 0, 'saved choice');
  assert.match(saved.button.textContent, /on/i);

  const page = runConsent();
  page.load();
  assert.match(page.button.textContent, /off/i);
  page.button.listeners.click();
  assert.ok(!page.running(), 'button turns it off at once');
  assert.equal(page.store.get('da_analytics_opt_out'), '1');
  page.button.listeners.click();
  assert.ok(page.running(), 'and back on');
  assert.equal(page.scripts.length, 1, 'without loading the tag twice');
});

test('Analytics is told storage is allowed, and never gets ad consent', () => {
  const page = runConsent();
  page.load();
  const updates = page.layer().filter((a) => a[0] === 'consent' && a[1] === 'update');
  assert.equal(updates.length, 1);
  assert.deepEqual({ ...updates[0][2] }, { analytics_storage: 'granted' });
});

test('Tool input in a share link never reaches analytics', () => {
  for (const url of ['https://devarmory.org/json-formatter/?q=SECRET&utm_source=reddit#da=SECRET', 'https://devarmory.org/#/json?share=SECRET']) {
    const page = runConsent({ url });
    page.load();
    const sent = JSON.stringify(page.layer());
    assert.ok(!sent.includes('SECRET'), url);
    const config = page.layer().find((a) => a[0] === 'config');
    assert.ok(config[2].page_location.startsWith('https://devarmory.org/'));
    if (url.includes('utm_')) assert.ok(config[2].page_location.endsWith('?utm_source=reddit'), 'campaign tags are kept');
  }
});

test('No page promises zero tracking, because the site has analytics and ads', () => {
  for (const file of fs.readdirSync(PUBLIC_DIR, { recursive: true }).filter((f) => f.endsWith('.html'))) {
    assert.doesNotMatch(fs.readFileSync(path.join(PUBLIC_DIR, file), 'utf8'), /(zero|no)[ -]tracking/i, file);
  }
});

test('Privacy pages describe when analytics runs and offer the opt-out', () => {
  for (const page of ['privacy', 'cookies']) {
    const html = fs.readFileSync(path.join(PUBLIC_DIR, page, 'index.html'), 'utf8');
    assert.ok(!html.includes("loads only after Google's consent message"), page);
    assert.ok(html.includes('data-analytics-toggle') && html.includes('data-analytics-status'), page);
    assert.ok(/United States, Australia or New Zealand/.test(html) && html.includes('Global Privacy Control'), page);
  }
});

test('All sitemap.xml URLs resolve to generated SEO pages with title and canonical tag', () => {
  const sitemap = fs.readFileSync(path.join(PUBLIC_DIR, 'sitemap.xml'), 'utf8');
  const locs = Array.from(sitemap.matchAll(/<loc>https:\/\/devarmory\.org\/([^<]*)<\/loc>/g), (x) => x[1]);
  assert.ok(locs.length >= 290, `Expected 290+ URLs in sitemap.xml, found ${locs.length}`);

  for (const relUrl of locs) {
    const htmlPath = path.join(PUBLIC_DIR, relUrl, 'index.html');
    assert.ok(fs.existsSync(htmlPath), `Missing generated page for /${relUrl}`);
    const content = fs.readFileSync(htmlPath, 'utf8');
    assert.ok(content.includes('<title>') && content.includes('rel="canonical"'), `Valid SEO head in /${relUrl}`);
  }
});

test('locked page: rule matches the page and lets nothing connect out', async () => {
  const { createHash } = await import('node:crypto');
  const html = fs.readFileSync(path.join(PUBLIC_DIR, 'locked', 'index.html'), 'utf8');
  const rule = fs.readFileSync(path.join(PUBLIC_DIR, 'locked', '.htaccess'), 'utf8').match(/Content-Security-Policy "([^"]+)"/)[1];
  const hash = (s) => `'sha256-${createHash('sha256').update(s, 'utf8').digest('base64')}'`;
  const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  const style = html.match(/<style>([\s\S]*?)<\/style>/)[1];
  assert.ok(rule.includes(`script-src ${hash(script)};`), 'script fingerprint is stale: run node locked-page/build.mjs');
  assert.ok(rule.includes(`style-src ${hash(style)};`), 'style fingerprint is stale: run node locked-page/build.mjs');
  assert.ok(rule.includes("default-src 'none'") && rule.includes("connect-src 'none'"));
  assert.doesNotMatch(html, /<script[^>]+src=|<link[^>]+stylesheet|\sstyle="|\son\w+="/);
  // The converters are copied from app.js, so they must be rebuilt when app.js changes.
  const app = fs.readFileSync(path.join(PUBLIC_DIR, 'app.js'), 'utf8');
  const from = app.indexOf('  function inferShape(samples)');
  const to = app.indexOf('\n  }\n', app.indexOf('  function jsonToZod(')) + 5;
  assert.ok(html.includes(JSON.stringify(app.slice(from, to)).slice(1, -1)), 'converters differ from app.js: run node locked-page/build.mjs');
});
