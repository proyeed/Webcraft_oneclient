// MIX2 t350: runs recipe 350's patched webcraftRememberServerRoots / webcraftServerJars (extracted by tools\t350prep.py)
// on the 140-jar pack's real fabric.mod.json data. Server plan emulation: mods with environment "client" are "elsewhere"
// (dropped by the engine's d() on side server), all others are kept (loader.mods). This over-keeps "*" mods the engine's
// class scan would call client-only, which can only ADD needs, so the sent list is an upper bound.
const {webcraftRememberServerRoots, webcraftServerJars} = require('./fn.js');
const mods = require('./mods140.json');
let fail = 0; const check = (ok, msg) => { console.log((ok ? 'PASS ' : 'FAIL ') + msg); if (!ok) fail++; };
const kept = mods.filter(m => m.environment !== 'client' && m.id !== 'crashpatch');
const loader = {mods: kept.map(m => ({id: m.id, file: m.filename, bundled: false, parent: null, json: {id: m.id, provides: m.provides, depends: m.depends}}))};
const planned = mods.map(m => ({filename: m.filename, id: m.id, status: m.environment === 'client' ? 'elsewhere' : 'active', provides: m.provides}));
const logs = []; const oi = console.info; console.info = s => logs.push(s);
const jarsA = mods.map(m => ({filename: m.filename})), jarsB = mods.map(m => ({filename: m.filename}));
const before = webcraftRememberServerRoots(jarsA, loader);           // the call shape before 350 (no plan): old behaviour
const after = webcraftRememberServerRoots(jarsB, loader, planned);
const sentNow = webcraftServerJars(jarsB, jarsB).map(j => j.filename);
console.info = oi;
const extra = [...after].filter(f => !before.has(f)).sort();
console.log('kept on server:', kept.length, '| old transfer:', before.size, '| new transfer:', after.size);
console.log('extra client-only JARs sent:', extra.join(', ') || '(none)');
logs.forEach(l => console.log('console.info: ' + l));
const one = mods.find(m => m.id === 'oneconfig');
check(!before.has(one.filename), 'before 350: OneConfig JAR is not sent to the server (the bug)');
check(after.has(one.filename), 'after 350: OneConfig JAR is sent (provides oneconfigv1)');
for (const id of ['evergreenhud', 'polysprint']) {
  const m = loader.mods.find(x => x.id === id);
  const have = new Set(); for (const f of after) { const r = mods.find(x => x.filename === f); have.add(r.id); r.provides.forEach(p => have.add(p)); }
  const missing = Object.keys(m.json.depends).filter(d => !have.has(d) && !['minecraft', 'java', 'fabricloader', 'fabric-api', 'fabric'].includes(d));
  check(missing.length === 0, id + ': every dependency is in a transferred JAR' + (missing.length ? ' (missing ' + missing + ')' : ''));
}
for (const f of extra) { const r = planned.find(p => p.filename === f); check(r.status === 'elsewhere', 'extra ' + f + ' is a client-only mod (server drops it, as on desktop)'); }
const unneeded = planned.filter(p => p.status === 'elsewhere' && !after.has(p.filename)).length;
check(unneeded > 0, unneeded + ' client-only JARs nobody on the server needs are still not sent');
check(sentNow.length === after.size, 'webcraftServerJars returns exactly the remembered roots (' + sentNow.length + ')');
console.log(fail ? fail + ' FAILED' : 'ALL PASS'); process.exit(fail ? 1 : 0);
