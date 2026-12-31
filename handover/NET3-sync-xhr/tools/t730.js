// NET3 offline harness for recipe 730. Cuts the REAL net2Http helper, net3 helpers and ja() out of a translator,
// runs them against a slow local mock HTTP server with stand-ins for the runtime around them.
// usage: ELECTRON_RUN_AS_NODE=1 KiroCrew.exe t730.js <translator with 700+730> <translator with 700 only> [--mutants]
'use strict';
const fs = require('fs'), http = require('http'), cp = require('child_process');
const NEWF = process.argv[2], OLDF = process.argv[3], MUT = process.argv.includes('--mutants');
const cut = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i + 1); if (i < 0 || j < 0) throw new Error('cut ' + a); return s.slice(i, j); };
const YIELD = { yield: true };
let pass = 0, fail = 0; const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? 'ok   ' : 'FAIL ') + m); return c; };

// ---- slow mock server --------------------------------------------------------------------------------------------
// the server runs in its own process (mock.js): the sync XHR stand-in blocks THIS process, as a page's would
const srvProc = cp.spawn(process.execPath, [require('path').join(__dirname, 'mock.js')], { env: Object.assign({}, process.env, { ELECTRON_RUN_AS_NODE: '1' }), stdio: ['pipe', 'pipe', 'inherit'] });
let PORT = 0;
const srv = { address: () => ({ port: PORT }), close: () => { try { srvProc.stdin.end(); srvProc.kill(); } catch (e) {} },
  listen(_p, _h, cb) { let buf = ''; srvProc.stdout.on('data', d => { buf += d; const m = /PORT (\d+)/.exec(buf); if (m && !PORT) { PORT = +m[1]; cb(); } }); } };

// ---- browser stand-ins -------------------------------------------------------------------------------------------
// Sync XHR: really blocks this thread (a child process does the request), like a page's synchronous XMLHttpRequest.
function SyncXHR() { this.h = []; }
SyncXHR.count = 0;
SyncXHR.prototype.open = function (m, u, a) { if (a !== false) throw new Error('async xhr'); this.m = m; this.u = u; };
SyncXHR.prototype.overrideMimeType = function () {};
SyncXHR.prototype.setRequestHeader = function (k, v) { this.h.push([k, v]); };
SyncXHR.prototype.send = function () {
  SyncXHR.count++;
  const js = `const u=new URL(${JSON.stringify(this.u)});require('http').get(u,r=>{const c=[];r.on('data',d=>c.push(d));r.on('end',()=>process.stdout.write(JSON.stringify({s:r.statusCode,t:r.statusMessage,h:r.rawHeaders,b:Buffer.concat(c).toString('base64')})))})`;
  const o = JSON.parse(cp.execFileSync(process.execPath, ['-e', js], { env: Object.assign({}, process.env, { ELECTRON_RUN_AS_NODE: '1' }) }).toString());
  this.status = o.s; this.statusText = o.t; const b = Buffer.from(o.b, 'base64'); this.responseText = Array.from(b, x => String.fromCharCode(0xf700 | x)).join('');
  const lines = []; for (let i = 0; i < o.h.length; i += 2) lines.push(o.h[i] + ': ' + o.h[i + 1]); this._hdr = lines.join('\r\n');
};
SyncXHR.prototype.getAllResponseHeaders = function () { return this._hdr; };

