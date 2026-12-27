// S14 t300: static replay on the BUILT translator (no browser).
// Part A: recipe 300's __S14 helper, cut from the built file: hit/miss lines, reasons, saved seconds, baseline store.
// Part B: the translator's own Mixin cache code, cut from the built file (ro/io/lo/so and the key builder in
//         engineBegin), run on a fake IndexedDB: first start writes, the next start with identical inputs reads the
//         same records back, and every input change gives another key (or drops the per-class record).
// Part C: recipe 300's 11 hook edits are present once each and change nothing but the added calls.
// Run: ELECTRON_RUN_AS_NODE=1 KiroCrew.exe t300.js <built js_translator.js> [stock-anchor translator for part C]
"use strict";
const fs = require("fs"), crypto = require("crypto");
const src = fs.readFileSync(process.argv[2], "utf8");
let pass = 0, fail = 0;
function ok(c, m) { if (c) pass++; else { fail++; console.log("FAIL", m); } }

// ---------- Part A ----------
const a0 = src.indexOf("/*S14-300{*/"), a1 = src.indexOf("/*}S14-300*/");
ok(a0 > 0 && a1 > a0, "S14 helper present");
const helper = src.slice(a0, a1 + 12);
function realm(withStore, sharedStore) {
  const store = withStore ? (sharedStore || new Map()) : null;
  const g = { console: { log() {} }, performance: { now: () => 0 } };
  if (store) g.localStorage = { getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v)) };
  g.globalThis = g;
  new Function("globalThis", "localStorage", "performance", "console", helper)(g, g.localStorage, g.performance, g.console);
  return { S: g.__S14, store };
}
const LINE = /^\[S14\] compile cache (hit|miss) \((client|server)\) .+ saved \d+(\.\d)?s/;
const cfgs = Array.from({ length: 329 }, (_, i) => ({ i })), Le = c => (c.i < 97 ? { plugin: "a.b.P" + c.i } : {});
// A1 first start of a build: miss, nothing saved yet, baseline stored
let r = realm(true);
r.S.done("client", { setup: 7180, apply: 19352 }, 0, 1348, { incKey: "K1", incHit: null }, "partial", cfgs, Le);
ok(LINE.test(r.S.lines[0]), "A1 line format: " + r.S.lines[0]);
ok(r.S.last.status === "miss" && /first start/.test(r.S.last.reason), "A1 miss first start");
ok(/ saved 0s$/.test(r.S.lines[0]), "A1 saved 0s");
ok([...r.store.keys()].some(k => k.startsWith("webcraft.s14.cold.client.")), "A1 baseline stored");
ok(/compile split: setup 7180 ms/.test(r.S.lines[1]), "A1 split line");
// A1b second call in the same realm and side prints nothing more
r.S.done("client", { setup: 1, apply: 1 }, 0, 1348, { incKey: "K1" }, "partial", cfgs, Le);
ok(r.S.lines.length === 2, "A1b once per side");
// A2 F5, same build: partial hit, saved = first start - now (chk1: 26532 - 19965 ms = 6.6 s)
let r2 = realm(true, r.store);
for (let i = 0; i < 159; i++) r2.S.r("T" + i, "plugin", "modernfix-common.mixins.json");
for (let i = 0; i < 20; i++) r2.S.r("I" + i, "iface");
r2.S.r("T0", "iface");  // a target forced twice counts once
r2.S.done("client", { setup: 8257, apply: 11708 }, 1049, 1348, { incKey: "K1", incHit: { v: 5 } }, "partial", cfgs, Le);
ok(LINE.test(r2.S.lines[0]), "A2 line format: " + r2.S.lines[0]);
ok(r2.S.last.status === "hit" && Math.abs(r2.S.last.saved - 6567) < 1 && !r2.S.last.est, "A2 saved from baseline " + r2.S.last.saved);
ok(/ saved 6\.6s/.test(r2.S.lines[0]), "A2 saved 6.6s text");
ok(/plugin pre\/postApply 159, multi-target interface mixins 21/.test(r2.S.lines[0]), "A2 reason counts");
ok(/not cacheable \(\$Args\$\/synthetic\/\$md\$\) or changed 120\)/.test(r2.S.lines[0]), "A2 other = 299 - 179 = 120");
ok(/because 97 config\(s\) have a Mixin plugin/.test(r2.S.lines[0]), "A2 plugin config count");
ok(/plugin configs with pre\/postApply: modernfix-common\.mixins\.json/.test(r2.S.lines[1]), "A2 plugin names");
// A3 inputs changed (record exists, nothing matched): miss with that reason; baseline refreshed for the new key
let r3 = realm(true, r.store);
r3.S.done("client", { setup: 7000, apply: 19000 }, 0, 1348, { incKey: "K2", incHit: { v: 5 } }, "partial", cfgs, Le);
ok(r3.S.last.status === "miss" && /do not match/.test(r3.S.last.reason), "A3 miss inputs changed");
// A4 full hit (no plugins anywhere): saved vs baseline of K1
let r4 = realm(true, r.store);
r4.S.done("client", { setup: 900, apply: 2100 }, 1348, 1348, { incKey: "K1", incHit: { v: 5 } }, "full-v16", [], Le);
ok(r4.S.last.status === "hit" && /full: all 1348/.test(r4.S.last.reason) && Math.abs(r4.S.last.saved - 23532) < 1, "A4 full hit saved " + r4.S.last.saved);
// A5 server worker (no localStorage): estimate at 14.4 ms per reused class
let r5 = realm(false);
r5.S.done("server", { setup: 2917, apply: 2743 }, 506, 590, { incKey: "S1", incHit: { v: 5 } }, "partial", cfgs, Le);
ok(r5.S.last.est && Math.abs(r5.S.last.saved - 506 * 14.4) < 1 && /estimate/.test(r5.S.lines[0]) && LINE.test(r5.S.lines[0]), "A5 worker estimate");
// A6 cache off
let r6 = realm(true);
r6.S.done("client", { setup: 7000, apply: 19000 }, 0, 1348, null, "partial", cfgs, Le);
ok(r6.S.last.status === "miss" && /cache off/.test(r6.S.last.reason) && r6.store.size === 0, "A6 cache off, nothing stored");
// A7 helper never throws on junk
let r7 = realm(true);
r7.S.done("client", {}, NaN, undefined, undefined, "partial", null, null);
ok(true, "A7 no throw");

