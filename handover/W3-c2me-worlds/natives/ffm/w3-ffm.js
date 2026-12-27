// W3: java.lang.foreign for Webcraft's JVM, the subset C2ME's natives-math calls (tools\ffmrefs.py ->
// logs\ffm-refs.txt), on the browser's own WebAssembly. Installed by recipes\w3-java-lang-foreign.json into the
// translator (js_translator.js, at the start of its java.nio module, where `j` is the translator instance).
// - A "native library" is a WebAssembly module: SymbolLookup.libraryLookup(path, arena) reads the file at path and
//   instantiates it; find(name) returns a symbol segment for an exported function. Native memory is that module's
//   linear memory (the process memory a real native library shares with its allocations).
// - The resource C2ME's NativeLoader asks for on this platform ("<os>-<arch>-libc2me-opts-natives-math.so" with
//   Webcraft's os/arch, i.e. "unknown-unknown-...") is served from the wasm build of C2ME's own sources
//   (natives\wasm\build.ps1), so NativeLoader.load0 copies it to a temp file and libraryLookup really loads it.
// - Linker.nativeLinker().downcallHandle(...) gives a MethodHandle (Webcraft's _jsFn kind) that converts Java
//   carriers to the wasm function's own parameter types (read from the module's type section): pointers are i32 in
//   wasm32, so a JAVA_LONG address or an ADDRESS segment becomes its i32 address. Heap segments (MemorySegment.ofArray)
//   passed to a call (Linker.Option.critical(true)) are copied into linear memory for the call and copied back after.
// - Memory layouts and VarHandles from layouts (coordinates: segment, long base offset) follow the JDK's rules for
//   offsets and sizes; values are little endian, as on every platform C2ME ships for.
// shortcut: Arena.ofAuto() memory is a bump allocator that never frees (C2ME allocates its sampler data once per
// noise / aquifer instance); upgrade to a free list if a long session shows linear memory growing without bound.
(function (j) {
  if (j.__w3ffm) return;
  j.__w3ffm = 1;
  var F = "java/lang/foreign/", JI = "jdk/internal/foreign/W3";
  var SEG = JI + "Segment", LAY = JI + "Layout", PATH = JI + "PathElement", ARENA = JI + "Arena", SLA = JI + "SlicingAllocator",
    LOOKUP = JI + "SymbolLookup", LINKER = JI + "Linker", FD = JI + "FunctionDescriptor", OPTION = JI + "LinkerOption";
  var WASM_B64 = "__W3_WASM_B64__";
  var LIB = "libc2me-opts-natives-math.so";
  var num = function (v) { return typeof v === "bigint" ? Number(v) : Number(v || 0); };
  var ex = function (cls, msg) { return j.makeException(cls, msg == null ? null : String(msg)); };
  var reg = function (name, def) { j.registerNativeClass(name, def); };

  function b64bytes(s) {
    var bin = atob(s), u = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return u;
  }

  // ---- resource: the library C2ME names on this platform ----
  var origOpen = j._openResourceStream;
  j._openResourceStream = function (name, flag) {
    var n = String(name);
    // NativeLoader asks for "<os>-<arch>-" + LIB; in Webcraft netty's SystemPropertyUtil gives os and arch "unknown"
    // (run s3: "Cannot find native library unknown-unknown-libc2me-opts-natives-math.so")
    if (n === "unknown-unknown-" + LIB || n === "linux-unknown-" + LIB) {
      if (!j.__w3wasmBytes) j.__w3wasmBytes = b64bytes(WASM_B64);
      return this._resourceStream(j.__w3wasmBytes);
    }
    return origOpen.apply(this, arguments);
  };

  // ---- wasm module reading: export name -> param / result types ----
  function wasmSignatures(b) {
    var p = 8, types = [], funcTypes = [], imports = 0, exports = {};
    function leb() { var r = 0, s = 0, x; do { x = b[p++]; r |= (x & 0x7f) << s; s += 7; } while (x & 0x80); return r >>> 0; }
    function str() { var n = leb(), v = ""; for (var i = 0; i < n; i++) v += String.fromCharCode(b[p + i]); p += n; return v; }
    var T = { 0x7f: "i32", 0x7e: "i64", 0x7d: "f32", 0x7c: "f64", 0x7b: "v128" };
    while (p < b.length) {
      var id = b[p++], size = leb(), end = p + size;
      if (id === 1) {
        for (var n = leb(), i = 0; i < n; i++) {
          p++; var pc = leb(), ps = []; for (var k = 0; k < pc; k++) ps.push(T[b[p++]]);
          var rc = leb(), rs = []; for (k = 0; k < rc; k++) rs.push(T[b[p++]]);
          types.push({ params: ps, results: rs });
        }
      } else if (id === 2) {
        for (n = leb(), i = 0; i < n; i++) { str(); str(); var kind = b[p++]; if (kind === 0) { leb(); imports++; } else if (kind === 1) { p++; var fl = leb(); leb(); if (fl & 1) leb(); } else if (kind === 2) { fl = leb(); leb(); if (fl & 1) leb(); } else p += 2; }
      } else if (id === 3) {
        for (n = leb(), i = 0; i < n; i++) funcTypes.push(leb());
      } else if (id === 7) {
        for (n = leb(), i = 0; i < n; i++) { var nm = str(), kd = b[p++], ix = leb(); if (kd === 0) exports[nm] = types[funcTypes[ix - imports]]; }
      }
      p = end;
    }
    return exports;
  }

  // ---- native memory (the loaded library's linear memory) ----
  var LIBS = j.__w3libs || (j.__w3libs = []);
  function nativeLib() {
    if (!LIBS.length) throw ex("java/lang/IllegalStateException", "no native library loaded: native memory is the library's WebAssembly memory");
    return LIBS[0];
  }
  function alloc(size, align) {
    var L = nativeLib(); size = Math.max(0, size); align = Math.max(1, align || 1);
    var at = Math.ceil(L.bump / align) * align, end = at + size;
    var need = end - L.memory.buffer.byteLength;
    if (need > 0) L.memory.grow(Math.ceil(need / 65536));
    L.bump = end;
    new Uint8Array(L.memory.buffer, at, size).fill(0); // the JDK zeroes Arena allocations
    return at;
  }

  // ---- segments ----
  function seg(o) { o.__cls = SEG; return o; }
  function nativeSeg(addr, size) { return seg({ heap: null, base: addr, size: size }); }
  function view(s) {
    if (s.heap) return new DataView(s.heap.buffer, s.heap.byteOffset, s.heap.byteLength);
    return new DataView(nativeLib().memory.buffer);
  }
  function check(s, off, n) {
    if (off < 0 || off + n > s.size) throw ex("java/lang/IndexOutOfBoundsException", "Out of bound access on segment " + s.base + "+" + s.size + "; offset " + off + ", length " + n);
  }
  function rd(s, t, off) {
    var d = view(s), a = s.base + off;
    switch (t) {
      case "I": check(s, off, 4); return d.getInt32(a, true);
      case "J": check(s, off, 8); return d.getBigInt64(a, true);
      case "D": check(s, off, 8); return d.getFloat64(a, true);
      case "F": check(s, off, 4); return d.getFloat32(a, true);
      case "S": check(s, off, 2); return d.getInt16(a, true);
      case "B": check(s, off, 1); return d.getInt8(a);
      case "Z": check(s, off, 1); return d.getUint8(a) ? 1 : 0;
      case "C": check(s, off, 2); return d.getUint16(a, true);
      case "A": check(s, off, 4); return nativeSeg(d.getUint32(a, true), 0);
    }
    throw ex("java/lang/UnsupportedOperationException", "layout " + t);
  }
  function wr(s, t, off, v) {
    var d = view(s), a = s.base + off;
    switch (t) {
      case "I": check(s, off, 4); d.setInt32(a, v | 0, true); return;
      case "J": check(s, off, 8); d.setBigInt64(a, BigInt.asIntN(64, typeof v === "bigint" ? v : BigInt(Math.trunc(v))), true); return;
      case "D": check(s, off, 8); d.setFloat64(a, v, true); return;
      case "F": check(s, off, 4); d.setFloat32(a, v, true); return;
      case "S": check(s, off, 2); d.setInt16(a, v, true); return;
      case "B": check(s, off, 1); d.setInt8(a, v); return;
      case "Z": check(s, off, 1); d.setUint8(a, v ? 1 : 0); return;
      case "C": check(s, off, 2); d.setUint16(a, v, true); return;
      case "A": check(s, off, 4); d.setUint32(a, v && v.__cls === SEG ? v.base : num(v), true); return;
    }
    throw ex("java/lang/UnsupportedOperationException", "layout " + t);
  }
  function bytesOf(s) {
    return s.heap ? new Uint8Array(s.heap.buffer, s.heap.byteOffset + s.base, s.size) : new Uint8Array(nativeLib().memory.buffer, s.base, s.size);
  }
  var segMethods = {
    "address()J": function () { return BigInt(this.heap ? 0 : this.base); },
    "byteSize()J": function () { return BigInt(this.size); },
    "isNative()Z": function () { return this.heap ? 0 : 1; },
    "asSlice(J)Ljava/lang/foreign/MemorySegment;": function (o) { o = num(o); check(this, o, 0); return seg({ heap: this.heap, base: this.base + o, size: this.size - o }); },
    "asSlice(JJ)Ljava/lang/foreign/MemorySegment;": function (o, n) { o = num(o); n = num(n); check(this, o, n); return seg({ heap: this.heap, base: this.base + o, size: n }); },
    "asSlice(JJJ)Ljava/lang/foreign/MemorySegment;": function (o, n, al) { o = num(o); n = num(n); al = num(al); check(this, o, n); if (!this.heap && (this.base + o) % al) throw ex("java/lang/IllegalArgumentException", "misaligned slice"); return seg({ heap: this.heap, base: this.base + o, size: n }); },
    "reinterpret(J)Ljava/lang/foreign/MemorySegment;": function (n) { return seg({ heap: this.heap, base: this.base, size: num(n) }); },
    "fill(B)Ljava/lang/foreign/MemorySegment;": function (v) { bytesOf(this).fill(v & 0xff); return this; },
    "toString()Ljava/lang/String;": function () { return "MemorySegment{ " + (this.heap ? "heap " + this.heap.__cls : "native") + " address: " + this.base + " limit: " + this.size + " }"; }
  };
  ["I", "J", "D", "F", "S", "B", "Z", "C"].forEach(function (t) {
    var L = { I: "OfInt", J: "OfLong", D: "OfDouble", F: "OfFloat", S: "OfShort", B: "OfByte", Z: "OfBoolean", C: "OfChar" }[t];
    segMethods["get(Ljava/lang/foreign/ValueLayout$" + L + ";J)" + t] = function (lay, off) { return rd(this, t, num(off)); };
    segMethods["set(Ljava/lang/foreign/ValueLayout$" + L + ";J" + t + ")V"] = function (lay, off, v) { wr(this, t, num(off), v); };
    segMethods["getAtIndex(Ljava/lang/foreign/ValueLayout$" + L + ";J)" + t] = function (lay, i) { return rd(this, t, num(i) * lay.size); };
    segMethods["setAtIndex(Ljava/lang/foreign/ValueLayout$" + L + ";J" + t + ")V"] = function (lay, i, v) { wr(this, t, num(i) * lay.size, v); };
  });
  reg(SEG, { superName: "java/lang/Object", interfaces: [F + "MemorySegment"], methods: segMethods });
  function ofArray(a) { return seg({ heap: a, base: 0, size: a.byteLength }); }
  function copyBytes(src, so, dst, doff, n) {
    check(src, so, n); check(dst, doff, n);
    var s = src.heap ? new Uint8Array(src.heap.buffer, src.heap.byteOffset + src.base + so, n) : new Uint8Array(nativeLib().memory.buffer, src.base + so, n);
    var d = dst.heap ? new Uint8Array(dst.heap.buffer, dst.heap.byteOffset + dst.base + doff, n) : new Uint8Array(nativeLib().memory.buffer, dst.base + doff, n);
    d.set(s.slice());
  }
  reg(F + "MemorySegment", {
    isInterface: true, interfaces: [],
    staticFields: { NULL: nativeSeg(0, 0) },
    staticMethods: {
      "ofArray([B)Ljava/lang/foreign/MemorySegment;": ofArray, "ofArray([S)Ljava/lang/foreign/MemorySegment;": ofArray,
      "ofArray([I)Ljava/lang/foreign/MemorySegment;": ofArray, "ofArray([J)Ljava/lang/foreign/MemorySegment;": ofArray,
      "ofArray([F)Ljava/lang/foreign/MemorySegment;": ofArray, "ofArray([D)Ljava/lang/foreign/MemorySegment;": ofArray,
      "ofArray([C)Ljava/lang/foreign/MemorySegment;": ofArray,
      "ofAddress(J)Ljava/lang/foreign/MemorySegment;": function (a) { return nativeSeg(num(a), 0); },
      "copy(Ljava/lang/foreign/MemorySegment;JLjava/lang/foreign/MemorySegment;JJ)V": function (s, so, d, doff, n) { copyBytes(s, num(so), d, num(doff), num(n)); },
      "copy(Ljava/lang/Object;ILjava/lang/foreign/MemorySegment;Ljava/lang/foreign/ValueLayout;JI)V": function (arr, si, d, lay, doff, cnt) {
        var es = arr.BYTES_PER_ELEMENT; copyBytes(ofArray(arr), (si | 0) * es, d, num(doff), (cnt | 0) * es);
      },
      "copy(Ljava/lang/foreign/MemorySegment;Ljava/lang/foreign/ValueLayout;JLjava/lang/Object;II)V": function (s, lay, so, arr, di, cnt) {
        var es = arr.BYTES_PER_ELEMENT; copyBytes(s, num(so), ofArray(arr), (di | 0) * es, (cnt | 0) * es);
      }
    }
  });

  // ---- layouts ----
  function layout(o) { o.__cls = LAY; return o; }
  function val(t, size) { return layout({ k: "v", t: t, size: size, align: size, name: null }); }
  function clone(l, patch) { var o = {}; for (var k in l) if (k !== "__cls") o[k] = l[k]; for (k in patch) o[k] = patch[k]; return layout(o); }
  function arr(a) { return a ? Array.prototype.slice.call(a) : []; }
  function group(kind, members) {
    var off = 0, size = 0, align = 1, offs = [];
    for (var i = 0; i < members.length; i++) {
      var m = members[i];
      if (kind === "struct") {
        if (off % m.align) throw ex("java/lang/IllegalArgumentException", "Invalid alignment constraint for member layout: " + (m.name || m.t));
        offs.push(off); off += m.size;
      } else { offs.push(0); off = Math.max(off, m.size); }
      align = Math.max(align, m.align);
    }
    size = off;
    if (size % align) throw ex("java/lang/IllegalArgumentException", "Layout size " + size + " is not a multiple of its alignment " + align);
    return layout({ k: kind, members: members, offs: offs, size: size, align: align, name: null });
  }
  function resolve(l, paths) {
    var off = 0, cur = l;
    for (var i = 0; i < paths.length; i++) {
      var pe = paths[i];
      if (pe.group != null) {
        if (cur.k !== "struct" && cur.k !== "union") throw ex("java/lang/IllegalArgumentException", "not a group layout");
        var at = -1;
        for (var m = 0; m < cur.members.length; m++) if (cur.members[m].name === pe.group) { at = m; break; }
        if (at < 0) throw ex("java/lang/IllegalArgumentException", "Bad layout path: cannot resolve '" + pe.group + "'");
        off += cur.offs[at]; cur = cur.members[at];
      } else {
        if (cur.k !== "seq") throw ex("java/lang/IllegalArgumentException", "not a sequence layout");
        off += pe.index * cur.elem.size; cur = cur.elem;
      }
    }
    return { off: off, layout: cur };
  }
  function varHandle(l, paths) {
    var r = resolve(l, arr(paths)), t = r.layout.t, off = r.off;
    if (r.layout.k !== "v") throw ex("java/lang/IllegalArgumentException", "Path does not select a value layout");
    return {
      __cls: "java/lang/invoke/VarHandle", _w3: true,
      _w3get: function (a) { return rd(a[0], t, num(a[1]) + off); },
      _w3set: function (a) { wr(a[0], t, num(a[1]) + off, a[2]); }
    };
  }
  var layMethods = {
    "byteSize()J": function () { return BigInt(this.size); },
    "byteAlignment()J": function () { return BigInt(this.align); },
    "toString()Ljava/lang/String;": function () { return (this.k === "v" ? this.t : this.k) + (this.name ? "(" + this.name + ")" : "") + "[" + this.size + "]"; }
  };
  var ifaces = ["MemoryLayout", "ValueLayout", "AddressLayout", "GroupLayout", "StructLayout", "UnionLayout", "SequenceLayout", "PaddingLayout",
    "ValueLayout$OfInt", "ValueLayout$OfLong", "ValueLayout$OfDouble", "ValueLayout$OfFloat", "ValueLayout$OfShort", "ValueLayout$OfByte", "ValueLayout$OfBoolean", "ValueLayout$OfChar"];
  ifaces.forEach(function (n) {
    var d = "Ljava/lang/foreign/" + n + ";";
    layMethods["withName(Ljava/lang/String;)" + d] = function (nm) { return clone(this, { name: String(nm) }); };
    layMethods["withByteAlignment(J)" + d] = function (a) { return clone(this, { align: num(a) }); };
    layMethods["withoutName()" + d] = function () { return clone(this, { name: null }); };
    layMethods["byteOffset([Ljava/lang/foreign/MemoryLayout$PathElement;)J"] = function (p) { return BigInt(resolve(this, arr(p)).off); };
    layMethods["varHandle([Ljava/lang/foreign/MemoryLayout$PathElement;)Ljava/lang/invoke/VarHandle;"] = function (p) { return varHandle(this, p); };
  });
  reg(LAY, { superName: "java/lang/Object", interfaces: ifaces.map(function (n) { return F + n; }), methods: layMethods });
  var VL = {
    JAVA_INT: val("I", 4), JAVA_LONG: val("J", 8), JAVA_DOUBLE: val("D", 8), JAVA_FLOAT: val("F", 4), JAVA_SHORT: val("S", 2),
    JAVA_BYTE: val("B", 1), JAVA_BOOLEAN: val("Z", 1), JAVA_CHAR: val("C", 2), ADDRESS: val("A", 4)
  };
  ifaces.forEach(function (n) { reg(F + n, { isInterface: true, interfaces: n === "MemoryLayout" ? [] : [F + "MemoryLayout"], staticFields: n === "ValueLayout" ? VL : undefined }); });
  reg(F + "MemoryLayout", {
    isInterface: true, interfaces: [],
    staticMethods: {
      "structLayout([Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/StructLayout;": function (m) { return group("struct", arr(m)); },
      "unionLayout([Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/UnionLayout;": function (m) { return group("union", arr(m)); },
      "sequenceLayout(JLjava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/SequenceLayout;": function (n, e) { n = num(n); return layout({ k: "seq", elem: e, count: n, size: n * e.size, align: e.align, name: null }); },
      "paddingLayout(J)Ljava/lang/foreign/PaddingLayout;": function (n) { n = num(n); return layout({ k: "pad", size: n, align: 1, name: null }); }
    }
  });
  reg(PATH, { superName: "java/lang/Object", interfaces: [F + "MemoryLayout$PathElement"], methods: {} });
  reg(F + "MemoryLayout$PathElement", {
    isInterface: true, interfaces: [],
    staticMethods: {
      "groupElement(Ljava/lang/String;)Ljava/lang/foreign/MemoryLayout$PathElement;": function (n) { return { __cls: PATH, group: String(n) }; },
      "sequenceElement(J)Ljava/lang/foreign/MemoryLayout$PathElement;": function (i) { return { __cls: PATH, group: null, index: num(i) }; }
    }
  });

  // ---- arenas and allocators ----
  var allocM = {
    "allocate(J)Ljava/lang/foreign/MemorySegment;": function (n) { n = num(n); return this._alloc(n, 1); },
    "allocate(JJ)Ljava/lang/foreign/MemorySegment;": function (n, a) { n = num(n); return this._alloc(n, num(a)); },
    "allocate(Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/MemorySegment;": function (l) { return this._alloc(l.size, l.align); },
    "close()V": function () { }
  };
  reg(ARENA, { superName: "java/lang/Object", interfaces: [F + "Arena", F + "SegmentAllocator", "java/lang/AutoCloseable"], methods: allocM });
  reg(SLA, { superName: "java/lang/Object", interfaces: [F + "SegmentAllocator"], methods: allocM });
  function arena() { return { __cls: ARENA, _alloc: function (n, a) { return nativeSeg(alloc(n, a), n); } }; }
  reg(F + "Arena", { isInterface: true, interfaces: [F + "SegmentAllocator", "java/lang/AutoCloseable"], staticMethods: {
    "ofAuto()Ljava/lang/foreign/Arena;": arena, "ofConfined()Ljava/lang/foreign/Arena;": arena, "ofShared()Ljava/lang/foreign/Arena;": arena,
    "global()Ljava/lang/foreign/Arena;": arena } });
  reg(F + "SegmentAllocator", { isInterface: true, interfaces: [], staticMethods: {
    "slicingAllocator(Ljava/lang/foreign/MemorySegment;)Ljava/lang/foreign/SegmentAllocator;": function (s) {
      var pos = 0;
      return { __cls: SLA, _alloc: function (n, a) {
        var start = s.heap ? pos : Math.ceil((s.base + pos) / a) * a - s.base;
        if (s.heap) start = Math.ceil(pos / a) * a;
        if (start + n > s.size) throw ex("java/lang/IndexOutOfBoundsException", "slicing allocator exhausted");
        pos = start + n; return seg({ heap: s.heap, base: s.base + start, size: n });
      } };
    } } });

  // ---- symbol lookup ----
  reg(LOOKUP, { superName: "java/lang/Object", interfaces: [F + "SymbolLookup"], methods: {
    "find(Ljava/lang/String;)Ljava/util/Optional;": function (name) {
      var n = String(name), f = this._lib.exports[n], sig = this._lib.sigs[n];
      var s = typeof f === "function" && sig ? seg({ heap: null, base: 0, size: 0, _fn: f, _sig: sig, _sym: n }) : null;
      return j.invokeStatic("java/util/Optional", "ofNullable", "(Ljava/lang/Object;)Ljava/util/Optional;", [s]);
    } } });
  reg(F + "SymbolLookup", { isInterface: true, interfaces: [], staticMethods: {
    "libraryLookup(Ljava/nio/file/Path;Ljava/lang/foreign/Arena;)Ljava/lang/foreign/SymbolLookup;": function (path, ar) {
      var bytes = j.invokeStatic("java/nio/file/Files", "readAllBytes", "(Ljava/nio/file/Path;)[B", [path]);
      var u = new Uint8Array(bytes.buffer, bytes.byteOffset, bytes.length).slice();
      var mod;
      try { mod = new WebAssembly.Module(u); } catch (e) {
        throw ex("java/lang/IllegalArgumentException", "Cannot open library: " + j.invokeVirtual(path, "java/lang/Object", "toString", "()Ljava/lang/String;", []) + " (" + e + ")");
      }
      var inst = new WebAssembly.Instance(mod, {});
      var heapBase = inst.exports.__heap_base ? Number(inst.exports.__heap_base.value) : inst.exports.memory.buffer.byteLength;
      var lib = { exports: inst.exports, memory: inst.exports.memory, sigs: wasmSignatures(u), bump: heapBase };
      LIBS.push(lib);
      return { __cls: LOOKUP, _lib: lib };
    } } });

  // ---- linker / downcalls ----
  reg(OPTION, { superName: "java/lang/Object", interfaces: [F + "Linker$Option"], methods: {} });
  reg(F + "Linker$Option", { isInterface: true, interfaces: [], staticMethods: {
    "critical(Z)Ljava/lang/foreign/Linker$Option;": function (h) { return { __cls: OPTION, critical: true, heap: !!h }; } } });
  reg(FD, { superName: "java/lang/Object", interfaces: [F + "FunctionDescriptor"], methods: {
    "toString()Ljava/lang/String;": function () { return "(" + this.args.map(function (l) { return l.t; }).join("") + ")" + (this.ret ? this.ret.t : "V"); } } });
  reg(F + "FunctionDescriptor", { isInterface: true, interfaces: [], staticMethods: {
    "of(Ljava/lang/foreign/MemoryLayout;[Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/FunctionDescriptor;": function (r, a) { return { __cls: FD, ret: r, args: arr(a) }; },
    "ofVoid([Ljava/lang/foreign/MemoryLayout;)Ljava/lang/foreign/FunctionDescriptor;": function (a) { return { __cls: FD, ret: null, args: arr(a) }; } } });

  function downcall(sym, fd, opts, args) {
    if (!sym || !sym._fn) throw ex("java/lang/IllegalArgumentException", "Symbol is NULL or not a function of a loaded library");
    var L = nativeLib(), sig = sym._sig, heapOk = false;
    for (var o = 0; o < opts.length; o++) if (opts[o] && opts[o].heap) heapOk = true;
    if (sig.params.length !== fd.args.length) throw ex("java/lang/IllegalArgumentException", sym._sym + ": descriptor has " + fd.args.length + " parameters, the function " + sig.params.length);
    var mark = L.bump, back = [], w = new Array(args.length);
    try {
      for (var i = 0; i < args.length; i++) {
        var a = args[i], t = fd.args[i].t, pt = sig.params[i];
        if (t === "A") {
          if (a == null) throw ex("java/lang/NullPointerException", null);
          if (a.heap) {
            if (!heapOk) throw ex("java/lang/IllegalArgumentException", "Heap segment not allowed: " + a.heap.__cls);
            var at = alloc(a.size, 16);
            new Uint8Array(L.memory.buffer, at, a.size).set(new Uint8Array(a.heap.buffer, a.heap.byteOffset + a.base, a.size));
            back.push([a, at]); w[i] = at;
          } else w[i] = a.base;
        } else if (t === "J") w[i] = pt === "i64" ? BigInt.asIntN(64, typeof a === "bigint" ? a : BigInt(a)) : num(a) | 0;
        else if (t === "Z") w[i] = a ? 1 : 0;
        else w[i] = pt === "i64" ? BigInt(a | 0) : a;
      }
      var r = sym._fn.apply(null, w);
      for (var k = 0; k < back.length; k++) {
        var hs = back[k][0];
        new Uint8Array(hs.heap.buffer, hs.heap.byteOffset + hs.base, hs.size).set(new Uint8Array(L.memory.buffer, back[k][1], hs.size));
      }
      if (!fd.ret) return;
      var rt = fd.ret.t;
      if (rt === "J") return typeof r === "bigint" ? r : BigInt(r >>> 0);
      if (rt === "F") return Math.fround(r);
      if (rt === "Z") return r ? 1 : 0;
      if (rt === "S") return (r << 16) >> 16;
      if (rt === "A") return nativeSeg(r >>> 0, 0);
      return r;
    } finally {
      L.bump = mark; // the copies of heap arguments live only for the call
    }
  }
  // The handle's type (what invokeExact checks; run s4: "Expected ()Ljava/lang/Object; got (Z)I") is carried in the
  // _mh descriptor form Webcraft already uses, so bindTo drops the bound leading parameters from it as for any handle.
  var CARRIER = { I: "I", J: "J", D: "D", F: "F", S: "S", B: "B", Z: "Z", C: "C", A: "Ljava/lang/foreign/MemorySegment;" };
  function fdType(fd, withSymbol) {
    return "(" + (withSymbol ? CARRIER.A : "") + fd.args.map(function (l) { return CARRIER[l.t]; }).join("") + ")" + (fd.ret ? CARRIER[fd.ret.t] : "V");
  }
  function mh(fn, desc) { return { __cls: "java/lang/invoke/MethodHandle", _jsFn: fn, _boundArgs: [], _descriptor: desc, _mh: { descriptor: desc, referenceKind: 6, owner: "java/lang/Object" } }; }
  reg(LINKER, { superName: "java/lang/Object", interfaces: [F + "Linker"], methods: {
    "downcallHandle(Ljava/lang/foreign/FunctionDescriptor;[Ljava/lang/foreign/Linker$Option;)Ljava/lang/invoke/MethodHandle;": function (fd, opts) {
      var o = arr(opts); return mh(function () { var a = Array.prototype.slice.call(arguments); return downcall(a[0], fd, o, a.slice(1)); }, fdType(fd, true));
    },
    "downcallHandle(Ljava/lang/foreign/MemorySegment;Ljava/lang/foreign/FunctionDescriptor;[Ljava/lang/foreign/Linker$Option;)Ljava/lang/invoke/MethodHandle;": function (s, fd, opts) {
      var o = arr(opts); return mh(function () { return downcall(s, fd, o, Array.prototype.slice.call(arguments)); }, fdType(fd, false));
    } } });
  var THE_LINKER = { __cls: LINKER };
  reg(F + "Linker", { isInterface: true, interfaces: [], staticMethods: { "nativeLinker()Ljava/lang/foreign/Linker;": function () { return THE_LINKER; } } });
  reg("java/lang/invoke/VarHandle", { staticMethods: { "fullFence()V": function () { }, "acquireFence()V": function () { }, "releaseFence()V": function () { }, "loadLoadFence()V": function () { }, "storeStoreFence()V": function () { } } });
  if (typeof console !== "undefined" && console.info) console.info("[W3-FFM] java.lang.foreign (WebAssembly) installed");
})(j);
