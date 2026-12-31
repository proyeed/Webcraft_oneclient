// NET2 offline test of recipe 700's net2Http helper, cut from a PATCHED translator, run with stand-ins.
// usage: ELECTRON_RUN_AS_NODE=1 KiroCrew.exe t700.js <patched translator>
'use strict';
const fs = require('fs');
const file = process.argv[2];
const s = fs.readFileSync(file, 'utf8');
const a = s.indexOf('var net2Http=(function(){'), b = s.indexOf('let ra=function', a);
if (a < 0 || b < 0) { console.log('helper not found'); process.exit(2); }
const helper = s.slice(a, b);
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log('ok   ' + m); } else { fail++; console.log('FAIL ' + m); } };
const YIELD = { yield: true };
function make(env) {
  const U = env.U, fc = 'java/io/';
  const W = (cls, msg) => ({ __cls: cls, msg: String(msg) });
  const ia = (u, where) => { const r = (u && (u._raw || u._str)) || ''; if (/sessionserver\.mojang\.com/.test(r)) throw W('java/lang/SecurityException', 'Access to protected auth domain blocked: ' + r); };
  const lu = x => String(x).replace(/token=[^&]*/, 'token=[REDACTED]');
  const g = { fetch: env.fetch, XMLHttpRequest: env.XHR, AbortController: global.AbortController };
  const fn = new Function('U', 'W', 'fc', 'ia', 'lu', 'globalThis', 'console', helper + ';return net2Http;');
  const logs = [];
  return { net: fn(U, W, fc, ia, lu, g, { info: m => logs.push(m) }), logs };
}
function fiberU() {
  const U = { _bgActiveFiber: { _retryInvoke: false }, _bgNativeDepth: 0, notified: 0,
    _bgYieldWait(obj, ms) { U.waitObj = obj; U.waitMs = ms; throw YIELD; }, _bgNotifyObject(obj) { U.notified++; } };
  return U;
}
function resp(status, body, headers, statusText) {
  const h = new Map(Object.entries(headers || {}));
  return { status, statusText: statusText || '', headers: { forEach(cb) { for (const [k, v] of h) cb(v, k.toLowerCase()); } },
    arrayBuffer: () => Promise.resolve(new Uint8Array(body).buffer) };
}
const conn = (url, extra) => Object.assign({ _url: { _raw: url }, _headers: Object.create(null) }, extra || {});
const flush = () => new Promise(r => setTimeout(r, 0));
const callRetry = async (U, f) => { for (let i = 0; i < 20; i++) { try { return f(); } catch (e) { if (e !== YIELD) throw e; ok(U._bgActiveFiber._retryInvoke === true, 'yield sets _retryInvoke'); U._bgActiveFiber._retryInvoke = false; await flush(); } } throw new Error('never settled'); };

