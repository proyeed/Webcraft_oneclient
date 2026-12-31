// Extract every class of Webcraft's own 26.3 engine (engine-classes.wcp) into <B>/engine-classes for javap.
// Usage: node unpack-all.cjs <B folder>
const fs = require('node:fs'), path = require('node:path');
const B = process.argv[2];
require(path.join(B, 'unpack-engine-tool.js'));
const T = globalThis.EaglerJvmTranslator;
const src = T.classDirectory(new Uint8Array(fs.readFileSync(path.join(B, 'engine-classes.wcp'))));
let count = 0;
for (const [n, e] of src.entries) {
  if (!n.endsWith('.class')) continue;
  const out = path.join(B, 'engine-classes', n);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, T.extractZipEntry(src, e, true));
  count++;
}
console.log('extracted', count);