function build(file, mutate) {
  let s = fs.readFileSync(file, 'utf8'); if (mutate) s = mutate(s);
  const net2 = cut(s, 'var net2Http=(function(){', 'let ra=function');
  const has3 = s.includes('var net3Sinks=');
  const net3 = has3 ? cut(s, 'var net3Sinks=', 'function ja(a,n,r,i,e,l){') : '';
  const ja = cut(s, 'function ja(a,n,r,i,e,l){', 'function En(');
  const take = has3 ? /_net3Fut:(this\._net3Next\?\[this\._net3Next,this\._net3Next=null\]\[0\]:null)\}/.exec(s) : null;
  const tail = has3 ? /fa\(e,i,4,Sn\(\)\+2\);(t&&t\._net3Fut&&net3Settle\(e,t\))\}function Mn\(/.exec(s) : null;
  const U = { _bgActiveFiber: null, _bgNativeDepth: 0, _execDepth: 0, notified: 0, _bgYieldWait(o, ms) { U._bgActiveFiber.waitObj = o; throw YIELD; }, _bgNotifyObject(o) { U.notified++; const f = fibers.find(x => x.waitObj === o); f && setImmediate(() => step(f)); } };
  const fibers = [];
  const W = (cls, msg) => ({ __cls: cls, msg: String(msg) });
  const env = { U, W, fc: 'java/io/', ia: () => {}, lu: x => String(x), uc: 'java/util/concurrent/', lc: 'java/lang/', xc: [], wc: '()Ljava/lang/Object;', oh: YIELD,
    pu: x => String(x), ha: () => { throw new Error('ha'); }, Wt: code => ({ insns: code.insns }), yn: () => null, __s3V: () => 1,
    globalThis: { fetch: global.fetch, XMLHttpRequest: SyncXHR, AbortController: global.AbortController }, console: { info: m => env.logs.push(m), warn: () => {} }, logs: [] };
  const names = Object.keys(env).filter(k => k !== 'logs');
  const mod = new Function(...names, net2 + ';' + net3 + ';' + ja + ';return{net2Http:net2Http,ja:ja,net3Settle:typeof net3Settle=="function"?net3Settle:null};')(...names.map(k => env[k]));
  // runtime stand-in (a): classes are plain objects; compiled methods carry code.insns and a cp
  const classes = {}; const a = {
    _execDepth: 0, newInstance: cls => ({ __cls: cls }), isInstanceOf: () => false, _getClassName: o => o.__cls,
    _resolveClassNoInit: n => classes[n] || null, _lookupMethodHierarchy: (C, n, d) => C.methods[n + d] || null,
    _settleFuture(f, v, e) { f._val = v; f._err = e; f._done = true; },
    _resolveBgEntryFrame: t => ({ cls: classes[t.__cls], method: classes[t.__cls].methods['run()V'].fn.__methodDef, retDesc: 'V' }),
    invokeInterface: (t, i, n) => t.body(), // old inline path: the task body runs right here, on the caller
    _runBgRunnable(t, fr, ex) { const fib = { body: t.body, done: false }; fib._net3Fut = take ? new Function(take[1] === '' ? '' : 'return ' + take[1]).call(a) : null; fibers.push(fib); step(fib); },
  };
  function step(f) { // one Sa slice: fiber active, native depth 0; a YIELD waits for notify (or the 250 ms recheck)
    if (f.done) return; const prevF = U._bgActiveFiber; U._bgActiveFiber = f; U._bgNativeDepth = 0;
    try { f.ret = f.body(); f.done = true; } catch (e) { if (e === YIELD) { f.timer && clearTimeout(f.timer); f.timer = setTimeout(() => step(f), 250); return; } f.done = true; f._net3Err = e; }
    finally { U._bgActiveFiber = prevF; }
    f.timer && clearTimeout(f.timer); const t = f, e = a; tail ? new Function('t', 'e', 'net3Settle', tail[1])(t, e, mod.net3Settle) : null;
  }
  return { mod, a, U, env, classes, fibers };
}
// a mod class whose run() calls a static helper that calls URLConnection.getInputStream (OneConfig's shape)
function defineTask(B, sink) {
  const helper = { code: { insns: [{ op: 182, idx: 1 }] }, name: 'setupConnection', descriptor: '()V' };
  B.classes['mod/NetworkUtils'] = { name: 'mod/NetworkUtils', cp: [null, { owner: sink ? 'java/net/HttpURLConnection' : 'java/lang/StringBuilder', name: sink ? 'getInputStream' : 'append', descriptor: '()V' }], methods: {} };
  B.classes['mod/NetworkUtils'].methods['setupConnection()V'] = { fn: { __isCompiled: true, __methodDef: helper, __clsObj: B.classes['mod/NetworkUtils'] } };
  const run = { code: { insns: [{ op: 184, idx: 1 }] }, name: 'run', descriptor: '()V' };
  B.classes['mod/Task'] = { name: 'mod/Task', cp: [null, { owner: 'mod/NetworkUtils', name: 'setupConnection', descriptor: '()V' }], methods: { 'run()V': { fn: { __isCompiled: true, __methodDef: run, __clsObj: null } } } };
  B.classes['mod/Task'].methods['run()V'].fn.__clsObj = B.classes['mod/Task'];
}
const conn = (url, c, r) => ({ _url: { _raw: url }, _headers: Object.assign(Object.create(null), { Accept: '*/*', 'User-Agent': 'Java/21' }), _connectTimeout: c | 0, _readTimeout: r | 0 });
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function submitAndWait(B, url, c, r, sink = true) {
  defineTask(B, sink); const cn = conn(url, c, r); let out = null;
  const task = { __cls: 'mod/Task', body: () => { if (!sink) return 'local'; try { const st = B.mod.net2Http.stream(cn); return { bytes: Buffer.from(st._bytes), headers: cn._responseHeaders, status: cn._net2.status }; } catch (e) { if (e === YIELD) throw e; if (e && e.__cls) { return { err: e, status: cn._net2 && cn._net2.status, errBody: B.mod.net2Http.errorStream(cn) }; } throw e; } } };
  let maxGap = 0, last = Date.now(); const hb = setInterval(() => { const n = Date.now(); maxGap = Math.max(maxGap, n - last); last = n; }, 5);
  await sleep(20); last = Date.now();
  const t0 = Date.now(); const fut = B.mod.ja(B.a, task, false, null, 'java/util/concurrent/Future', { __cls: 'pool' }); const submitMs = Date.now() - t0;
  for (let i = 0; i < 400 && !(fut._done); i++) await sleep(25);
  clearInterval(hb); maxGap = Math.max(maxGap, Date.now() - last);
  out = fut._done ? (fut._val !== undefined ? fut._val : null) : 'NOT DONE';
  return { fut, out, submitMs, maxGap, xhr: SyncXHR.count };
}

