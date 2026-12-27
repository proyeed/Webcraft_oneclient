// C12: offline test of the C12 recipe (recipes\40__U1-091-C12-W3-java-lang-foreign-263.json) outside the browser,
// using W3's harness approach (natives\ffm\ffm-node-test.mjs): the recipe's own java.lang.foreign JS registers its
// classes on a minimal stand-in translator; then the test does what C2ME's NativeLoader / BindingsTemplate / Bindings
// and the C12 mixins do in the game: libraryLookup on the served library resource, find the three 26.3 symbols with
// the "_generic" suffix, downcallHandle with the BindingsTemplate descriptors (JAVA_LONG data pointer, JAVA_FLOAT
// return, Option.critical(true) for the volume call), copy each case's native data into an Arena segment, call, and
// compare float bits with 26.3 Java's results (same case file as run-wasm.mjs). The volume call passes a HEAP segment
// (MemorySegment.ofArray(float[]).asSlice(0, total * 4)), as the mixins pass DensityBuffer's array.
// usage: KiroCrew.exe ffm263-node-test.mjs <recipe.json> <cases.bin> <out.json>
import fs from 'fs';
const [recipePath, casePath, outPath] = process.argv.slice(2);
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
    if (cls === 'java/nio/file/Files' && name === 'readAllBytes') { const b = args[0].bytes; return new Int8Array(b.buffer, b.byteOffset, b.length); }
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
const FDvoid = S('java/lang/foreign/FunctionDescriptor', 'ofVoid([Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/FunctionDescriptor;');
const critical = S('java/lang/foreign/Linker$Option', 'critical(Z)Ljava/lang/foreign/Linker$Option;');
const linker = S('java/lang/foreign/Linker', 'nativeLinker()Ljava/lang/foreign/Linker;')();
const dh = M(linker, 'downcallHandle(Ljava/lang/foreign/FunctionDescriptor;[Ljava/lang/foreign/Linker$Option;)Ljava/lang/invoke/MethodHandle;');
const ofArray = S('java/lang/foreign/MemorySegment', 'ofArray([F)Ljava/lang/foreign/MemorySegment;');
const ofBytes = S('java/lang/foreign/MemorySegment', 'ofArray([B)Ljava/lang/foreign/MemorySegment;');
const copy = S('java/lang/foreign/MemorySegment', 'copy(Ljava/lang/foreign/MemorySegment;JLjava/lang/foreign/MemorySegment;JJ)V');
const out = { checks: [] };
const ok = (c, m) => { out.checks.push((c ? 'ok ' : 'FAIL ') + m); if (!c) out.failed = (out.failed || 0) + 1; };
const sym = {};
for (const n of ['c2me_natives_noise_stack_263_get', 'c2me_natives_noise_stack_263_add_to_volume', 'c2me_natives_end_islands_263_sample', 'c2me_natives_biome_access_sample']) {
  const f = find(n + '_generic'); ok(f.present, 'find ' + n + '_generic'); sym[n] = f.value;
}
const I = VL.JAVA_INT, D = VL.JAVA_DOUBLE, F = VL.JAVA_FLOAT, J = VL.JAVA_LONG, A = VL.ADDRESS;
const mhGet = dh(FDof(F, [J, D, D, D]), [critical(0)]);
const mhVol = dh(FDvoid([J, A, I, I, I, I, I, I, I, I, I, D, D, F, I]), [critical(1)]);
const mhEnd = dh(FDof(F, [J, I, I]), [critical(0)]);
const buf = fs.readFileSync(casePath);
const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
let p = 0;
const u8 = () => dv.getUint8(p++), i32 = () => { const v = dv.getInt32(p, true); p += 4; return v; };
const f64 = () => { const v = dv.getFloat64(p, true); p += 8; return v; }, u32 = () => { const v = dv.getUint32(p, true); p += 4; return v; };
const sc = new DataView(new ArrayBuffer(4)); const bits = f => { sc.setFloat32(0, f, true); return sc.getUint32(0, true); };
const st = { stackPoints: 0, stackMismatch: 0, volumeValues: 0, volumeMismatch: 0, endPoints: 0, endMismatch: 0, cases: 0 };
const alloc = M(arena, 'allocate(JJ)Ljava/lang/foreign/MemorySegment;');
for (;;) {
  const type = u8(); if (type === 0) break;
  const n0 = i32();
  const bytes = new Int8Array(buf.buffer.slice(buf.byteOffset + p, buf.byteOffset + p + n0)); p += n0;
  const seg = alloc(BigInt(n0), 64n);
  copy(ofBytes(bytes), 0n, seg, 0n, BigInt(n0));
  const ptr = M(seg, 'address()J')();
  st.cases++;
  const n = i32();
  if (type === 1) for (let i = 0; i < n; i++) {
    const x = f64(), y = f64(), z = f64(), e = u32();
    st.stackPoints++; if (bits(mhGet._jsFn(sym.c2me_natives_noise_stack_263_get, ptr, x, y, z)) !== e) st.stackMismatch++;
  } else if (type === 2) for (let v = 0; v < n; v++) {
    const sx = i32(), sy = i32(), sz = i32(), mx = i32(), my = i32(), mz = i32(), stx = i32(), sty = i32(), stz = i32();
    const xz = f64(), ys = f64(); const amp = dv.getFloat32(p, true); p += 4; i32(); const total = i32();
    const arr = new Float32Array(total + 3);
    for (let i = 0; i < total; i++) { arr[i] = dv.getFloat32(p, true); p += 4; }
    const heap = M(ofArray(arr), 'asSlice(JJ)Ljava/lang/foreign/MemorySegment;')(0n, BigInt(total * 4));
    mhVol._jsFn(sym.c2me_natives_noise_stack_263_add_to_volume, ptr, heap, mx, my, mz, stx, sty, stz, sx, sy, sz, xz, ys, amp, 0);
    for (let i = 0; i < total; i++) { st.volumeValues++; if (bits(arr[i]) !== u32()) st.volumeMismatch++; }
  } else if (type === 3) for (let i = 0; i < n; i++) {
    const bx = i32(), bz = i32(), e = u32();
    st.endPoints++; if (bits(mhEnd._jsFn(sym.c2me_natives_end_islands_263_sample, ptr, bx, bz)) !== e) st.endMismatch++;
  }
}
Object.assign(out, st, { mismatches: st.stackMismatch + st.volumeMismatch + st.endMismatch });
ok(out.mismatches === 0, 'all values bit-exact through the recipe path');
fs.writeFileSync(outPath, JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
process.exit(out.failed ? 1 : 0);
