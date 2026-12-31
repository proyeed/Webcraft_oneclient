// unsupported_check_built.mjs TRANSLATOR ENTRIES.json : loads a built (minified) translator and runs its own exported #139 checks
// (getImpossibleModReason, detectUnsupportedNativePayload) on every mod and nested jar of the 140-jar set.
import fs from 'fs'; import vm from 'vm';
const [tr, ej] = process.argv.slice(2);
const ctx = { console: { log() {}, info() {}, warn() {}, error() {}, debug() {} }, setTimeout, clearTimeout, TextDecoder, TextEncoder, Uint8Array, DataView, performance };
ctx.self = ctx; ctx.globalThis = ctx; ctx.window = undefined;
vm.createContext(ctx);
try { vm.runInContext(fs.readFileSync(tr, 'utf8'), ctx, { filename: 'translator.js' }); } catch (e) { console.log('load error (continuing):', String(e).slice(0, 200)); }
const api = ctx.MinecraftWebJvmTranslator || ctx.EaglerJvmTranslator;
if (!api || !api.detectUnsupportedNativePayload) { console.log('no api; keys:', Object.keys(ctx).slice(0, 40)); process.exit(2); }
const mods = JSON.parse(fs.readFileSync(ej, 'utf8'));
let hits = 0;
for (const m of mods) {
  const id = m.id || m.parent || '';
  const r1 = m.id ? api.getImpossibleModReason(m.id) : '';
  const r2 = api.detectUnsupportedNativePayload(m.names, id);
  const r3 = m.parent ? api.detectUnsupportedNativePayload(m.names, m.parent) : '';
  if (r1 || r2 || r3) { hits++; console.log('FLAG', m.file, 'id=' + m.id, 'parent=' + m.parent, '|', r1 || r2 || r3); }
}
console.log('zips', mods.length, 'flagged', hits);
