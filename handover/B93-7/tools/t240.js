// Offline test of recipe 240's three code pieces, cut from the BUILT b93-7 translator (argv[2]).
// Run: $env:ELECTRON_RUN_AS_NODE=1; & "C:\Program Files\KiroCrew\KiroCrew.exe" t240.js <x7\jvm\js_translator.js>
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const rec = JSON.parse(fs.readFileSync(__dirname + '/../recipes/240-B93-7-auto-disabled-mods-retry-on-new-build.json', 'utf8'));
let fails = 0;
const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
const piece = {};
for (const r of rec) {
  const n = src.split(r.replacement).length - 1;
  ok(n === 1, r.id + ': replacement present x' + n + ' in the built translator');
  piece[r.id] = r.replacement.slice(r.id.includes('lobby') ? 0 : r.anchor.length);
}
const tick = () => new Promise(r => setImmediate(r));

function env(stamp, state, opts = {}) {
  const store = new Map(), logs = [];
  const idb = new Map(); if (state !== null) idb.set('/config/mods/state.txt', new TextEncoder().encode(state).buffer);
  const g = {
    localStorage: { getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v)), removeItem: k => store.delete(k) },
    document: opts.worker ? undefined : { querySelector: () => ({ content: stamp }) },
    indexedDB: { open() { const rq = {}; setImmediate(() => { rq.result = { close() {}, transaction() { const tx = {}; const os = {
      get(k) { const q = {}; setImmediate(() => { q.result = idb.get(k); q.onsuccess && q.onsuccess(); setImmediate(() => tx.oncomplete && tx.oncomplete()); }); return q; },
      put(v, k) { idb.set(k, v); } }; tx.objectStore = () => os; return tx; } }; rq.onsuccess && rq.onsuccess(); }); return rq; } },
  };
  if (opts.worker) { delete g.localStorage; }
  const con = { info: m => logs.push(m), warn: m => logs.push(m), log: m => logs.push(m) };
  return { g, store, idb, logs, con, stateText: () => idb.has('/config/mods/state.txt') ? new TextDecoder().decode(idb.get('/config/mods/state.txt')) : null };
}
function runA(E, offList) {
  const S = new Set(offList);
  new Function('globalThis', 'console', '_', piece['B93-7-retry-auto-disabled-on-new-build'])(E.g, E.con, S);
  return S;
}
function runB(E, file) { new Function('globalThis', 'console', 'm', piece['B93-7-mark-auto-disabled-with-build'])(E.g, E.con, file); }

