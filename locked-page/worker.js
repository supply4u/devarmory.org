// Runs off the main thread so a big paste does not freeze the tab.
// The converters above this line are copied from app.js by build.mjs.
function decodePart(part) {
  let b64 = part.replace(/-/g, '+').replace(/_/g, '/');
  while (b64.length % 4) b64 += '=';
  const bin = atob(b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return JSON.parse(new TextDecoder().decode(bytes));
}

function decodeJwt(text) {
  const parts = text.trim().replace(/^Bearer\s+/i, '').trim().split('.');
  if (parts.length === 5) throw new Error('This token is encrypted (JWE), so its contents cannot be read without the key.');
  if (parts.length !== 3) throw new Error('A JWT has three parts separated by dots. This has ' + parts.length + '.');
  let header, payload;
  try { header = decodePart(parts[0]); } catch (e) { throw new Error('The header (first part) is not valid.'); }
  try { payload = decodePart(parts[1]); } catch (e) { throw new Error('The payload (second part) is not valid.'); }
  const times = {};
  for (const k of ['iat', 'nbf', 'exp']) if (payload && typeof payload[k] === 'number') times[k] = payload[k] * 1000;
  return { header: JSON.stringify(header, null, 2), payload: JSON.stringify(payload, null, 2), times };
}

function convert(text, mode) {
  if (mode === 'format') return JSON.stringify(JSON.parse(text), null, 2);
  if (mode === 'minify') return JSON.stringify(JSON.parse(text));
  if (mode === 'zod') return jsonToZod(text);
  return jsonToTypeScript(text);
}

self.onmessage = (e) => {
  const { id, tool, mode, text } = e.data;
  try {
    self.postMessage({ id, tool, ok: true, result: tool === 'jwt' ? decodeJwt(text) : convert(text, mode) });
  } catch (err) {
    self.postMessage({ id, tool, ok: false, error: err.message });
  }
};
