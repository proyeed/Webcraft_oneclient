// STJ1 offline test: composes recipe 260 + 390 + 430 as the build does and runs the stand-ins step on mock mod lists.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t430.js
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const H = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover';
const rd = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const r260 = rd(H + '\\B93-10-lobby-render\\recipes\\260-B93-10-bundle-awt-standins.json');
const r390 = rd(H + '\\FRZ1-msdf-glyph-sdf\\recipes\\390-FRZ1-standins-fast-sdf.json');
const r430 = rd(H + '\\STJ1-standins-precedence\\recipes\\430-STJ1-standins-newest-wins.json');
let s = r260[0].anchor;
for (const r of [...r260, ...r390, ...r430]) {
  const n = s.split(r.anchor).length - 1;
  if (n !== 1) throw new Error(r.id + ' anchor count ' + n);
  s = s.replace(r.anchor, () => r.replacement);
}
// the composed text is "<IIFE>;L.sort(...);try{...}catch(e){}return L}" -> wrap as a function body
const body = s.slice(0, s.lastIndexOf('}'));
const run = new Function('L', 'p', 'atob', body);
const oldJar = new Uint8Array(fs.readFileSync(H + '\\P1-preview\\webcraft-awt-standins.jar'));
const newJar = new Uint8Array(fs.readFileSync(H + '\\FRZ1-msdf-glyph-sdf\\webcraft-awt-standins.jar'));
const sha = b => crypto.createHash('sha256').update(b).digest('hex').slice(0, 16).toUpperCase();
const other = { filename: 'appleskin.jar', bytes: new Uint8Array([1, 2, 3]) };
// a "future" jar: old bytes with the marker name inside (only the name is scanned)
const fut = new Uint8Array([...oldJar, ...Buffer.from('META-INF/webcraft-standins/version-7', 'latin1')]);
const cases = [
  ['old jar stored', [other, { filename: 'webcraft-awt-standins.jar', bytes: oldJar }], [], 'new'],
  ['old jar, other name', [other, { filename: 'webcraft_awt_standins (1).jar', bytes: oldJar }], [], 'new'],
  ['FRZ1 jar stored', [other, { filename: 'webcraft-awt-standins.jar', bytes: newJar }], [], 'same'],
  ['marked newer jar', [other, { filename: 'webcraft-awt-standins.jar', bytes: fut }], [], 'fut'],
  ['none stored', [other], [], 'added'],
  ['switched off', [other], ['webcraft-awt-standins.jar'], 'off'],
  ['no mods', [], [], 'empty'],
];
let fail = 0;
globalThis.__stj1Said = 0; globalThis.__b9310Said = 0;
for (const [name, L0, off, want] of cases) {
  globalThis.__stj1Said = 0; globalThis.__b9310Said = 0;
  const L = L0.map(x => ({ ...x })), p = new Set(L.map(x => x.filename).concat(off));
  const logs = []; const ci = console.info; console.info = m => logs.push(m);
  const out = run(L, p, a => Buffer.from(a, 'base64').toString('latin1'));
  console.info = ci;
  const st = out.filter(x => /standins/i.test(x.filename));
  const app = out.find(x => x.filename === 'appleskin.jar');
  let got;
  if (!out.length) got = 'empty';
  else if (!st.length) got = 'off';
  else if (st.length !== 1) got = 'dup' + st.length;
  else if (L0.every(x => !/standins/i.test(x.filename))) got = sha(st[0].bytes) === sha(newJar) ? 'added' : 'bad-added';
  else got = st[0].bytes === fut ? 'fut' : sha(st[0].bytes) === sha(newJar) ? (L0.some(x => x.bytes === newJar) ? 'same' : 'new') : 'old';
  const ok = got === want && (!L0.includes(other) || app.bytes === other.bytes);
  if (!ok) fail++;
  console.log((ok ? 'ok  ' : 'FAIL') + ' ' + name + ': want ' + want + ' got ' + got + (st[0] ? ' (' + st[0].filename + ' ' + st[0].bytes.length + ' B ' + sha(st[0].bytes) + ')' : '') + (logs.length ? '\n      log: ' + logs.join(' / ') : ''));
}
console.log(fail ? fail + ' FAIL' : 'all ok');
process.exit(fail ? 1 : 0);
