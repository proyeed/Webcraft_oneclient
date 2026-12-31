// NET4 offline harness for recipe 740 (replaces 730). It cuts the REAL code out of a translator and runs it together:
//   net2Http (700 + 740's timeout entries), the net3/net4 helpers, ja() (ExecutorService.submit), the runtime's
//   _runBgRunnable and _resolveBgEntryFrame, An() (fiber end), the whole CompletableFuture native installer, and
//   the lambda-proxy statements of _invokeDynamic (fast make path and makeProxy path).
// Tasks are built the way Webcraft makes them: a lambda proxy is {__cls,__interfaces,__samName,__samMethodMap,
// __jsCallable,__lambdaSite} (the makeProxy shape, checked against the translator text), and the real proxy
// statements then add __lambdaTarget (Runnable) or __net4Lt (Supplier, 740). Only the bytecode interpreter
// (Sa) and class loading are stand-ins: a "method" is a JS body plus the invoke list the gate walks.
// The slow mock server runs in its own process; the sync XHR stand-in really blocks this process.
// usage: ELECTRON_RUN_AS_NODE=1 KiroCrew.exe t740.js <translator 700+740> <translator 700 only> <translator 700+730> [--mutants]
'use strict';
const fs = require('fs'), path = require('path'), cp = require('child_process');
const NEWF = process.argv[2], OLDF = process.argv[3], F730 = process.argv[4], MUT = process.argv.includes('--mutants');
const cut = (s, a, b, incl) => { const i = s.indexOf(a), j = s.indexOf(b, i + 1); if (i < 0 || j < 0) throw new Error('cut ' + a); return s.slice(i, incl ? j + b.length : j); };
const YIELD = { __bgYield: true, toString: () => 'YIELD' };
let pass = 0, fail = 0; const ok = (c, m) => { c ? pass++ : fail++; console.log((c ? 'ok   ' : 'FAIL ') + m); return c; };
const UC = 'java/util/concurrent/', LC = 'java/lang/';

// ---- slow mock server (own process) ------------------------------------------------------------------------------
const srvProc = cp.spawn(process.execPath, [path.join(__dirname, '..', '..', 'NET4-async-futures', 'tools', 'mock.js')], { env: Object.assign({}, process.env, { ELECTRON_RUN_AS_NODE: '1' }), stdio: ['pipe', 'pipe', 'inherit'] });
let PORT = 0; const ready = new Promise(res => { let buf = ''; srvProc.stdout.on('data', d => { buf += d; const m = /PORT (\d+)/.exec(buf); if (m && !PORT) { PORT = +m[1]; res(); } }); });

// ---- sync XHR stand-in: blocks this thread (child process does the request) -----------------------------------------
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

