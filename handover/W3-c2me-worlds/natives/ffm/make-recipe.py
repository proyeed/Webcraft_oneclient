"""Build W3's java.lang.foreign recipe (recipes\\w3-java-lang-foreign.json, D reapply.py format) from
natives\\ffm\\w3-ffm.js and the wasm build of C2ME's natives (natives\\wasm\\c2me-opts-natives-math.wasm).
Checks that each anchor occurs exactly once in beta.70's js_translator.js (read-only copy in webcraft-D\\x-b70)."""
import json, base64
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds')
TR = Path(r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D\x-b70\jvm\js_translator.js')
js = (H / 'natives' / 'ffm' / 'w3-ffm.js').read_text(encoding='utf-8')
wasm = (H / 'natives' / 'wasm' / 'c2me-opts-natives-math.wasm').read_bytes()
js = js.replace('__W3_WASM_B64__', base64.b64encode(wasm).decode())
src = TR.read_text(encoding='utf-8')
A1 = '(j=>{function L(){return T(jc+"BufferUnderflowException")}'
A2 = 'function y(e,t){if(e._arrayType)'
A3 = 'function O(e,t){if(e._arrayType)'
for a in (A1, A2, A3):
    n = src.count(a)
    assert n == 1, (a, n)
recipe = [
    {"id": "W3-java-lang-foreign",
     "_note": "W3 (C2ME natives-math in the browser): java.lang.foreign subset C2ME calls (Arena, MemorySegment, MemoryLayout and its value / struct / union / sequence layouts, PathElement, layout VarHandles, FunctionDescriptor, Linker.nativeLinker().downcallHandle, Linker.Option.critical, SymbolLookup.libraryLookup / find) on the browser's WebAssembly, plus the wasm build of C2ME's own native sources served as the library resource NativeLoader asks for. Source: natives\\ffm\\w3-ffm.js; wasm: natives\\wasm\\build.ps1.",
     "target": "jvm:js_translator.js", "anchor": A1,
     "replacement": '(j=>{' + js + '\n' + A1[len('(j=>{'):]},
    {"id": "W3-java-lang-foreign-varhandle-get",
     "_note": "VarHandles made by MemoryLayout.varHandle (coordinates: MemorySegment, long base offset) read through their own accessor.",
     "target": "jvm:js_translator.js", "anchor": A2,
     "replacement": 'function y(e,t){if(e._w3get)return e._w3get(t);if(e._arrayType)'},
    {"id": "W3-java-lang-foreign-varhandle-set",
     "_note": "VarHandles made by MemoryLayout.varHandle write through their own accessor.",
     "target": "jvm:js_translator.js", "anchor": A3,
     "replacement": 'function O(e,t){if(e._w3set)return e._w3set(t);if(e._arrayType)'},
]
out = H / 'recipes' / 'w3-java-lang-foreign.json'
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(recipe, indent=1), encoding='utf-8')
print('wrote', out, out.stat().st_size, 'bytes; wasm', len(wasm), 'bytes')
