// B37 copy of WGP1 t800.js: reads the byte copy of recipe 800 in B37\inputs\r800 (same sha256); otherwise unchanged.
// WGP1 harness for recipe 800 (both entries) on a model table and a model sessionStorage.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t800.js [--mutants]
'use strict';
const fs = require('fs'), path = require('path');
const recs = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'inputs', 'r800', '800-WGP1-webgpu-security-fallback.json'), 'utf8'));
const R1 = recs[0].replacement, FLAG = recs[1].replacement.slice(0, -recs[1].anchor.length);
let pass = 0, fail = 0;
function check(name, ok) { (ok ? pass++ : fail++); console.log((ok ? 'PASS ' : 'FAIL ') + name); }
// ---- model engine table: strings W, classes G [name, parent, access, kind, [ifaces], [name, desc, access, bits]*, []]
function run(R) {
  const W = [], ix = s => { let i = W.indexOf(s); if (i < 0) { i = W.length; W.push(s); } return i; };
  const ABS = 1024, STAT = 8;
  const cls = [
    ['com/mojang/renderpearl/api/device/GpuBackend', -1, [], [['createWindow', '(Ljava/lang/String;IIJ)J', 1|ABS, 1], ['getName', '()Ljava/lang/String;', 1|ABS, 0]]],
    ['com/mojang/blaze3d/webgpu/WebGpuBackend', -1, ['com/mojang/renderpearl/api/device/GpuBackend'], [['createWindow', '(Ljava/lang/String;IIJ)J', 1, 0], ['live', '()Z', 1|STAT, 1], ['reloadWithWebGl', '(Ljava/lang/String;)V', 1|STAT, 0], ['getName', '()Ljava/lang/String;', 1, 0]]],
    // a port-only interface: its abstract callable row must not open the implementing class
    ['net/minecraft/client/web/WebSecret', -1, [], [['token', '()Ljava/lang/String;', 1|ABS, 1]]],
    ['net/minecraft/client/web/WebVault', 'net/minecraft/client/User', ['net/minecraft/client/web/WebSecret'], [['token', '()Ljava/lang/String;', 1, 0], ['getAccessToken', '()Ljava/lang/String;', 1, 0]]],
    // a Mojang concrete method (not abstract): overriding it in a port class stays refused
    ['net/minecraft/client/User', -1, [], [['getAccessToken', '()Ljava/lang/String;', 1, 1]]],
  ];
  const G = cls.map(c => [ix(c[0]), c[1] === -1 ? -1 : ix(c[1]), 1, 0, c[2].map(ix), [].concat(...c[3].map(m => [ix(m[0]), ix(m[1]), m[2], m[3]])), []]);
  const K = new Map(), v = [0];
  G.forEach((r, i) => { K.set(W[r[0]], i); v[i + 1] = v[i] + r[5].length / 4; });
  const q = ci => { const m = new Map(), ms = G[ci][5]; for (let i = 0, id = v[ci]; i < ms.length; i += 4, id++) m.set(W[ms[i]] + W[ms[i + 1]], id); return m; };
  const Z = (n, k) => k;
  const p = id => { let ci = 0; while (v[ci + 1] <= id) ci++; const ms = G[ci][5], i = (id - v[ci]) * 4; return { access: ms[i + 2], bits: ms[i + 3], cls: W[G[ci][0]], name: W[ms[i]] }; };
  const ee = id => { const m = p(id); return (m.bits & 1) ? { stubOf: m.cls + '.' + m.name } : null; };
  const en = what => ({ blocked: what + ' is not for mods' });
  const t = f => ({ wrapped: f });
  const Yo = ABS, To = STAT;
  const body = new Function('G', 'W', 'K', 'v', 'q', 'Z', 'p', 'ee', 'en', 't', 'Yo', 'To',
    'return function(i,l,e,a){' + R + ';return "callable"}');
  const f = body(G, W, K, v, q, Z, p, ee, en, t, Yo, To);
  const call = (c, name, desc, acc) => {
    const ci = K.get(c), id = q(ci).get(name + desc), bits = G[ci][5][(id - v[ci]) * 4 + 3];
    return f({ name: c, _eng: ci }, { name, descriptor: desc, accessFlags: acc }, name + desc, bits);
  };
  return call;
}
function suite(R, label) {
  const old = console.info; const lines = []; console.info = s => lines.push(s);
  let call; try { call = run(R); } catch (e) { console.info = old; check(label + ' compiles', false); return; }
  globalThis.__wgp1Up = undefined;
  const r1 = call('com/mojang/blaze3d/webgpu/WebGpuBackend', 'createWindow', '(Ljava/lang/String;IIJ)J', 1);
  const r1b = call('com/mojang/blaze3d/webgpu/WebGpuBackend', 'createWindow', '(Ljava/lang/String;IIJ)J', 1);
  const r2 = call('com/mojang/blaze3d/webgpu/WebGpuBackend', 'reloadWithWebGl', '(Ljava/lang/String;)V', 1 | 8);
  const r3 = call('net/minecraft/client/web/WebVault', 'token', '()Ljava/lang/String;', 1);
  const r4 = call('net/minecraft/client/web/WebVault', 'getAccessToken', '()Ljava/lang/String;', 1);
  const r5 = call('com/mojang/blaze3d/webgpu/WebGpuBackend', 'live', '()Z', 1 | 8);
  const r6 = call('com/mojang/blaze3d/webgpu/WebGpuBackend', 'createWindow', '(Ljava/lang/String;IIJ)J', 2);
  const r7 = call('com/mojang/blaze3d/webgpu/WebGpuBackend', 'getName', '()Ljava/lang/String;', 1);
  console.info = old;
  check(label + ' abstract row mods cannot call does not open the override', !!(r7 && r7.blocked));
  check(label + ' createWindow on WebGpuBackend runs GpuBackend.createWindow entry', !!(r1 && r1.wrapped && r1.wrapped.stubOf === 'com/mojang/renderpearl/api/device/GpuBackend.createWindow'));
  check(label + ' logged once', lines.filter(s => /\[WGP1\] com\/mojang\/blaze3d\/webgpu\/WebGpuBackend\.createWindow/.test(s)).length === 1 && r1b && r1b.wrapped);
  check(label + ' static port-only method still refused', !!(r2 && r2.blocked === 'com/mojang/blaze3d/webgpu/WebGpuBackend.reloadWithWebGl is not for mods'));
  check(label + ' port interface does not open a port class (vault token refused)', !!(r3 && r3.blocked));
  check(label + ' concrete Mojang method override in a port class refused', !!(r4 && r4.blocked));
  check(label + ' callable row untouched', r5 === 'callable');
  check(label + ' private method refused', !!(r6 && r6.blocked));
}
suite(R1, 'shipped');
// ---- flag script on a model window
function flagRun(src, store, pathName, lastMod) {
  const ss = new Map(Object.entries(store)), logs = [], hide = [];
  const win = { sessionStorage: { getItem: k => ss.has(k) ? ss.get(k) : null, setItem: (k, x) => ss.set(k, String(x)), removeItem: k => ss.delete(k) } };
  new Function('window', 'location', 'document', 'console', 'addEventListener', src)(win, { pathname: pathName }, { lastModified: lastMod }, { info: s => logs.push(s) }, (n, f) => n === 'pagehide' && hide.push(f));
  return { ss, logs, hide };
}
const F = 'minecraft-web.webgpuFailed', O = 'webcraft.wgp1.webgpuFailedBy';
function flagSuite(src, label) {
  try {
    let r = flagRun(src, { [F]: 'construction failed: java.lang.SecurityException: x is not for mods' }, '/a/b93-37.html', 'd1');
    check(label + ' mark from a page before WGP1 removed', !r.ss.has(F) && r.logs.some(s => /removed/.test(s)));
    r = flagRun(src, { [F]: 'x', [O]: '/a/b93-36s.html|d0' }, '/a/b93-37.html', 'd1');
    check(label + ' mark from another build removed', !r.ss.has(F) && !r.ss.has(O));
    r = flagRun(src, { [F]: 'x', [O]: '/a/b93-37.html|d1' }, '/a/b93-37.html', 'd1');
    check(label + ' mark from this build kept', r.ss.get(F) === 'x' && r.logs.some(s => /kept/.test(s)));
    r = flagRun(src, {}, '/a/b93-37.html', 'd1');
    check(label + ' no mark: nothing written at load', !r.ss.has(F) && !r.ss.has(O) && r.logs.length === 0);
    r.ss.set(F, 'frames failing'); r.hide.forEach(f => f());
    check(label + ' mark written during this load is tied to this build on pagehide', r.ss.get(O) === '/a/b93-37.html|d1');
    r = flagRun(src, {}, '/a/b93-37.html', 'd1'); r.hide.forEach(f => f());
    check(label + ' pagehide without a mark writes nothing', !r.ss.has(O));
  } catch (e) { check(label + ' flag script runs: ' + e, false); }
}
flagSuite(FLAG, 'shipped');
const shippedPass = pass, shippedFail = fail;
console.log('shipped: ' + shippedPass + ' pass, ' + shippedFail + ' fail');
if (process.argv.includes('--mutants')) {
  const M = [
    ['no abstract check', R1.replace('0!=(w1m.access&Yo)&&', '')],
    ['no port-package skip', R1.replace('if(/^(net\\/minecraft\\/client\\/web\\/|com\\/mojang\\/blaze3d\\/webgpu\\/|org\\/lwjgl\\/)/.test(w1n))continue;', '')],
    ['no callable check', R1.replace('0!=(1&w1m.bits)&&', '')],
    ['no private/static check', R1.replace('0==(l.accessFlags&(2|To))?', 'true?')],
  ];
  let caught = 0;
  for (const [n, r] of M) { const b = fail; const oldlog = console.log; console.log = () => {}; suite(r, n); console.log = oldlog; console.log('mutant ' + n + ': ' + (fail > b ? 'caught' : 'NOT caught')); if (fail > b) caught++; fail = b; }
  const FM = [['keeps every mark', FLAG.replace('if(w1B!==w1Id)', 'if(false)')], ['no pagehide tie', FLAG.replace('w1S.setItem(w1O,w1Id)', '0')]];
  for (const [n, s] of FM) { const b = fail; const oldlog = console.log; console.log = () => {}; flagSuite(s, n); console.log = oldlog; console.log('mutant ' + n + ': ' + (fail > b ? 'caught' : 'NOT caught')); if (fail > b) caught++; fail = b; }
  console.log('mutants caught ' + caught + ' of ' + (M.length + FM.length));
}
console.log(fail ? 'RESULT FAIL' : 'RESULT PASS');
process.exit(fail ? 1 : 0);