(async () => {
  // 1. First b93-7 start: two lines written by beta.93 builds before b93-7 (no marker yet).
  let E = env('K7', 'disabled=polyplus-2.4.1+26.2.jar\ndisabled=OneConfig-26.2-fabric-1.9.5.jar\n');
  let S = runA(E, ['polyplus-2.4.1+26.2.jar', 'OneConfig-26.2-fabric-1.9.5.jar']);
  ok(S.size === 0, '1 first b93-7 start: both earlier lines are loaded again (off set now ' + JSON.stringify([...S]) + ')');
  await tick(); await tick(); await tick();
  ok(E.stateText() === '\n' || E.stateText() === '', '1 state.txt rewritten without them: ' + JSON.stringify(E.stateText()));
  ok(E.store.get('minecraft.webmods.b937.autoOff') === '{}', '1 marker cleared after the write: ' + E.store.get('minecraft.webmods.b937.autoOff'));
  ok(E.logs.some(l => l.startsWith('[B93-7] state.txt turns off 2 jar(s)') && l.includes('loaded again on this build')), '1 log: ' + E.logs[0]);
  ok(E.logs.some(l => l.includes('switched polyplus-2.4.1+26.2.jar, OneConfig-26.2-fabric-1.9.5.jar back on')), '1 log: ' + E.logs[1]);
  // second read in the same page (another storedMods call) before/after the write: still on
  S = runA(E, ['polyplus-2.4.1+26.2.jar']);
  ok(S.size === 0, '1b same page, second read: still loaded');

  // 2. Later start, same build: JJ turned X off in the mod list (no marker) -> stays off.
  E.g.__b937Back = undefined; E.g.__b937Said = undefined; E.logs.length = 0;
  E.idb.set('/config/mods/state.txt', new TextEncoder().encode('disabled=zoomify.jar\n').buffer);
  S = runA(E, ['zoomify.jar']);
  ok(S.has('zoomify.jar'), '2 a jar turned off in the mod list after b93-7 stays off');
  ok(E.logs[0].includes('still off') && !E.logs[0].includes('loaded again'), '2 log: ' + E.logs[0]);

  // 3. beta.93 turns polyplus off after a failed start on build K7 -> kept off on K7, loaded again once on K8.
  runB(E, 'polyplus-2.4.1+26.2.jar');
  ok(JSON.parse(E.store.get('minecraft.webmods.b937.autoOff'))['polyplus-2.4.1+26.2.jar'] === 'K7', '3 writer marks the jar with this build (K7)');
  ok(E.logs.some(l => l.startsWith('[B93-7] Webcraft writes disabled=polyplus')), '3 writer log');
  E.g.__b937Back = undefined; E.g.__b937Said = undefined;
  E.idb.set('/config/mods/state.txt', new TextEncoder().encode('disabled=zoomify.jar\ndisabled=polyplus-2.4.1+26.2.jar\n').buffer);
  S = runA(E, ['zoomify.jar', 'polyplus-2.4.1+26.2.jar']);
  ok(S.has('polyplus-2.4.1+26.2.jar') && S.has('zoomify.jar'), '3 same build K7: the failed jar stays off (no retry loop)');
  const E2 = env('K8', 'disabled=zoomify.jar\ndisabled=polyplus-2.4.1+26.2.jar\n');
  for (const [k, v] of E.store) E2.store.set(k, v);
  S = runA(E2, ['zoomify.jar', 'polyplus-2.4.1+26.2.jar']);
  ok(!S.has('polyplus-2.4.1+26.2.jar') && S.has('zoomify.jar'), '3 new build K8: the failed jar gets one more start, the user\'s jar stays off');
  await tick(); await tick(); await tick();
  ok(E2.stateText() === 'disabled=zoomify.jar\n', '3 K8 state.txt keeps only the user line: ' + JSON.stringify(E2.stateText()));

  // 4. Worker (no document/localStorage): nothing changes.
  const W = env('K7', 'disabled=a.jar\n', { worker: true });
  S = runA(W, ['a.jar']);
  ok(S.has('a.jar') && W.logs.length === 0, '4 worker: no change, no log');

  // 5. Lobby check line with a fake runtime.
  const logs = [];
  const fakeRt = {
    invokeStatic(c, n) { if (n === 'getInstance') return { __cls: 'mc' }; if (n === 'replacesTitleScreen') return 1; if (n === 'enabled') return 0;
      if (n === 'getMainMenu') return { __cls: 'choice' }; throw new Error('no ' + n); },
    getField() { return { __cls: 'net/minecraft/client/gui/screens/TitleScreen' }; },
    invokeVirtual(o, n) { if (n === 'getOverlay') return null; if (n === 'name') return 'VANILLA'; },
    getStatic() { return 1; }, asJsString: s => s,
  };
  const G = { __minecraftEngineSite: { engine: { runtime: fakeRt, records: [
    { id: 'polyplus', runtimeStatus: 'active' }, { id: 'oneconfig', runtimeStatus: 'active' },
    { id: 'sodium', runtimeStatus: 'error', impossible: 'Sodium replaces ...' }] } }, __b937Off: ['zoomify.jar'] };
  const timers = [];
  const C = piece['B93-7-lobby-check-log'].replace(/var e=$/, '}');
  const obj = new Function('globalThis', 'console', 'setTimeout', 'setInterval', 'clearInterval', 'return {' + C + '}')(
    G, { info: m => logs.push(m) }, f => timers.push(f), f => { timers.push(f); return 1; }, () => {});
  obj.engineTitle(); obj.engineTitle();
  timers.forEach(f => f());
  ok(timers.length === 3, '5 title hook arms its timers once (got ' + timers.length + ')');
  const L = logs.find(l => l.startsWith('[B93-7] lobby check:')) || '';
  ok(L.includes('polyplus=active oneconfig=active') && L.includes('replacesTitleScreen=true enabled=false lobbyFailed=true mainMenu=VANILLA')
     && L.includes('sodium:error') && L.includes('state.txt off: zoomify.jar') && L.includes('screen=net/minecraft/client/gui/screens/TitleScreen'), '5 ' + L);
  ok(logs.some(l => l === '[B93-7] screen -> net/minecraft/client/gui/screens/TitleScreen'), '5 screen change line');
  console.log(fails ? fails + ' FAILED' : 'ALL PASS');
})();
