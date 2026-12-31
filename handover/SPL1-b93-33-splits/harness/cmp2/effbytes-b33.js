// SPL1 copy of CMP2\tools\effbytes.js: translator = argv[2] (combined b93-33s + CMP2's test-only export), out dir = argv[3].
// CMP2: the bytes Webcraft's getResourceBytes gives Mixin for each analyzed plugin class: jar entry -> webcraftSourcePort
// -> tt(remap, no 1.21/SRG). Writes scratch/eff/<name>.class and prints sha256 of jar bytes and effective bytes.
'use strict';
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const D = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\CMP2-warm-weave'; const OUT = process.argv[3];
require(path.resolve(process.argv[2]));
const port = globalThis.__cmpPort, tt = globalThis.__cmpTT;
const list = JSON.parse(fs.readFileSync(path.join(D, 'logs', 'plugin-classes.json'), 'utf8'));
fs.mkdirSync(OUT, { recursive: true });
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
for (const [name, file] of Object.entries(list)) {
  const raw = new Uint8Array(fs.readFileSync(file));
  const p = port(raw); let r = p, err = null;
  try { r = tt(p, false, false); } catch (e) { err = String(e).slice(0, 120); }
  fs.writeFileSync(path.join(OUT, name.replace(/\//g, '_') + '.class'), r);
  if (p !== raw) fs.writeFileSync(path.join(OUT, name.replace(/\//g, '_') + '.ported.class'), p);
  if (p !== raw) console.log(JSON.stringify({ name, portedOnly: sha(p) }));
  console.log(JSON.stringify({ name, jar: sha(raw), ported: p !== raw, remapped: r !== p, effective: sha(r), len: r.length, err }));
}
