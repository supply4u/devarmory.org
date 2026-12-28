/* Base64URL encoder / decoder used by /base64url-encoder/. Runs entirely in the page. */
(function (root) {
  'use strict';

  function bytesToBase64Url(bytes, keepPadding) {
    var bin = '';
    for (var i = 0; i < bytes.length; i += 8192) {
      bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
    }
    var out = btoa(bin).replace(/\+/g, '-').replace(/\//g, '_');
    return keepPadding ? out : out.replace(/=+$/, '');
  }

  function encode(text, keepPadding) {
    return bytesToBase64Url(new TextEncoder().encode(text), keepPadding);
  }

  /* Accepts Base64URL and standard Base64, with or without padding. Throws an Error with a readable message. */
  function decode(input) {
    var s = input.replace(/\s+/g, '');
    if (!s) return { text: '', bytes: new Uint8Array(0), isText: true };
    if (/^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*$/.test(s)) {
      var err = new Error('This looks like a JWT, which has three parts separated by dots. Use the JWT Inspector, or paste one part at a time.');
      err.jwt = true;
      throw err;
    }
    var body = s.replace(/={1,2}$/, '');
    var bad = body.match(/[^A-Za-z0-9+\/_-]/);
    if (bad) {
      throw new Error('"' + String.fromCodePoint(body.codePointAt(bad.index)) + '" at position ' + (bad.index + 1) + ' is not a Base64 character.');
    }
    if (body.length % 4 === 1) {
      throw new Error('The length is not valid. A character is probably missing or was added.');
    }
    var std = body.replace(/-/g, '+').replace(/_/g, '/');
    while (std.length % 4) std += '=';
    var bin = atob(std);
    var bytes = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
    try {
      return { text: new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes), bytes: bytes, isText: true };
    } catch (e) {
      var hex = Array.prototype.map.call(bytes, function (b) { return b.toString(16).padStart(2, '0'); }).join(' ');
      return { text: hex, bytes: bytes, isText: false };
    }
  }

  var api = { encode: encode, decode: decode };
  if (typeof module !== 'undefined' && module.exports) { module.exports = api; return; }
  root.DevArmoryBase64Url = api;

  function init() {
    var $ = function (id) { return document.getElementById(id); };
    var input = $('b64uInput'), output = $('b64uOutput'), status = $('b64uStatus');
    if (!input || !output) return;
    var btnEnc = $('b64uModeEncode'), btnDec = $('b64uModeDecode'), pad = $('b64uPadding'), padWrap = $('b64uPaddingWrap');
    var modeField = $('b64uMode'); /* the site's Share link saves text fields, so this keeps Decode mode in it */
    var mode = 'encode';

    function say(msg, isError) {
      status.textContent = msg;
      status.style.color = isError ? 'var(--accent-rose)' : 'var(--text-dim)';
    }

    function count(n, word) { return n + ' ' + word + (n === 1 ? '' : 's'); }

    function run() {
      var v = input.value;
      if (!v) { output.value = ''; say('Type or paste something to start.'); return; }
      if (mode === 'encode') {
        output.value = encode(v, pad.checked);
        say(count(new TextEncoder().encode(v).length, 'byte') + ' in, ' + count(output.value.length, 'character') + ' out.');
        return;
      }
      try {
        var r = decode(v);
        output.value = r.text;
        say(r.isText ? count(r.bytes.length, 'byte') + ' decoded.' : 'This is binary data, not text, so it is shown as hex (' + count(r.bytes.length, 'byte') + ').');
      } catch (e) {
        output.value = '';
        say(e.message, true);
      }
    }

    function setMode(m) {
      mode = m;
      modeField.value = m;
      var enc = m === 'encode';
      btnEnc.classList.toggle('btn-primary', enc);
      btnDec.classList.toggle('btn-primary', !enc);
      btnEnc.setAttribute('aria-pressed', String(enc));
      btnDec.setAttribute('aria-pressed', String(!enc));
      padWrap.style.visibility = enc ? '' : 'hidden';
      $('b64uInLabel').textContent = enc ? 'Text' : 'Base64URL or Base64';
      $('b64uOutLabel').textContent = enc ? 'Base64URL' : 'Decoded text';
      input.placeholder = enc ? 'Type or paste text to encode...' : 'Paste Base64URL to decode...';
      run();
    }

    function copy() {
      if (!output.value) { say('Nothing to copy yet.'); return; }
      var done = function () { say('Copied.'); };
      var fallback = function () { output.focus(); output.select(); if (document.execCommand('copy')) done(); else say('Press Ctrl+C or Cmd+C to copy.'); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(output.value).then(done, fallback);
      else fallback();
    }

    input.addEventListener('input', run);
    pad.addEventListener('change', run);
    modeField.addEventListener('input', function () { setMode(modeField.value === 'decode' ? 'decode' : 'encode'); });
    btnEnc.addEventListener('click', function () { setMode('encode'); });
    btnDec.addEventListener('click', function () { setMode('decode'); });
    $('b64uCopy').addEventListener('click', copy);
    $('b64uClear').addEventListener('click', function () { input.value = ''; run(); input.focus(); });
    $('b64uSwap').addEventListener('click', function () {
      if (output.value) input.value = output.value;
      setMode(mode === 'encode' ? 'decode' : 'encode');
    });
    /* The site-wide Ctrl/Cmd+Enter shortcut expects the other Base64 tool's boxes, so handle it here. */
    window.addEventListener('keydown', function (e) {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') { e.preventDefault(); e.stopImmediatePropagation(); run(); }
    }, true);

    if (!input.value) input.value = 'José? sent >>> ok';
    setMode('encode');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})(typeof window !== 'undefined' ? window : globalThis);