async function suite(mutName, mutate) {
  let p0 = pass, f0 = fail; const quiet = !!mutName; const log = console.log; if (quiet) console.log = () => {};
  const base = `http://127.0.0.1:${srv.address().port}`;
  try {
    // 1. old path (700 only): a background-on-PC task submitted from the render thread blocks the thread
    SyncXHR.count = 0; const O = build(OLDF); const o1 = await submitAndWait(O, base + '/slow');
    ok(o1.xhr === 1 && o1.submitMs >= 1100 && o1.maxGap >= 1100, `old: submit ran inline, sync XHR blocked the thread ${o1.submitMs} ms (max heartbeat gap ${o1.maxGap} ms)`);
    // 2. new path: same task returns at once, the page keeps beating, fetch on a fiber, no XHR
    SyncXHR.count = 0; const N = build(NEWF, mutate); const n1 = await submitAndWait(N, base + '/slow');
    ok(n1.xhr === 0 && n1.submitMs < 100 && n1.maxGap < 150, `new: submit returned in ${n1.submitMs} ms, max heartbeat gap ${n1.maxGap} ms, ${n1.xhr} sync XHR`);
    ok(n1.fut._done && n1.out === null && n1.fut._err === null, 'new: Future settles when the fiber ends (Runnable result null)');
    ok(N.fibers.length === 1 && N.fibers[0].done && Buffer.isBuffer(N.fibers[0].ret.bytes), 'new: task body ran on the background fiber');
    const ob = o1.out === null ? null : null; // submit(Runnable) value is null on both; compare the bodies the task saw
    const oldSeen = O.fibers.length ? null : null;
    // 3. identical bytes / headers / status: run the task body directly on each path and compare
    for (const path of ['/slow', '/404', '/500']) {
      const Oo = build(OLDF), Nn = build(NEWF, mutate); defineTask(Oo, true); defineTask(Nn, true);
      const co = conn(base + path, 0, 0), cn2 = conn(base + path, 0, 0);
      const grab = (B, c) => { try { const st = B.mod.net2Http.stream(c); return { bytes: Buffer.from(st._bytes).toString('hex'), status: c._net2.status, text: c._net2.statusText, h: JSON.stringify(Object.entries(c._responseHeaders).filter(([k]) => k !== 'date' && k !== 'connection' && k !== 'keep-alive').sort()) }; } catch (e) { if (e === YIELD) throw e; const es = B.mod.net2Http.errorStream(c); return { err: e.__cls + ':' + e.msg, status: c._net2.status, text: c._net2.statusText, eb: es ? Buffer.from(es._bytes).toString('hex') : null, h: JSON.stringify(Object.entries(c._responseHeaders || {}).filter(([k]) => k !== 'date' && k !== 'connection' && k !== 'keep-alive').sort()) }; } };
      const vo = grab(Oo, co);
      const fib = { body: () => grab(Nn, cn2), done: false }; Nn.fibers.push(fib);
      // step the fiber by hand with the same rules as above
      const res = await new Promise(res => { const tick = () => { Nn.U._bgActiveFiber = fib; try { res(fib.body()); } catch (e) { if (e !== YIELD) res({ thrown: String(e) }); else setTimeout(tick, 50); } finally { Nn.U._bgActiveFiber = null; } }; tick(); });
      ok(JSON.stringify(vo) === JSON.stringify(res), `same answer on both paths for ${path}: status ${res.status} ${res.err ? res.err.split(':')[0].split('/').pop() : 'bytes ' + (res.bytes || '').length / 2}`);
    }
    // 4. timeouts on the fiber path
    const runFib = async (B, url, c, r) => { defineTask(B, true); const cc = conn(url, c, r); const t0 = Date.now(); const fib = { body: () => { try { const st = B.mod.net2Http.stream(cc); return 'ok ' + st._bytes.length; } catch (e) { if (e === YIELD) throw e; return e.__cls + ': ' + e.msg; } } };
      const v = await new Promise(res => { const tick = () => { B.U._bgActiveFiber = fib; try { res(fib.body()); } catch (e) { if (e !== YIELD) res(String(e)); else setTimeout(tick, 50); } finally { B.U._bgActiveFiber = null; } }; tick(); }); return { v, ms: Date.now() - t0 }; };
    const t1 = await runFib(build(NEWF, mutate), base + '/slowhead', 500, 1000);
    ok(/SocketTimeoutException: Read timed out/.test(t1.v) && t1.ms >= 1400 && t1.ms < 2300, `connect 500 + read 1000, headers after 2.5 s -> ${t1.v} at ${t1.ms} ms`);
    const t2 = await runFib(build(NEWF, mutate), base + '/trickle', 1000, 1000);
    ok(t2.v === 'ok 3000', `read 1000, body chunk every 400 ms for 2.4 s -> ${t2.v} at ${t2.ms} ms (PC: no timeout)`);
    const t2o = await runFib(build(OLDF), base + '/trickle', 1000, 1000);
    ok(/SocketTimeoutException/.test(t2o.v), `(700 alone on the same trickle: ${t2o.v} at ${t2o.ms} ms, a timeout a PC would not have)`);
    const t3 = await runFib(build(NEWF, mutate), base + '/slowhead', 500, 0);
    ok(t3.v === 'ok 4', `connect 500, read 0 (infinite), headers after 2.5 s -> ${t3.v} (no timeout added)`);
    const t4 = await runFib(build(NEWF, mutate), base + '/trickle', 0, 300);
    ok(/SocketTimeoutException/.test(t4.v), `read 300 < 400 ms chunk gap -> ${t4.v} at ${t4.ms} ms`);
    // 5. a task that cannot reach the network keeps the inline path (same as before)
    SyncXHR.count = 0; const L = build(NEWF, mutate); const l1 = await submitAndWait(L, base + '/slow', 0, 0, false);
    ok(L.fibers.length === 0 && l1.fut._done === true && l1.submitMs < 50, 'non-network task: still inline, completed Future returned at once');
    // 6. a task exception goes into the Future
    { const B = build(NEWF, mutate); defineTask(B, true); const task = { __cls: 'mod/Task', body: () => { throw { __cls: 'java/lang/IllegalStateException', msg: 'x' }; } };
      const f = B.mod.ja(B.a, task, false, null, 'java/util/concurrent/Future', {}); ok(f._done && f._err && f._err.__cls === 'java/lang/IllegalStateException', 'task exception settles the Future exceptionally'); }
    ok(N.env.logs.some(m => /NET3 ExecutorService\.submit -> background fiber .*mod\/Task\.run\(\)V/.test(m)), 'one Console line names the moved task');
  } catch (e) { fail++; log('FAIL harness error ' + (e && e.stack || e)); }
  console.log = log;
  return { p: pass - p0, f: fail - f0 };
}