// ---- build one runtime from a translator's real code ----------------------------------------------------------------
function build(file, mutate) {
  let s = fs.readFileSync(file, 'utf8'); if (mutate) s = mutate(s);
  const net2 = cut(s, 'var net2Http=(function(){', 'let ra=function');
  const hasGate = s.includes('var net3Sinks=');
  const gate = hasGate ? cut(s, 'var net3Sinks=', 'function ja(a,n,r,i,e,l){') : 'var net4MainWait=0;';
  const ja = cut(s, 'function ja(a,n,r,i,e,l){', 'function En(');
  const jaAt = s.indexOf(hasGate ? 'var net3Sinks=' : 'function ja(a,n,r,i,e,l){'), paAt = s.lastIndexOf('function pa(t,a,e,n){', jaAt); const pa = s.slice(paAt, jaAt); // Webcraft's native Executor.execute
  const an = cut(s, 'function An(e,t,a){', 'function Mn(');
  const cf = cut(s, '(l=>{function F(e){', 'l.registerNativeClass(a,{isInterface:!0,methods:ve})})', true);
  const runBg = cut(s, '_runBgRunnable(e,t,a){', ',_bgYieldSleep(e){');
  const resolve = cut(s, '_resolveBgEntryFrame(e){', ',_startBgThread(a){');
  const mk = /if\(T\.make\)return r=T\.make\(\.\.\.c\),[^;]*?,r;/.exec(s)[0];
  const px = /return T\.samIface===lc\+"Runnable"&&\(t\.__lambdaTarget=\{mh:e,captured:u,direct:T\.canFast,bgRunnable:T\.canBg\}\),[^}]*?(?:\}\))?,?0===h&&\(x\.cachedTarget=t\),t\}/.exec(s)[0];
  const shapeOk = s.includes('{__cls:a,__interfaces:r,__samName:l,__samMethodMap:h,__jsCallable:t,__lambdaSite:x}');
  const logs = [], uncaught = [];
  const exc = (cls, msg) => ({ __cls: cls, msg: msg == null ? null : String(msg) });
  const classes = {}, seenF = new Set();
  // runtime stand-in (the page's single runtime: U in net2Http, a in ja, l in the CompletableFuture natives)
  const R = {
    _bgThreads: [], _bgActiveFiber: null, _bgNativeDepth: 0, _bgNextId: 10, _bgVirtualNowMs: 0, _execDepth: 0, _engine: null, _bgSteppingFromMain: false, currentModId: null,
    natives: {}, registerNativeClass(n, d) { R.natives[n] = d; },
    get definedClasses() { return new Map(Object.entries(classes)); }, nativeClasses: new Map(), resolveClassName: n => n, // NET5: 740b peeks defined classes
    makeException: exc, wrapException: e => (e && e.__cls ? e : exc(LC + 'RuntimeException', String(e))),
    newInstance: cls => ({ __cls: cls }), _getClassName: o => o.__cls,
    isInstanceOf: (o, c) => !!o && (o.__cls === c || (o.__supers || []).includes(c) || (o.__interfaces || []).includes(c)),
    _resolveClassNoInit: n => classes[n] || null, loadClass: n => classes[n] || null,
    _lookupMethodHierarchy: (C, n, d) => (C && C.methods[n + d]) || null,
    _getCompiledOrNativeMethod: (C, n, d) => (C && C.methods[n + d]) || null,
    invokeInterface(o, i, n, d, args) { // compiled/native call through an interface
      if (o.__cls === UC + 'ThreadPoolExecutor' && n === 'execute') return mod.pa(R, o, args[0]);
      if (o.__samMethodMap && typeof o.__jsCallable === 'function') return o.__jsCallable.apply(o, args || []);
      const C = classes[o.__cls], m = C && C.methods[n + d]; if (!m) throw new Error('no method ' + o.__cls + '.' + n + d); return m.fn.__methodDef.js(o, ...(args || []));
    },
    invokeVirtual(o, n, d, args) { if (n === 'toMillis') return o.ms(args[0]); if (n === 'addSuppressed') return; throw new Error('invokeVirtual ' + n); },
    _invokeMethodHandle(mh, args) { const C = classes[mh.owner]; return C.methods[mh.name + mh.descriptor].fn.__methodDef.js(...args); },
    hasBackgroundWork: () => R._bgThreads.some(f => !f.done && (f.state === 'RUNNABLE' || (f.state === 'WAITING' && Date.now() >= f.wakeAt))),
    stepBackgroundThreads(ms) { let n = 0; for (const f of R._bgThreads.slice()) if (!f.done && (f.state === 'RUNNABLE' || (f.state === 'WAITING' && Date.now() >= f.wakeAt))) { Sa(R, f); n++; } return n; },
    _bgYieldWait(o, ms) { const f = R._bgActiveFiber; f.state = 'WAITING'; f.waitObj = o; f.wakeAt = Date.now() + (ms || 250); throw YIELD; },
    _bgYieldQueue(q) { const f = R._bgActiveFiber; f.state = 'WAITING'; f.waitObj = q; f.wakeAt = Date.now() + 25; throw YIELD; },
    _bgNotifyObject(o) { for (const f of R._bgThreads) if (!f.done && f.waitObj === o) { f.state = 'RUNNABLE'; f.waitObj = null; } },
  };
  // Sa stand-in: run the fiber's entry frame; a YIELD parks it, the return value / exception end it as Sa + 730-e/f do
  function Sa(l, t) {
    const B = l._bgActiveFiber, D = l._bgNativeDepth; l._bgActiveFiber = t; l._bgNativeDepth = 0; t.state = 'RUNNABLE'; seenF.add(t);
    try { const fr = t.frames[0]; const v = fr.method.js(...fr.args); t.frames.pop(); t._net3Fut && (t._net3Ret = v); AnF(l, t); }
    catch (e) { if (e === YIELD) return; t.frames.length = 0; t._net3Fut ? t._net3Err = e : uncaught.push(e); AnF(l, t); }
    finally { l._bgActiveFiber = B; l._bgNativeDepth = D; }
  }
  const env = { U: R, W: exc, fc: 'java/io/', ia: () => {}, lu: x => String(x), uc: UC, lc: LC, cc: 'java/util/function/', xc: [], wc: '()Ljava/lang/Object;', oh: YIELD,
    pu: x => String(x && x.msg || x), ha: () => { throw new Error('ha'); }, Wt: code => ({ insns: code.insns }), __s3V: () => 1,
    yn: (cls, method, args) => ({ cls, method, args, retDesc: method.descriptor.slice(method.descriptor.indexOf(')') + 1) }),
    xn: (rt, C, mh) => C && C.methods[mh.name + mh.descriptor], Ut: () => 0, Sn: () => performance.now(), Sa: (l, t) => Sa(l, t), ga: (l, th, ex, e) => uncaught.push(e),
    ca: () => {}, fa: () => {}, jc: LC + 'NullPointerException', Do: LC + 'IllegalStateException', Mc: () => false, Jc: 'java/util/function/Function', Ac: '(Ljava/lang/Object;)Ljava/lang/Object;',
    Gc: '(Ljava/lang/Object;Ljava/lang/Object;)Ljava/lang/Object;', Fo: 'java/util/function/Consumer', Vo: '(Ljava/lang/Object;)V', _c: LC + 'Object', Kc: '()Ljava/lang/String;',
    au: f => f, Tc: o => o, ac: Object.assign, nc: Object.keys, ma: (rt, e) => e.__cls.replace(/\//g, '.') + (e.msg != null ? ': ' + e.msg : ''),
    uh: (rt, e) => Object.assign(exc(UC + 'ExecutionException', 'wrapped'), { cause: e }),
    globalThis: { fetch: global.fetch, XMLHttpRequest: SyncXHR, AbortController: global.AbortController }, console: { info: m => logs.push(m), warn: m => logs.push('WARN ' + m) } };
  const names = Object.keys(env);
  const body = net2 + ';' + pa + ';' + gate + ';' + ja + ';' + an + ';'
    + 'var RT={' + runBg + ',' + resolve + '};'
    + 'function mkMake(T,c,x,h){var r;' + mk + '}'
    + 'function mkProxy(T,e,u,x,h,fn){let t=T.makeProxy(fn);' + px
    + ';return{net2Http,pa,ja,An,RT,mkMake,mkProxy,installCF:' + cf + ',net3Settle:typeof net3Settle=="function"?net3Settle:null,mainWait:()=>net4MainWait};';
  let mod; mod = new Function(...names, body)(...names.map(k => env[k]));
  const AnF = mod.An;
  R._runBgRunnable = mod.RT._runBgRunnable; R._resolveBgEntryFrame = mod.RT._resolveBgEntryFrame;
  mod.installCF(R);
  const CF = R.natives[UC + 'CompletableFuture'];
  // Java-level helpers -------------------------------------------------------------------------------------------
  const cfStatic = (sig, ...a) => CF.staticMethods[sig](...a);
  const cfCall = (f, sig, ...a) => CF.methods[sig].apply(f, a);
  function defClass(name, methods, supers) { // methods: {key: {code:[{op,owner,name,descriptor}], js}}
    const C = { name, cp: [null], methods: {}, __supers: supers || [] };
    for (const k in methods) { const m = methods[k], insns = (m.calls || []).map(c => { C.cp.push(c); return { op: c.op || 184, idx: C.cp.length - 1 }; });
      const def = { name: k.slice(0, k.indexOf('(')), descriptor: k.slice(k.indexOf('(')), code: { insns }, js: m.js };
      C.methods[k] = { fn: { __isCompiled: true, __methodDef: def, __clsObj: C } }; }
    classes[name] = C; return C;
  }
  // a lambda proxy, made with the translator's own proxy statements. via: 'make' (compiled fast path) or 'proxy'
  function lambda(sam, samName, implOwner, implName, implDesc, captured, via) {
    const site = { cls: { name: implOwner }, cachedTarget: null };
    const T = { samIface: sam, implMh: { owner: implOwner, name: implName, descriptor: implDesc, referenceKind: 6 }, canFast: true, canBg: true, make: null };
    const shape = fn => ({ __cls: sam, __interfaces: [sam], __samName: samName, __samMethodMap: { [samName]: fn }, __jsCallable: fn, __lambdaSite: site });
    const call = (...args) => R._invokeMethodHandle(T.implMh, captured.concat(args));
    T.makeProxy = shape;
    if (via === 'make') { T.make = (...c) => shape((...args) => R._invokeMethodHandle(T.implMh, c.concat(args))); return mod.mkMake(T, captured, site, captured.length); }
    return mod.mkProxy(T, T.implMh, captured, site, captured.length, call);
  }
  return { R, mod, CF, cfStatic, cfCall, defClass, lambda, classes, get fibers() { return [...seenF]; }, logs, uncaught, shapeOk, hasGate };
}

