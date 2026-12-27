// W3: offline test of natives\ffm\w3-ffm.js outside the browser (KiroCrew's Electron as Node, ELECTRON_RUN_AS_NODE=1):
// a minimal stand-in for the translator object `j` records the classes the module registers; then the test runs
// C2ME's own call sequence: Arena.ofAuto, libraryLookup (on the served resource bytes), find, downcallHandle +
// bindTo-style call, struct layout + varHandle writes, heap-segment critical call; and writes the biome-access
// results for the inputs in biome-cases.json (made by the Java side) to biome-wasm.json.
// usage: KiroCrew.exe ffm-node-test.mjs <recipe.json> <biome-cases.json> <out.json>
import fs from 'fs';
const [recipePath, casesPath, outPath] = process.argv.slice(2);
const recipe = JSON.parse(fs.readFileSync(recipePath, 'utf8'));
const code = recipe[0].replacement.slice('(j=>{'.length, recipe[0].replacement.lastIndexOf('function L(){'));
const classes = {};
const j = {
  registerNativeClass(n, d) { const c = classes[n] || (classes[n] = { methods: {}, staticMethods: {}, staticFields: {} }); Object.assign(c.methods, d.methods || {}); Object.assign(c.staticMethods, d.staticMethods || {}); Object.assign(c.staticFields, d.staticFields || {}); },
  makeException(c, m) { const e = new Error(c + ': ' + m); e.__cls = c; return e; },
  _openResourceStream(n) { return null; },
  _resourceStream(bytes) { return { bytes }; },
  invokeStatic(cls, name, desc, args) {
    if (cls === 'java/util/Optional') return { present: args[0] != null, value: args[0] };
    if (cls === 'java/nio/file/Files' && name === 'readAllBytes') { const b = args[0].bytes; const a = new Int8Array(b.buffer, b.byteOffset, b.length); return a; }
    throw new Error('invokeStatic ' + cls + '.' + name);
  },
  invokeVirtual() { return 'path'; }
};
globalThis.atob = globalThis.atob || (s => Buffer.from(s, 'base64').toString('binary'));
new Function('j', code)(j);
const S = (c, m) => classes[c].staticMethods[m];
const M = (o, m) => classes[o.__cls].methods[m].bind(o);
const res = j._openResourceStream('unknown-unknown-libc2me-opts-natives-math.so');
if (!res) throw new Error('resource not served');
const arena = S('java/lang/foreign/Arena', 'ofAuto()Ljava/lang/foreign/Arena;')();
const lookup = S('java/lang/foreign/SymbolLookup', 'libraryLookup(Ljava/nio/file/Path;Ljava/lang/foreign/Arena;)Ljava/lang/foreign/SymbolLookup;')({ bytes: res.bytes }, arena);
const find = n => M(lookup, 'find(Ljava/lang/String;)Ljava/util/Optional;')(n);
const VL = classes['java/lang/foreign/ValueLayout'].staticFields;
const FDof = S('java/lang/foreign/FunctionDescriptor', 'of(Ljava/lang/foreign/MemoryLayout;[Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/FunctionDescriptor;');
const linker = S('java/lang/foreign/Linker', 'nativeLinker()Ljava/lang/foreign/Linker;')();
const dh = M(linker, 'downcallHandle(Ljava/lang/foreign/FunctionDescriptor;[Ljava/lang/foreign/Linker$Option;)Ljava/lang/invoke/MethodHandle;');
const out = { checks: [] };
const ok = (c, m) => { out.checks.push((c ? 'ok ' : 'FAIL ') + m); if (!c) out.failed = (out.failed || 0) + 1; };
// NativeLoader's ISA call
const isaSym = find('c2me_natives_get_system_isa');
ok(isaSym.present, 'find c2me_natives_get_system_isa');
const isa = dh(FDof(VL.JAVA_INT, [VL.JAVA_BOOLEAN]), [])._jsFn(isaSym.value, 0);
ok(isa === 0, 'get_system_isa -> 0 (GENERIC)');
// biome access, both handle shapes Bindings uses (bindTo(symbol) then invokeExact)
const ba = find('c2me_natives_biome_access_sample_generic');
ok(ba.present, 'find c2me_natives_biome_access_sample_generic');
const baMh = dh(FDof(VL.JAVA_INT, [VL.JAVA_LONG, VL.JAVA_INT, VL.JAVA_INT, VL.JAVA_INT]), []);
const cases = JSON.parse(fs.readFileSync(casesPath, 'utf8'));
const masks = [];
const t0 = performance.now();
for (const c of cases) masks.push(baMh._jsFn(ba.value, BigInt(c[0]), c[1], c[2], c[3]));
const t1 = performance.now();
out.biomeMasks = masks; out.biomeMs = t1 - t0; out.biomeCalls = cases.length;
// struct layout + varHandle + native segment, as BindingsTemplate builds double_octave_sampler_data
const L = classes['jdk/internal/foreign/W3Layout'].methods;
const struct = S('java/lang/foreign/MemoryLayout', 'structLayout([Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/StructLayout;')([
  L['withName(Ljava/lang/String;)Ljava/lang/foreign/ValueLayout$OfLong;'].call(VL.JAVA_LONG, 'length'),
  L['withName(Ljava/lang/String;)Ljava/lang/foreign/ValueLayout$OfDouble;'].call(VL.JAVA_DOUBLE, 'amplitude'),
  L['withName(Ljava/lang/String;)Ljava/lang/foreign/ValueLayout$OfInt;'].call(VL.JAVA_INT, 'need_shift'),
  L['withName(Ljava/lang/String;)Ljava/lang/foreign/ValueLayout$OfInt;'].call(VL.JAVA_INT, 'x')]);
ok(Number(L['byteSize()J'].call(struct)) === 24, 'struct size 24');
const gp = S('java/lang/foreign/MemoryLayout$PathElement', 'groupElement(Ljava/lang/String;)Ljava/lang/foreign/MemoryLayout$PathElement;');
ok(Number(L['byteOffset([Ljava/lang/foreign/MemoryLayout$PathElement;)J'].call(struct, [gp('need_shift')])) === 16, 'byteOffset need_shift 16');
const vh = L['varHandle([Ljava/lang/foreign/MemoryLayout$PathElement;)Ljava/lang/invoke/VarHandle;'].call(struct, [gp('amplitude')]);
const segm = M(arena, 'allocate(JJ)Ljava/lang/foreign/MemorySegment;')(24n, 64n);
ok(Number(segm.base) % 64 === 0, 'allocate aligned to 64');
vh._w3set([segm, 0n, 1.25]);
ok(vh._w3get([segm, 0n]) === 1.25, 'varHandle set/get double at offset 8');
// heap segment round trip through a critical call is exercised in the browser test (perlin batch writes into res)
fs.writeFileSync(outPath, JSON.stringify(out));
console.log(out.checks.join('\n'));
console.log('biome-access calls', cases.length, 'in', (t1 - t0).toFixed(1), 'ms; failed', out.failed || 0);