srv.listen(0, '127.0.0.1', async () => {
  const r = await suite();
  console.log(`${r.p} pass, ${r.f} fail`);
  if (MUT) {
    const muts = [
      ['sink lookup broken', s => s.replace('if(1===net3Sinks[e.owner+"."+e.name]){hit=!0;break}', 'if(2===net3Sinks[e.owner+"."+e.name]){hit=!0;break}')],
      ['submit gate removed', s => s.replace('var net3J=net3Submit(a,n,r,i,e,l);if(net3J)return net3J;', '')],
      ['no settle on fiber end', s => s.replace(';t&&t._net3Fut&&net3Settle(e,t)}function Mn(', ';t&&t._net3Fut&&0}function Mn(')],
      ['read deadline not reset per chunk', s => s.replace('0<plan.net3R&&(rec.deadline=Date.now()+plan.net3R);return net3Pump()', 'return net3Pump()')],
      ['header deadline ignores a 0 timeout', s => s.replace('if(0<plan.net3C&&0<plan.net3R)rec.deadline=', 'if(0<plan.limit)rec.deadline=')],
    ];
    for (const [name, m] of muts) { const p0 = pass, f0 = fail; const x = await suite(name, m); pass = p0; fail = f0; console.log(`mutant "${name}": ${x.f > 0 ? 'CAUGHT' : 'MISSED'} (${x.f} checks failed)`); }
  }
  srv.close(); process.exit(fail ? 1 : 0);
});