// ---- mod code models (call chains as in the jars) ------------------------------------------------------------------
const conn = (url) => ({ _url: { _raw: url }, _headers: Object.assign(Object.create(null), { Accept: '*/*', 'User-Agent': 'Java/21' }), _connectTimeout: 0, _readTimeout: 0 });
const GET = { op: 182, owner: 'java/net/HttpURLConnection', name: 'getInputStream', descriptor: '()Ljava/io/InputStream;' };
// body of a network helper: URLConnection.getInputStream through 700; returns a Java-ish string of the bytes, or throws
function fetchBody(B, url, cache) { const c = cache[url] || (cache[url] = conn(url)); const st = B.mod.net2Http.stream(c); return 'bytes:' + st._bytes.length + ':' + Buffer.from(st._bytes).toString('hex').slice(0, 16); }
function models(B, base) {
  const seen = { ran: [], thread: [] }, cache = {};
  const where = () => (B.R._bgActiveFiber ? 'fiber' : 'caller');
  // OneConfig utils NetworkUtils.downloadFile -> setupConnection -> HttpURLConnection.getInputStream
  B.defClass('org/polyfrost/oneconfig/utils/v1/NetworkUtils', {
    'setupConnection(Ljava/lang/String;)Ljava/lang/String;': { calls: [GET], js: url => fetchBody(B, url, cache) },
    'downloadFile(Ljava/lang/String;)Z': { calls: [{ owner: 'org/polyfrost/oneconfig/utils/v1/NetworkUtils', name: 'setupConnection', descriptor: '(Ljava/lang/String;)Ljava/lang/String;' }], js: url => (seen.ran.push('download ' + url), seen.thread.push(where()), B.classes['org/polyfrost/oneconfig/utils/v1/NetworkUtils'].methods['setupConnection(Ljava/lang/String;)Ljava/lang/String;'].fn.__methodDef.js(url), 1) },
  });
  // OneConfig ExternalSounds.ensureDownloaded$lambda$0(String url) -> NetworkUtils.downloadFile   (Multithreading.submit(Runnable))
  B.defClass('org/polyfrost/oneconfig/internal/ui/sound/ExternalSounds', {
    'ensureDownloaded$lambda$0(Ljava/lang/String;)V': { calls: [{ owner: 'org/polyfrost/oneconfig/utils/v1/NetworkUtils', name: 'downloadFile', descriptor: '(Ljava/lang/String;)Z' }],
      js: url => { B.classes['org/polyfrost/oneconfig/utils/v1/NetworkUtils'].methods['downloadFile(Ljava/lang/String;)Z'].fn.__methodDef.js(url); } } });
  // Resourcify NetworkUtilKt.getStringAsync$lambda$2(URI) -> NetworkUtil.getString -> setupConnection -> getInputStream (Supplier, MultiThreading executor)
  B.defClass('dev/dediamondpro/resourcify/util/NetworkUtil', {
    'setupConnection(Ljava/lang/String;)Ljava/lang/String;': { calls: [GET], js: url => (seen.thread.push(where()), fetchBody(B, url, cache)) } });
  B.defClass('dev/dediamondpro/resourcify/util/NetworkUtilKt', {
    'getStringAsync$lambda$2(Ljava/lang/String;)Ljava/lang/String;': { calls: [{ owner: 'dev/dediamondpro/resourcify/util/NetworkUtil', name: 'setupConnection', descriptor: '(Ljava/lang/String;)Ljava/lang/String;' }],
      js: url => B.classes['dev/dediamondpro/resourcify/util/NetworkUtil'].methods['setupConnection(Ljava/lang/String;)Ljava/lang/String;'].fn.__methodDef.js(url) } });
  // ChatTweaks ImagePreview.lambda$request$0(Preview, String) -> ImagePreview.loadUrl -> getInputStream (runAsync, no executor)
  B.defClass('org/polyfrost/chattweaks/features/ImagePreview', {
    'loadUrl(Ljava/lang/String;)Ljava/lang/String;': { calls: [GET], js: url => (seen.thread.push(where()), fetchBody(B, url, cache)) },
    'lambda$request$0(Ljava/lang/Object;Ljava/lang/String;)V': { calls: [{ owner: 'org/polyfrost/chattweaks/features/ImagePreview', name: 'loadUrl', descriptor: '(Ljava/lang/String;)Ljava/lang/String;' }],
      js: (preview, url) => { try { preview.image = B.classes['org/polyfrost/chattweaks/features/ImagePreview'].methods['loadUrl(Ljava/lang/String;)Ljava/lang/String;'].fn.__methodDef.js(url); } catch (e) { if (e === YIELD) throw e; preview.error = e.__cls; } } } });
  // a task that cannot reach the network (Resourcify-style local work)
  B.defClass('mod/Local', { 'lambda$0(Ljava/lang/String;)Ljava/lang/String;': { calls: [{ op: 182, owner: 'java/lang/StringBuilder', name: 'append', descriptor: '()V' }], js: x => (seen.thread.push(where()), 'local:' + x) } });
  // Resourcify MultiThreading executor = Executors.newCachedThreadPool(threadFactory): Webcraft's native pool object
  const pool = { __cls: UC + 'ThreadPoolExecutor', _shutdown: false, _maxWorkers: 0, _threadFactory: { __cls: 'tf' } };
  B.defClass(UC + 'ThreadPoolExecutor', {}, []); // native class: no compiled execute
  return { seen, pool, base };
}

