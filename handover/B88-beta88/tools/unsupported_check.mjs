// unsupported_check.mjs TRANSLATOR ENTRIES.json : runs Webcraft's own #139 checks (copied verbatim from the translator) on every mod.
import fs from 'fs';
const [tr, ej] = process.argv.slice(2);
const t = fs.readFileSync(tr, 'utf8');
const a = t.indexOf('const ENGINE_IMPOSSIBLE_MODS=new Map(['), b = t.indexOf('function shortenModCause(');
const fab = t.match(/const ENGINE_FABRIC_API_RE=[^\n]*/)[0];
const code = fab + '\n' + t.slice(a, b) + '\nreturn {getEngineImpossibleModReason, detectUnsupportedNativePayload, size: ENGINE_IMPOSSIBLE_MODS.size};';
const api = new Function(code)();
const mods = JSON.parse(fs.readFileSync(ej, 'utf8'));
let hits = 0;
for (const m of mods) {
  const id = m.id || m.parent || '';
  const r1 = m.id ? api.getEngineImpossibleModReason(m.id) : '';
  const r2 = api.detectUnsupportedNativePayload(m.names, id);
  if (r1 || r2) { hits++; console.log('FLAG', m.file, 'id=' + m.id, 'parent=' + m.parent, '|', r1 || r2); }
}
console.log('impossible-list size', api.size, 'zips', mods.length, 'flagged', hits);
