// Offline test of recipe 250, pieces cut from the BUILT b93-9 translator (argv[2]).
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const rec = JSON.parse(fs.readFileSync(__dirname + '/../recipes/250-B93-9-no-blame-for-background-tab-gl-loss.json', 'utf8'));
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
for (const r of rec) { const n = src.split(r.replacement).length - 1; ok(n === 1, r.id + ': present x' + n + ' in the built translator'); }
const A = rec[0].replacement.slice(0, rec[0].replacement.length - rec[0].anchor.length);
// fake page
let now = 1000; const L = {}; const logs = [];
const doc = { hidden: false, addEventListener: (k, f) => { L['doc:' + k] = f; } };
const g = { document: doc, performance: { now: () => now }, addEventListener: (k, f) => { L['win:' + k] = f; } };
const con = { info: m => logs.push(m), warn: m => logs.push(m) };
new Function('globalThis', 'console', A)(g, con);
const W = g.__b939;
ok(!!W && !W.glitch(), '1 visible tab, no loss: no glitch (' + (W && W.why()) + ')');
// recovery entry with a fake original body
const B = rec[1].replacement;
const obj = new Function('globalThis', 'console', 'return {' + B + 'return {action:"original"}}}')(g, con);
ok(obj.engineRecoverFromFailure(new Error('x'), 'Starting game with mods').action === 'original', '1 normal failure goes to beta.93 recovery (blame as before)');
// alt-tab: hidden, then context lost, then shown, then restored
now = 50000; doc.hidden = true; L['doc:visibilitychange']();
ok(W.glitch(), '2 tab hidden: glitch');
now = 60000; L['win:webglcontextlost']();
now = 120000; doc.hidden = false; L['doc:visibilitychange']();
now = 121000; L['win:webglcontextrestored']();
const r = obj.engineRecoverFromFailure({ detailMessage: 'Cannot invoke ... on null' }, 'Starting game with mods', { persistHeld: true });
ok(r.action === 'reload' && r.persisted === true && r.filename === null && Object.keys(r.failedMods).length === 0, '2 failure right after the loss: reload, no jar named, nothing persisted');
ok(logs.some(l => l.startsWith('[B93-9] Starting game with mods failed while WebGL context was lost')), '2 log: ' + logs[logs.length - 1]);
r.persistPromise.then(v => ok(v === false, '2 persistPromise resolves false (no state.txt write)'));
// boot_main's own test for "reload": ("reload"===n.action&&!0===n.isolated&&n.filename||!0===n.persisted)
ok(('reload' === r.action && true === r.isolated && r.filename) || true === r.persisted, '2 js_boot_main reloads the page on this result');
// well after: normal again
now = 121000 + 95000;
ok(!W.glitch(), '3 95 s after the loss, visible: normal blame again (' + W.why() + ')');
ok(obj.engineRecoverFromFailure(new Error('y'), 'x').action === 'original', '3 normal recovery');
ok(logs.some(l => l.includes('[B93-9] WebGL context lost at') && l.includes('while the tab was in the background')), '4 loss log line');
// 3. classBytes miss logger
const C = rec[2].replacement;
const xe = new Map(); const q = { addMethod: (c, n, d, f) => { q.f = f; } };
new Function('globalThis', 'console', 'q', 'K', 'xe', 'Se', 'je', C)(g, con, q, 'K', xe, n => n === 'a/B' ? new Uint8Array([1]) : null, b => b);
ok(q.f('a/B') !== null && q.f('x/Missing') === null && q.f('x/Missing') === null && q.f('java/lang/Foo') === null, '5 classBytes returns the same values');
ok(logs.filter(l => l.includes('class bytes of x/Missing')).length === 1 && !logs.some(l => l.includes('java/lang/Foo')), '5 one miss line, JDK skipped');
setTimeout(() => console.log(fails ? fails + ' FAILED' : 'ALL PASS'), 10);