const sleep = ms => new Promise(r => setTimeout(r, ms));
// the page: a background-thread slice every 10 ms (as Ol/E-033 do between frames) and a 5 ms heartbeat
function page(B) { let maxGap = 0, last = Date.now(); const hb = setInterval(() => { const n = Date.now(); maxGap = Math.max(maxGap, n - last); last = n; }, 5);
  const bg = setInterval(() => { if (!B.R._bgActiveFiber && B.R.hasBackgroundWork()) { B.R._bgSteppingFromMain = true; try { B.R.stepBackgroundThreads(4); } finally { B.R._bgSteppingFromMain = false; } } }, 10);
  return { stop() { clearInterval(hb); clearInterval(bg); return Math.max(maxGap, Date.now() - last); } }; }
async function until(p, ms = 8000) { const t0 = Date.now(); while (!p() && Date.now() - t0 < ms) await sleep(20); return p(); }
const SUP = 'java/util/function/Supplier', RUN = LC + 'Runnable';
const javaOut = (B, f) => { // what Java code sees: join() value or the thrown exception chain
  try { return 'value ' + B.cfCall(f, 'join()Ljava/lang/Object;'); } catch (e) { if (e === YIELD) throw e; return 'join throws ' + e.__cls + (e.cause ? ' cause ' + e.cause.__cls + ':' + e.cause.msg : ''); } };
