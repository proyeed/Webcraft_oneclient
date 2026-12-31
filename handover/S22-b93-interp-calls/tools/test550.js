// S22 offline test for recipe 550. Takes the interpreter's invokestatic/invokespecial text from the base dump (old)
// and from the dump with 550 applied (new), runs both in two identical mock runtimes driven by the same random
// sequence of calls and runtime events (epoch bumps, deferred invalidation, class init, late class definitions,
// alias changes, methods added with and without an epoch bump, unmemoized lookups, ACC_SUPER calls), and compares
// every call's resolved method (fn + owner), stub/throw outcome and the number of class inits.
// usage (ELECTRON_RUN_AS_NODE=1): KiroCrew.exe tools/test550.js
const fs = require('fs'), path = require('path');
const S = path.resolve(__dirname, '..');
const OLD = fs.readFileSync(path.join(S, 'src/base/jvm_js_translator.js'), 'utf8');
let NEW = fs.readFileSync(path.join(S, 'scratch/translator-550.js'), 'utf8');
// mutation check: TEST550_MUT=epoch drops the epoch test from both hit checks, =init drops the initState test; the test must then find diffs
if (process.env.TEST550_MUT === 'epoch') NEW = NEW.split('__z.e===__ze&&').join(''); if (process.env.TEST550_MUT === 'init') NEW = NEW.split('2===__z.C.initState&&').join('');
let HITS = 0; globalThis.__s22hit = () => HITS++;
function seg(t) {
  const a = t.indexOf('else if(S){var C'), b = t.indexOf('else{if(y.__proxyHandler', a);
  if (a < 0 || b < 0 || b - a > 4000) throw new Error('segment not found ' + a + ' ' + b);
  const ok = t.indexOf('function __s22ok('), okEnd = ok >= 0 ? t.indexOf('function Sa(', ok) : -1;
  return [ok >= 0 ? t.slice(ok, okEnd) : '', t.slice(a, b)];
}
function mk(t) {
  const [ok, s] = seg(t); let s2;
  if (t === NEW) s2 = s.split('/*S22H1*/').join(',__s22hit()').split('/*S22H2*/').join(',__s22hit()'); else s2 = s;
  return new Function('l', 'L', 's', 'I', 'y', 'u', 'lc', ok + 'var S=184===u;let n=null,r,i=!1;if(0){}' + s2 + 'else{throw new Error("virtual")}return{n:n,r:r,i:i}');
}
const fOld = mk(OLD), fNew = mk(NEW);
function rng(seed) { let x = seed >>> 0 || 1; return () => (x ^= x << 13, x ^= x >>> 17, x ^= x << 5, (x >>> 0) / 4294967296); }
function world() {
  const W = { H: 1, cls: new Map(), alias: new Map(), inits: 0, fnId: 0, log: [] };
  const l = W.l = {
    _cacheEpoch: 1, _deferInvalidate: false,
    _resolveClassNoInit(o) { const c = W.cls.get(o); if (c) return c; const st = { name: o, isStub: true, isNative: true, initState: 2, methods: {}, superName: null }; W.cls.set(o, st); return st; },
    loadClass(o) { const c = this._resolveClassNoInit(o); if (0 === c.initState || 3 === c.initState) { c.initState = 2; W.inits++; } return c; },
    resolveMemberAlias(o, n) { return W.alias.get(o + '.' + n) || n; },
    _lookupMethodHierarchy(C, o, u, c) {
      const k = o + u, memo = c ? '_vcache' : '_scache', me = memo + 'Epoch';
      if (C[me] === W.H && C[memo] && void 0 !== C[memo][k]) return C[memo][k];
      let a = C, f = null; while (a) { if (a.methods[k]) { f = { fn: a.methods[k], owner: a }; break; } a = a.superName ? this._resolveClassNoInit(a.superName) : null; }
      if (f && C.noMemo) return f; // a lookup path that does not memoize
      if (C[me] !== W.H || !C[memo]) { C[memo] = Object.create(null); C[me] = W.H; }
      return C[memo][k] = f;
    },
    _shadowStaticMethod(C, w, d) { return C.shadow ? { fn: C.shadow, owner: C } : null; },
    _hasStubAncestor(C) { return false; },
    _stubReturn(y, cn, w, d, I) { return 'stub:' + cn + '.' + w + d; },
    makeException(c, m) { const e = new Error(m); e.jc = c; return e; },
    _isAssignableFrom(a, b) { let c = W.cls.get(b); while (c) { if (c.name === a) return true; c = c.superName ? W.cls.get(c.superName) : null; } return false; },
  };
  W.ce = () => { if (!l._deferInvalidate) { W.H++; l._cacheEpoch = W.H; } };
  W.def = (name, sup, meths, opts) => { const had = W.cls.has(name); const c = Object.assign({ name, superName: sup, isNative: false, isStub: false, initState: 0, methods: {}, parsed: { accessFlags: 32 } }, opts || {}); for (const m of meths) c.methods[m] = 'f' + (W.fnId++) + ':' + name + '.' + m; W.cls.set(name, c); if (had) W.ce(); return c; };
  return W;
}
function run(seed, steps) {
  const R = rng(seed), A = world(), B = world();
  const names = ['p/A', 'p/B', 'p/C', 'p/D', 'p/E'], ms = ['m()V', 'n(I)I', 'k()V'];
  for (const W of [A, B]) { W.def('p/A', null, ['m()V', 'n(I)I']); W.def('p/B', 'p/A', ['k()V']); W.def('p/C', 'p/B', ['m()V'], { noMemo: true }); }
  const sitesA = [], sitesB = [], frameCls = [];
  for (let i = 0; i < 24; i++) {
    const L = { owner: names[i % 5], name: (i % 7 === 0 ? 'x' : ms[i % 3].split('(')[0]), descriptor: '(' + ms[i % 3].split('(')[1] };
    if (L.name === 'x') L.name = 'm', L.descriptor = '()V';
    sitesA.push(Object.assign({}, L)); sitesB.push(Object.assign({}, L)); frameCls.push(names[(i * 3) % 5]);
  }
  let calls = 0, diffs = 0, hitsPossible = 0, ex = [];
  for (let st = 0; st < steps; st++) {
    const r = R();
    if (r < 0.80) {
      const i = Math.floor(R() * sitesA.length), u = R() < 0.6 ? 184 : 183;
      const out = [];
      for (const [W, sites, f] of [[A, sitesA, fOld], [B, sitesB, fNew]]) {
        const cls = W.cls.get(frameCls[i]) || null;
        let o; try { o = f(W.l, sites[i], { cls }, [], u === 184 ? void 0 : {}, u, 'java/lang/'); o = o.i ? 'R:' + o.r : 'N:' + (o.n ? o.n.fn + '@' + o.n.owner.name : 'null'); } catch (e) { o = 'T:' + e.message; }
        out.push(o + ' inits ' + W.inits);
      }
      calls++; if (out[0] !== out[1]) { diffs++; ex.length < 5 && ex.push(st + ' ' + out.join(' | ')); }
    } else if (r < 0.84) { A.ce(); B.ce(); }
    else if (r < 0.87) { const v = !A.l._deferInvalidate; A.l._deferInvalidate = B.l._deferInvalidate = v; if (!v) { A.ce(); B.ce(); } }
    else if (r < 0.90) { const ni = Math.floor(R() * 5), n = names[ni], sup = ni === 0 ? null : names[Math.floor(R() * ni)], m = ms[Math.floor(R() * 3)]; A.def(n, sup, [m]); B.def(n, sup, [m]); }
    else if (r < 0.92) { const k = names[Math.floor(R() * 5)] + '.' + ms[Math.floor(R() * 3)].split('(')[0], v = R() < 0.5 ? 'k' : 'n'; for (const W of [A, B]) { W.alias.set(k, v); W.ce(); } }
    else if (r < 0.95) { const n = names[Math.floor(R() * 5)], m = ms[Math.floor(R() * 3)], bump = R() < 0.5; for (const W of [A, B]) { const c = W.cls.get(n); if (c && !c.isStub) { c.methods[m] = 'g' + (W.fnId++); if (bump) W.ce(); } } }
    else if (r < 0.97) { const n = names[Math.floor(R() * 5)], z = R() < 0.3 ? 0 : -1; for (const W of [A, B]) { const c = W.cls.get(n); if (c && !c.isStub) c.initState = z === 0 ? 0 : (c.initState === 2 ? 1 : 2); } }
    else { const n = names[Math.floor(R() * 5)]; for (const W of [A, B]) { const c = W.cls.get(n); if (c && c.isStub) c.shadow = 'sh:' + n; } }
  }
  return { calls, diffs, ex };
}
let tot = 0, dif = 0, exs = [];
for (let seed = 1; seed <= 400; seed++) { const r = run(seed * 7919, 600); tot += r.calls; dif += r.diffs; if (r.ex.length && exs.length < 8) exs.push('seed ' + seed + ': ' + r.ex[0]); }
console.log('mut', process.env.TEST550_MUT || 'none', 'seeds 400 calls', tot, 'diffs', dif, 'cache hits (new)', HITS); for (const e of exs) console.log(e);