// ---------- Part B ----------
function cut(startPat, endPat) {
  const i = src.indexOf(startPat); const j = src.indexOf(endPat, i);
  if (i < 0 || j < 0) throw new Error("cut failed: " + startPat.slice(0, 40));
  return src.slice(i, j + endPat.length);
}
const idbCode = cut('let ao="minecraft_web263_mxcache"', 'console.warn("[mods] Could not save Mixin cache: "+pu(e))}})}');
const kb0 = src.indexOf("(async(g,m,d,v,_,p,j,L)=>{"), kbEnd = "})(y,C,e[0],e[1],e[2],i,e[5]||null,e[7]||null)";
const kb1 = src.indexOf(kbEnd, kb0);
ok(kb0 > 0 && kb1 > kb0, "key builder found");
const keyBuilder = src.slice(kb0, kb1 + 2);  // "(async(...)=>{...})"
const tag = (keyBuilder.match(/let s="([^"]+)-v15:"/) || [])[1];
ok(!!tag, "cache tag found: " + tag);
// fake IndexedDB, enough for io/lo/so
function fakeIDB() {
  const data = new Map(); let writes = 0;
  function req() { return { onsuccess: null, onerror: null, result: undefined }; }
  function later(f) { setImmediate(f); }
  const db = {
    objectStoreNames: { contains: () => true }, createObjectStore() {}, close() {},
    transaction() {
      const tx = { oncomplete: null, onabort: null, pending: 0 };
      function done() { if (--tx.pending === 0) later(() => tx.oncomplete && tx.oncomplete()); }
      function mk(fn) { const q = req(); tx.pending++; later(() => { q.result = fn(); q.onsuccess && q.onsuccess(); done(); }); return q; }
      tx.objectStore = () => ({
        get: k => mk(() => data.has(k) ? structuredClone(data.get(k)) : undefined),
        put: (v, k) => { const c = structuredClone(v); writes++; return mk(() => (data.set(k, c), k)); },
        getAllKeys: () => mk(() => [...data.keys()].sort()),
        getAll: () => mk(() => [...data.keys()].sort().map(k => structuredClone(data.get(k)))),
        delete: k => mk(() => (data.delete(k), undefined)),
      });
      return tx;
    },
  };
  return { data, get writes() { return writes; }, open() { const q = req(); later(() => { q.result = db; q.onupgradeneeded && q.onupgradeneeded(); q.onsuccess && q.onsuccess(); }); return q; } };
}
function mkEnv(idb, parts, version) {
  const sn = { crypto: crypto.webcrypto, indexedDB: idb, IDBKeyRange: null, __minecraftEngineParts: parts, __webcraftVersion: version, location: { search: "" } };
  const oe = e => (e instanceof Uint8Array ? e : new Uint8Array(e));
  const pu = e => String(e && e.message || e);
  const f = new Function("sn", "oe", "pu", "ac", '"use strict";' + idbCode + ";return {ro:ro,lo:lo,so:so,kb:" + keyBuilder + "};");
  return { sn, api: f(sn, oe, pu, Object.assign) };
}
const flush = () => new Promise(res => setTimeout(res, 30));
function jar(name, seed, n) { const b = new Uint8Array(n || 4096); for (let i = 0; i < b.length; i++) b[i] = (i * 31 + seed) & 255; return { filename: name, bytes: b }; }
const TABLE = new Uint8Array([1, 2, 3]), CLASSES = new Uint8Array([4, 5, 6]), MIXINS = new Uint8Array([7, 8, 9]);
const PARTS = { translator: "translator-stamp-1", bridge: "bridge-stamp-1" };
async function start(env, jars, side) { return env.api.kb(env.sn, side || "client", TABLE, CLASSES, MIXINS, jars, null, null); }
(async () => {
  const idb = fakeIDB();
  const jars = [jar("a.jar", 1), jar("b.jar", 2), jar("c.jar", 3)];
  // B1 first start: nothing saved
  let env = mkEnv(idb, PARTS, "v31");
  let r1 = await start(env, jars);
  ok(r1.cache && r1.cache.hit === null && r1.cache.incHit === null, "B1 first start: no hit");
  ok(r1.cache.key.startsWith(tag + "-v15:client:") && r1.cache.incKey.startsWith(tag + "-v16:client:"), "B1 keys carry the build tag");
  ok(Object.keys(r1.cache.jarHashes).length === 3, "B1 jar hashes for every jar");
  // write what the weave saves (shapes from the translator's a(): v15 whole result and v16 byKey)
  const woven = new Uint8Array([202, 254, 186, 190, 0, 1, 2, 3]);
  const sig = JSON.stringify([r1.cache.key, [["x.mixins.json", "x", 0, "x/Mixin"]]]);
  r1.cache.save(r1.cache.key, { v: 5, side: "client", ts: 1, pluginFree: !0, targets: ["T"], owned: [], dropped: [], launcher: null, transformed: [["T", woven, null, null, null]], extras: [] });
  r1.cache.save(r1.cache.incKey, { v: 5, side: "client", ts: 1, byKey: [["T\n" + sig, [woven, null, null, null, []], 1, sig, []]] });
  await flush();
  ok(idb.data.size === 2, "B1 two records written");
  ok(idb.data.get(r1.cache.incKey).runtimeStamp === "translator-stamp-1|bridge-stamp-1|v31", "B1 v16 record stamped with translator, bridge and Webcraft version");
  // B2 next start, byte-identical inputs: both records read back, bytes identical
  env = mkEnv(idb, PARTS, "v31");
  let r2 = await start(env, [jar("c.jar", 3), jar("a.jar", 1), jar("b.jar", 2)]);  // other order: key is sorted by file name
  ok(r2.cache.key === r1.cache.key && r2.cache.incKey === r1.cache.incKey, "B2 same keys for identical inputs (any jar order)");
  ok(r2.cache.hit && r2.cache.hit.transformed[0][0] === "T" && Buffer.compare(Buffer.from(r2.cache.hit.transformed[0][1]), Buffer.from(woven)) === 0, "B2 v15 record read back, bytes identical");
  ok(r2.cache.incHit && r2.cache.incHit.byKey[0][3] === sig, "B2 v16 record read back, signature identical");
  // B3 one byte of one jar changes: v15 key changes, so every per-class signature (which embeds it) stops matching
  const j3 = [jar("a.jar", 1), jar("b.jar", 2), jar("c.jar", 3)]; j3[1].bytes[100] ^= 1;
  let r3 = await start(mkEnv(idb, PARTS, "v31"), j3);
  ok(r3.cache.key !== r1.cache.key && r3.cache.hit === null, "B3 jar byte change: new v15 key, no whole-result hit");
  ok(r3.cache.incHit && r3.cache.incHit.byKey[0][3] !== JSON.stringify([r3.cache.key, [["x.mixins.json", "x", 0, "x/Mixin"]]]), "B3 per-class signature no longer matches");
  // B4 a mod switched off (left out of the list): new key
  let r4 = await start(mkEnv(idb, PARTS, "v31"), jars.slice(0, 2));
  ok(r4.cache.key !== r1.cache.key && r4.cache.hit === null, "B4 disabled mod: new key");
  // B5 translator or bridge (recipes, ports) or Webcraft version changes: v16 record dropped, v15 key changes
  let r5 = await start(mkEnv(idb, { translator: "translator-stamp-2", bridge: "bridge-stamp-1" }, "v31"), jars);
  ok(r5.cache.incHit === null && r5.cache.key !== r1.cache.key, "B5 translator change: no reuse");
  let r6 = await start(mkEnv(idb, PARTS, "v32"), jars);
  ok(r6.cache.incHit === null && r6.cache.key !== r1.cache.key, "B6 Webcraft version change: no reuse");
  // B7 engine table/classes/mixins pack change: both keys change
  let env7 = mkEnv(idb, PARTS, "v31");
  let r7 = await env7.api.kb(env7.sn, "client", TABLE, new Uint8Array([4, 5, 7]), MIXINS, jars, null, null);
  ok(r7.cache.incKey !== r1.cache.incKey && r7.cache.key !== r1.cache.key && r7.cache.hit === null && r7.cache.incHit === null, "B7 engine pack change: no reuse");
  // B8 other side never reads client records
  let r8 = await start(mkEnv(idb, PARTS, "v31"), jars, "server");
  ok(r8.cache.hit === null && r8.cache.incHit === null, "B8 server does not read client records");
  // B9 ?nomixincache=1 turns it off
  let env9 = mkEnv(idb, PARTS, "v31"); env9.sn.location.search = "?nomixincache=1";
  let r9 = await start(env9, jars);
  ok(r9.cache === null, "B9 nomixincache=1: cache off");

  // ---------- Part C ----------
  const hooks = ["__S14.r(y,", '__S14.r(A,"iface")', '__S14.r(M,"nobytes")', '__S14.done(Y.side,te,oe.size,$.size,ae,"partial"', 'ae,"full-v15"', 'ae,"full-v16"',
    "function __s14qe(){", "__S14.c++", "__S14.wt(_e()-__s14w)", "(__S14.i0=_e())", "(__S14.i1=_e())"];
  for (const h of hooks) ok(src.split(h).length === 2, "C hook once: " + h);
  if (process.argv[3]) {
    // strip recipe 300 from the built file and compare with the translator built without it
    let s = src.slice(0, a0) + src.slice(a1 + 13);
    const G = "globalThis.__S14&&";
    s = s.replace('S&&(c.add(y),' + G + '__S14.r(y,!j?"noconfig":b?"parent":d.has(_)?"dropped":"plugin",!j||b||d.has(_)?null:_)),u.has(y)', "S&&c.add(y),u.has(y)")
      .replace("c.add(A)," + G + '__S14.r(A,"iface");', "c.add(A);")
      .replace("c.add(M)," + G + '__S14.r(M,"nobytes")}', "c.add(M)}")
      .replace("," + G + '__S14.done(Y.side,te,oe.size,$.size,ae,"partial",Y.configs,Le),re)Ie(!0);', ",re)Ie(!0);")
      .replace("," + G + '__S14.done(Y.side,te,$.size,$.size,ae,"full-v15",Y.configs,Le)}', "}")
      .replace("," + G + '__S14.done(Y.side,te,$.size,$.size,ae,"full-v16",Y.configs,Le),void Ie(!0)}', ",void Ie(!0)}")
      .replace("function qe(){var __s14q=_e();try{return __s14qe()}finally{" + G + "(__S14.q+=_e()-__s14q)}}function __s14qe(){", "function qe(){")
      .replace("return " + G + "__S14.c++,e=ie.get(t)", "return e=ie.get(t)")
      .replace("var __s14w=_e(),r,i,l,s,o=", "var r,i,l,s,o=").replace(";" + G + "__S14.wt(_e()-__s14w);return u=void 0,", ";return u=void 0,")
      .replace("try{" + G + "(__S14.i0=_e());e=(()=>{", "try{e=(()=>{")
      .replace("Ee=!0," + G + "(__S14.i1=_e())}catch(e){", "Ee=!0}catch(e){");
    const base = fs.readFileSync(process.argv[3], "utf8");
    // the build's cache tag differs by design; neutralise it on both sides
    const norm = x => x.replace(/"[A-Za-z0-9-]+-[0-9a-f]{10}-v1([56]):/g, '"TAG-v1$1:');
    ok(norm(s) === norm(base), "C built translator minus recipe 300 == translator built without it (" + s.length + " vs " + base.length + " chars)");
  }
  console.log((fail ? "FAIL" : "ALL PASS") + " t300: " + pass + " passed, " + fail + " failed");
  process.exitCode = fail ? 1 : 0;
})().catch(e => { console.log("FAIL exception", e && e.stack || e); process.exitCode = 1; });