const getOut = (B, f) => { try { return 'value ' + B.cfCall(f, 'get()Ljava/lang/Object;'); } catch (e) { return 'get throws ' + e.__cls + (e.cause ? ' cause ' + e.cause.__cls : ''); } };

// one scenario on one translator: returns what Java code observes plus thread / block facts
async function scenario(file, mutate, name, base) {
  const B = build(file, mutate), M = models(B, base); SyncXHR.count = 0; const order = []; const pg = page(B); await sleep(20);
  let r = { name };
  const t0 = Date.now();
  if (name === 'oneconfig-submit') { // Multithreading.submit(Runnable lambda) from the render thread, 3 sounds
    const futs = ['/slow', '/slow2', '/slow3'].map(p => B.mod.ja(B.R, B.lambda(RUN, 'run', 'org/polyfrost/oneconfig/internal/ui/sound/ExternalSounds', 'ensureDownloaded$lambda$0', '(Ljava/lang/String;)V', [base + p], 'proxy'), false, null, UC + 'Future', M.pool));
    r.callMs = Date.now() - t0; await until(() => futs.every(f => f._done));
    r.out = futs.map(f => (f._done ? 'done ' + f._val + ' ' + (f._err ? f._err.__cls : 'ok') : 'NOT DONE')).join(' | ');
  } else if (name === 'resourcify-supply') { // getStringAsync: supplyAsync(Supplier, MultiThreading pool).thenApply(parse).thenAccept(show)
    const f = B.cfStatic('supplyAsync(Ljava/util/function/Supplier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;',
      B.lambda(SUP, 'get', 'dev/dediamondpro/resourcify/util/NetworkUtilKt', 'getStringAsync$lambda$2', '(Ljava/lang/String;)Ljava/lang/String;', [base + '/slow'], 'make'), M.pool);
    r.doneAtReturn = f._done; r.callMs = Date.now() - t0;
    const g = B.cfCall(f, 'thenApply(Ljava/util/function/Function;)Ljava/util/concurrent/CompletableFuture;', B.lambda('java/util/function/Function', 'apply', 'mod/Parse', 'p', '(Ljava/lang/Object;)Ljava/lang/Object;', [], 'none'));
    B.cfCall(g, 'thenAccept(Ljava/util/function/Consumer;)Ljava/util/concurrent/CompletableFuture;', B.lambda('java/util/function/Consumer', 'accept', 'mod/Parse', 'show', '(Ljava/lang/Object;)V', [], 'none'));
    await until(() => g._done); r.out = javaOut(B, g) + ' | order ' + B.order.join(',');
  } else if (name === 'chattweaks-run') { // ImagePreview.request: runAsync(Runnable) with no executor (PC: common pool)
    const preview = { __cls: 'org/polyfrost/chattweaks/features/ImagePreview$Preview' };
    const f = B.cfStatic('runAsync(Ljava/lang/Runnable;)Ljava/util/concurrent/CompletableFuture;', B.lambda(RUN, 'run', 'org/polyfrost/chattweaks/features/ImagePreview', 'lambda$request$0', '(Ljava/lang/Object;Ljava/lang/String;)V', [preview, base + '/slow'], 'proxy'));
    r.callMs = Date.now() - t0; await until(() => f._done); r.out = javaOut(B, f) + ' image ' + preview.image + ' error ' + preview.error;
  } else if (name === 'resourcify-404') { // the supplier throws (FileNotFoundException): join / get / exceptionally
    const f = B.cfStatic('supplyAsync(Ljava/util/function/Supplier;)Ljava/util/concurrent/CompletableFuture;',
      B.lambda(SUP, 'get', 'dev/dediamondpro/resourcify/util/NetworkUtilKt', 'getStringAsync$lambda$2', '(Ljava/lang/String;)Ljava/lang/String;', [base + '/404'], 'make'));
    r.callMs = Date.now() - t0;
    const h = B.cfCall(f, 'exceptionally(Ljava/util/function/Function;)Ljava/util/concurrent/CompletableFuture;', B.lambda('java/util/function/Function', 'apply', 'mod/Parse', 'onErr', '(Ljava/lang/Object;)Ljava/lang/Object;', [], 'none'));
    await until(() => h._done); r.out = javaOut(B, f) + ' | ' + getOut(B, f) + ' | exceptionally got ' + javaOut(B, h);
  } else if (name === 'render-join') { // supplyAsync then join() at once on the render thread (PC: the render thread blocks)
    const f = B.cfStatic('supplyAsync(Ljava/util/function/Supplier;)Ljava/util/concurrent/CompletableFuture;',
      B.lambda(SUP, 'get', 'dev/dediamondpro/resourcify/util/NetworkUtilKt', 'getStringAsync$lambda$2', '(Ljava/lang/String;)Ljava/lang/String;', [base + '/404x'], 'make'));
    r.out = javaOut(B, f); r.callMs = Date.now() - t0;
  } else if (name === 'render-get-timeout') { // get(5 s) at once on the render thread, response after 1.2 s
    const f = B.cfStatic('supplyAsync(Ljava/util/function/Supplier;)Ljava/util/concurrent/CompletableFuture;',
      B.lambda(SUP, 'get', 'dev/dediamondpro/resourcify/util/NetworkUtilKt', 'getStringAsync$lambda$2', '(Ljava/lang/String;)Ljava/lang/String;', [base + '/slow'], 'make'));
    try { r.out = 'value ' + B.cfCall(f, 'get(JLjava/util/concurrent/TimeUnit;)Ljava/lang/Object;', 5000n, { ms: x => x }); } catch (e) { r.out = 'throws ' + e.__cls; }
    r.callMs = Date.now() - t0;
  } else if (name === 'local-supply') { // no network: inline on the caller, done before supplyAsync returns, callbacks inline
    const f = B.cfStatic('supplyAsync(Ljava/util/function/Supplier;)Ljava/util/concurrent/CompletableFuture;', B.lambda(SUP, 'get', 'mod/Local', 'lambda$0', '(Ljava/lang/String;)Ljava/lang/String;', ['x'], 'make'));
    r.doneAtReturn = f._done; B.order.push('after-call');
    B.cfCall(f, 'thenAccept(Ljava/util/function/Consumer;)Ljava/util/concurrent/CompletableFuture;', B.lambda('java/util/function/Consumer', 'accept', 'mod/Parse', 'show', '(Ljava/lang/Object;)V', [], 'none'));
    B.order.push('after-thenAccept'); r.out = javaOut(B, f) + ' | order ' + B.order.join(',') + ' | done at return ' + r.doneAtReturn;
  } else if (name === 'mod-executor') { // supplyAsync(net Supplier, a mod's own Java Executor): that executor decides, as on a PC
    let calls = 0; B.defClass('mod/MyExec', { 'execute(Ljava/lang/Runnable;)V': { calls: [], js: (self, task) => { calls++; B.R.invokeInterface(task, RUN, 'run', '()V', []); } } });
    const ex = { __cls: 'mod/MyExec', __supers: [UC + 'Executor'] };
    const f = B.cfStatic('supplyAsync(Ljava/util/function/Supplier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;',
      B.lambda(SUP, 'get', 'dev/dediamondpro/resourcify/util/NetworkUtilKt', 'getStringAsync$lambda$2', '(Ljava/lang/String;)Ljava/lang/String;', [base + '/404y'], 'make'), ex);
    r.out = 'executor.execute calls ' + calls + ' done ' + f._done + ' ' + javaOut(B, f);
  }
  r.gap = pg.stop(); r.xhr = SyncXHR.count; r.fibers = B.fibers.length; r.threads = [...new Set(M.seen.thread)].join(','); r.logs = B.logs.filter(m => /NET[34] /.test(m)); r.uncaught = B.uncaught.length; r.shapeOk = B.shapeOk;
  return r;
}
// the lambda bodies the scenarios use for callbacks (parse, show, onErr), recording the callback order
function addCallbacks(B) {
  B.order = [];
  B.defClass('mod/Parse', {
    'p(Ljava/lang/Object;)Ljava/lang/Object;': { calls: [], js: v => (B.order.push('thenApply'), 'parsed(' + v + ')') },
    'show(Ljava/lang/Object;)V': { calls: [], js: v => { B.order.push('thenAccept:' + String(v).slice(0, 12)); } },
    'onErr(Ljava/lang/Object;)Ljava/lang/Object;': { calls: [], js: e => 'handled ' + e.__cls + (e.cause ? ' cause ' + e.cause.__cls : '') } });
}
const _build = build; build = function (f, m) { const B = _build(f, m); addCallbacks(B); return B; }; // eslint-disable-line no-func-assign