(async () => {
  // 1. fiber path: GET, yield, response, headers
  { const U = fiberU(); let seen;
    const { net, logs } = make({ U, fetch: (url, init) => { seen = { url, init }; return Promise.resolve(resp(200, [1, 2, 3, 250], { 'Content-Type': 'audio/ogg', 'Content-Encoding': 'gzip', 'Content-Length': '99', ETag: 'x' }, 'OK')); } });
    const c = conn('https://raw.githubusercontent.com/Polyfrost/OneConfig/v1/sounds/ambient/lullaby.ogg');
    c._headers['User-Agent'] = 'Mozilla/5.0'; c._headers['Accept'] = 'audio/*'; c._connectTimeout = 5000; c._readTimeout = 5000;
    let first; try { net.stream(c); } catch (e) { first = e; }
    ok(first === YIELD && U.waitObj === c._net2 && U.waitMs === 250, 'fiber: first call starts fetch and yields on the request record');
    ok(seen.url === c._url._raw && seen.init.method === 'GET' && seen.init.credentials === 'omit' && seen.init.redirect === 'follow' && seen.init.body === null, 'fiber: fetch gets URL, GET, credentials omit, no body');
    ok(JSON.stringify(seen.init.headers) === JSON.stringify([['Accept', 'audio/*']]), 'fiber: User-Agent dropped, Accept kept');
    const st = await callRetry(U, () => net.stream(c));
    ok(st.__cls === 'java/io/ByteArrayInputStream' && Array.from(st._bytes).join() === '1,2,3,250', 'fiber: stream bytes equal the response body');
    ok(U.notified === 1, 'fiber: _bgNotifyObject called once when fetch settles');
    ok(c._responseHeaders['content-type'] === 'audio/ogg' && !('content-encoding' in c._responseHeaders) && !('content-length' in c._responseHeaders) && c._responseHeaders.etag === 'x', 'fiber: headers lower-case, content-encoding/length dropped');
    ok(net.header(c, 'Content-Type') === 'audio/ogg' && net.header(c, 'nope') === null, 'header(): case-insensitive, null when missing');
    ok(logs.length === 1 && /NET2 URLConnection GET https:\/\/raw\.githubusercontent\.com\/.*lullaby\.ogg -> HTTP 200 \(4 bytes\)$/.test(logs[0]), 'one Console line: ' + logs[0]);
  }
  // 2. POST from GET + getOutputStream, body bytes
  { const U = fiberU(); let seen;
    const { net } = make({ U, fetch: (url, init) => { seen = init; return Promise.resolve(resp(201, [79, 75], {})); } });
    const c = conn('https://example.org/api'); const out = net.output(c); out._chunks.push(123, 125);
    ok(net.output(c) === out, 'getOutputStream returns the same stream each time');
    const r = await callRetry(U, () => net.exchange(c));
    ok(seen.method === 'POST' && Array.from(seen.body).join() === '123,125' && r.status === 201, 'GET + output -> POST with the written bytes');
  }
  // 3. HTTP errors
  { const U = fiberU();
    const { net } = make({ U, fetch: url => Promise.resolve(/missing/.test(url) ? resp(404, [], {}) : resp(500, [69, 82], {}, 'Internal Server Error')) });
    const c404 = conn('https://example.org/missing'); let e1;
    try { await callRetry(U, () => net.stream(c404)); } catch (e) { e1 = e; }
    ok(e1 && e1.__cls === 'java/io/FileNotFoundException', '404 -> FileNotFoundException');
    ok(net.errorStream(c404) === null, '404 with empty body -> getErrorStream null');
    const c500 = conn('https://example.org/boom'); let e2;
    try { await callRetry(U, () => net.stream(c500)); } catch (e) { e2 = e; }
    ok(e2 && e2.__cls === 'java/io/IOException' && /Server returned HTTP response code: 500 for URL/.test(e2.msg), '500 -> IOException with the JDK text');
    ok(net.exchange(c500).status === 500 && net.exchange(c500).statusText === 'Internal Server Error', 'getResponseCode/Message give 500 / the real text');
    ok(Array.from(net.errorStream(c500)._bytes).join() === '69,82', '500 -> getErrorStream has the body');
    ok(net.errorStream(conn('https://example.org/never')) === null, 'getErrorStream before any request -> null (does not connect)');
  }
  // 4. network/CORS failure
  { const U = fiberU();
    const { net, logs } = make({ U, fetch: () => Promise.reject(new TypeError('Failed to fetch')) });
    const c = conn('https://data-v2.polyfrost.org/oneconfig/third-party-mod-categories.json'); let e;
    try { await callRetry(U, () => net.stream(c)); } catch (x) { e = x; }
    ok(e && e.__cls === 'java/io/IOException' && /TypeError: Failed to fetch \(a browser reports a CORS refusal/.test(e.msg), 'fetch TypeError -> IOException with the browser reason');
    ok(net.header(c, 'content-type') === null && net.quiet(c, r => 1, -1) === -1, 'failed request: getHeaderField null, getContentLength -1');
    ok(/failed: TypeError: Failed to fetch$/.test(logs[0]), 'failure logged once: ' + logs[0]);
  }
  // 5. sync XHR path (no fiber)
  { const U = { _bgActiveFiber: null, _bgNativeDepth: 0 }; const made = [];
    class X { constructor() { made.push(this); this.h = []; }
      open(m, u, async) { this.m = m; this.u = u; this.async = async; } overrideMimeType(t) { this.mime = t; } setRequestHeader(k, v) { this.h.push([k, v]); }
      send(b) { this.b = b; if (/down/.test(this.u)) { this.status = 0; return; } this.status = 200; this.statusText = 'OK'; this.responseText = String.fromCharCode(0xf7ff, 0x41, 0xf780); }
      getAllResponseHeaders() { return 'content-type: application/json\r\ncontent-encoding: gzip\r\n'; } }
    const { net, logs } = make({ U, fetch: () => { throw new Error('fetch must not be used without a fiber'); }, XHR: X });
    const c = conn('https://raw.githubusercontent.com/Polyfrost/CrashData/main/crashes.json');
    const st = net.stream(c);
    ok(made[0].async === false && made[0].mime === 'text/plain; charset=x-user-defined', 'render thread: synchronous XHR with x-user-defined');
    ok(Array.from(st._bytes).join() === '255,65,128', 'sync XHR bytes = low byte of each char');
    ok(c._responseHeaders['content-type'] === 'application/json' && !('content-encoding' in c._responseHeaders), 'sync XHR headers parsed, content-encoding dropped');
    ok(/\[sync XHR\]$/.test(logs[0]), 'sync request logged as [sync XHR]');
    let e; try { net.stream(conn('https://down.example/x')); } catch (x) { e = x; }
    ok(e && /NetworkError/.test(e.msg), 'sync XHR status 0 -> IOException NetworkError');
    const U2 = { _bgActiveFiber: { }, _bgNativeDepth: 1, _bgYieldWait() { throw new Error('must not yield at native depth 1'); } };
    const m2 = make({ U: U2, fetch: () => { throw new Error('no fetch at depth 1'); }, XHR: X });
    ok(m2.net.stream(conn('https://raw.githubusercontent.com/a')).__cls === 'java/io/ByteArrayInputStream', 'fiber at native depth 1 (not __waits caller) -> sync XHR, no yield');
  }
  // 6. auth guard, non-http
  { const U = fiberU(); let called = 0;
    const { net } = make({ U, fetch: () => { called++; return Promise.resolve(resp(200, [], {})); } });
    let e; try { net.stream(conn('https://sessionserver.mojang.com/session/minecraft/join')); } catch (x) { e = x; }
    ok(e && e.__cls === 'java/lang/SecurityException' && called === 0, 'protected auth domain refused by ia() before any request');
    let e2; try { net.stream(conn('ftp://example.org/x')); } catch (x) { e2 = x; }
    ok(e2 && /not an http\(s\) URL/.test(e2.msg) && called === 0, 'non-http URL refused');
  }
  // 7. timeout
  { const U = fiberU(); let aborted = false;
    const { net } = make({ U, fetch: (u, init) => { init.signal && init.signal.addEventListener('abort', () => { aborted = true; }); return new Promise(() => {}); } });
    const c = conn('https://slow.example/x'); c._connectTimeout = 1; c._readTimeout = 1;
    try { net.stream(c); } catch (e) {}
    await new Promise(r => setTimeout(r, 10));
    let e; try { net.stream(c); } catch (x) { e = x; }
    ok(e && e.__cls === 'java/net/SocketTimeoutException' && aborted, 'past connect+read timeout -> SocketTimeoutException, fetch aborted');
  }
  // 8. URL.openStream holder
  { const U = fiberU(); let n = 0;
    const { net } = make({ U, fetch: () => { n++; return Promise.resolve(resp(200, [7], {})); } });
    const url = { _raw: 'https://raw.githubusercontent.com/Polyfrost/VanillaHUD/main/tablist_uuids.json' };
    try { net.openUrl(url); } catch (e) { ok(e === YIELD && url._net2Open, 'openStream: pending request kept on the URL across the retry'); }
    const st = await callRetry(U, () => net.openUrl(url));
    ok(Array.from(st._bytes).join() === '7' && url._net2Open === null && n === 1, 'openStream: one fetch, holder cleared after the answer');
    await callRetry(U, () => net.openUrl(url));
    ok(n === 2, 'a second openStream on the same URL sends a new request');
  }
  // 9. natives are marked __waits
  { const { net } = make({ U: fiberU(), fetch: () => {} });
    ok(net.waits(function () { return this; }).__waits === true, 'waits() marks the native __waits');
  }
  console.log(`t700: ${pass} ok, ${fail} FAIL` + (fail ? '' : ', ALL PASS'));
  process.exit(fail ? 1 : 0);
})();