async function suite(mutate, quiet) {
  const p0 = pass, f0 = fail, log = console.log; if (quiet) console.log = () => {};
  const base = `http://127.0.0.1:${PORT}`;
  try {
    const N = {}, O = {};
    for (const n of ['oneconfig-submit', 'resourcify-supply', 'chattweaks-run', 'resourcify-404', 'render-join', 'render-get-timeout', 'local-supply', 'mod-executor']) { O[n] = await scenario(OLDF, null, n, base); N[n] = await scenario(NEWF, mutate, n, base); }
    ok(N['oneconfig-submit'].shapeOk, 'translator still makes lambda proxies as {__cls,__interfaces,__samName,__samMethodMap,__jsCallable,__lambdaSite}');
    // OneConfig submit
    const o1 = O['oneconfig-submit'], n1 = N['oneconfig-submit'];
    ok(o1.xhr === 3 && o1.gap >= 1100, `old (b93-33s): OneConfig submit ran inline, ${o1.xhr} sync XHR, page blocked ${o1.gap} ms`);
    ok(n1.xhr === 0 && n1.callMs < 100 && n1.gap < 150 && n1.fibers === 3 && n1.threads === 'fiber', `new: OneConfig ExternalSounds-style submit x3 on fibers, call ${n1.callMs} ms, max heartbeat gap ${n1.gap} ms, ${n1.xhr} sync XHR`);
    ok(n1.out === o1.out, `same Future result: ${n1.out}`);
    // Resourcify supplyAsync(pool) + thenApply + thenAccept
    const o2 = O['resourcify-supply'], n2 = N['resourcify-supply'];
    ok(o2.xhr === 1 && o2.gap >= 1100, `old: Resourcify supplyAsync(pool) ran inline, page blocked ${o2.gap} ms`);
    ok(n2.xhr === 0 && n2.gap < 150 && n2.fibers === 1 && n2.threads === 'fiber' && n2.doneAtReturn === false, `new: Resourcify getStringAsync on a fiber (pool), not done at return, max gap ${n2.gap} ms, ${n2.xhr} sync XHR`);
    ok(n2.out === o2.out, `same value and callback order: ${n2.out}`);
    // ChatTweaks runAsync
    const o3 = O['chattweaks-run'], n3 = N['chattweaks-run'];
    ok(o3.xhr === 1 && o3.gap >= 1100, `old: ChatTweaks runAsync ran inline, page blocked ${o3.gap} ms`);
    ok(n3.xhr === 0 && n3.gap < 150 && n3.threads === 'fiber', `new: ChatTweaks ImagePreview runAsync on a fiber, max gap ${n3.gap} ms, ${n3.xhr} sync XHR`);
    ok(n3.out === o3.out, `same result: ${n3.out}`);
    // exceptions
    const o4 = O['resourcify-404'], n4 = N['resourcify-404'];
    ok(n4.out === o4.out && /join throws java\/util\/concurrent\/CompletionException cause java\/io\/FileNotFoundException/.test(n4.out) && /get throws java\/util\/concurrent\/ExecutionException cause java\/io\/FileNotFoundException/.test(n4.out) && /exceptionally got value handled java\/util\/concurrent\/CompletionException cause java\/io\/FileNotFoundException/.test(n4.out) && n4.threads === 'fiber' && n4.xhr === 0,
      `exception as Java (CompletionException / ExecutionException / exceptionally), on a fiber: ${n4.out}`);
    ok(n4.uncaught === 0, 'the task exception went into the future, not to the uncaught handler');
    // render-thread join / get(timeout)
    const o5 = O['render-join'], n5 = N['render-join'];
    ok(n5.out === o5.out && /FileNotFoundException/.test(n5.out) && n5.threads === 'fiber', `render-thread join() right after supplyAsync: ${n5.out} (task on the fiber, stepped inside the wait)`);
    const o6 = O['render-get-timeout'], n6 = N['render-get-timeout'];
    ok(n6.out === o6.out && /^value bytes:3000/.test(n6.out), `render-thread get(5 s), answer after 1.2 s: ${n6.out}`);
    ok(n5.xhr === 1 && n6.xhr === 1, 'a render-thread waiter uses the blocking request (the PC render thread blocks in join/get too)');
    // non-network task and foreign executors keep today's behaviour
    const o7 = O['local-supply'], n7 = N['local-supply'];
    ok(n7.out === o7.out && n7.fibers === 0 && n7.threads === 'caller' && /done at return true/.test(n7.out), `non-network supplyAsync: same thread, order and result as today: ${n7.out}`);
    const o8 = O['mod-executor'], n8 = N['mod-executor'];
    ok(n8.out === o8.out && n8.fibers === 0 && /execute calls 1/.test(n8.out), `supplyAsync(net task, a mod's own Executor): that executor runs it, as today: ${n8.out}`);
    ok(n1.logs.some(m => /NET3 ExecutorService\.submit -> background fiber .*ExternalSounds\.ensureDownloaded\$lambda\$0/.test(m)) && n2.logs.some(m => /NET4 CompletableFuture\.supplyAsync -> background fiber .*getStringAsync\$lambda\$2/.test(m)) && n3.logs.some(m => /NET4 CompletableFuture\.runAsync .*lambda\$request\$0/.test(m)),
      'one Console line names each moved task');
    if (!quiet) { const s730 = await scenario(F730, null, 'oneconfig-submit', base); console.log(`info 730 as shipped, same OneConfig proxy task: ${s730.fibers} fibers, ${s730.xhr} sync XHR, page blocked ${s730.gap} ms`); }
  } catch (e) { fail++; log('FAIL harness error ' + (e && e.stack || e)); }
  console.log = log; return { p: pass - p0, f: fail - f0 };
}

ready.then(async () => {
  const r = await suite(null, false);
  console.log(`${r.p} pass, ${r.f} fail`);
  if (MUT) {
    const muts = [
      ['old 730 __jsCallable guard restored', s => s.replace('"function"==typeof n.__jsCallable&&!n.__lambdaSite||', '"function"==typeof n.__jsCallable||')],
      ['Supplier target not recorded (make path)', s => s.replace(/r&&"object"==typeof r&&void 0===r\.__lambdaTarget&&\(r\.__net4Lt=/, 'r&&"object"==typeof r&&void 0===r.__lambdaTarget&&(r.__net4X=')],
      ['async gate removed', s => s.replace('if(net4Async(l,t,e,a,function(v,x){x?S(t,null,b(p(x))):S(t,v,null),I(t)}))return t;', '')],
      ['error not wrapped in CompletionException', s => s.replace('x?S(t,null,b(p(x))):S(t,v,null),I(t)', 'x?S(t,null,x):S(t,v,null),I(t)')],
      ['dependents not fired on settle', s => s.replace('x?S(t,null,b(p(x))):S(t,v,null),I(t)', 'x?S(t,null,b(p(x))):S(t,v,null)')],
      ['fiber stepped inside supplyAsync (no defer)', s => s.replace('t._net3Fut&&t._net3Fut.net4Defer||Sa(', 'Sa(')],
      ['waiter flag ignored by the request start', s => s.replace('if(net2CanWait()&&!(0<net4MainWait)&&', 'if(net2CanWait()&&')],
      ['foreign executor bypassed', s => s.replace('if(f&&f.fn&&f.fn.__isCompiled)return!1;', '').replace('!(a.isInstanceOf(x,uc+"ThreadPoolExecutor")||a.isInstanceOf(x,uc+"ForkJoinPool"))', '!1').replace('!(net5Is(a,x,uc+"ThreadPoolExecutor")||net5Is(a,x,uc+"ForkJoinPool"))', '!1')/* NET5: 740b spelling */],
      ['sink lookup broken', s => s.replace('if(1===net3Sinks[e.owner+"."+e.name]){hit=!0;break}', 'if(2===net3Sinks[e.owner+"."+e.name]){hit=!0;break}')],
    ];
    for (const [name, m] of muts) { const p0 = pass, f0 = fail; const x = await suite(m, true); pass = p0; fail = f0; console.log(`mutant "${name}": ${x.f > 0 ? 'CAUGHT' : 'MISSED'} (${x.f} checks failed)`); }
  }
  try { srvProc.stdin.end(); srvProc.kill(); } catch (e) {}
  process.exit(fail ? 1 : 0);
});


