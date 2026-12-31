"""CMP1: write recipe 645 and the harness copies of the translator.
scratch/old.js = b93-32 translator + test-only export line; new.js = old + recipe; mutA/mutB = broken variants."""
import json, os
C = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile'
tr = open(os.path.join(C, 'src', 'b32L', 'jvm_js_translator.js'), 'r', encoding='utf-8').read()
trP = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src\b32P\jvm_js_translator.js', 'r', encoding='utf-8').read()
A = 'function u(e,t){if(0<t&&t<=4194304&&e.length<=4194304){var a=sn&&sn.__mcWebSimd;'
# wasm inflateJs (js_simd_kernels) works in a 32 MB space: input at 16448, output at w=(16463+len)&-16, so an entry fits
# when size <= 33554432 - w. Only entries that fit are sent to it; the rest go to Po as before.
R = ('function u(e,t){if(0<t&&e.length<=33488896&&t<=33554432-(16463+e.length&-16)){var a=sn&&sn.__mcWebSimd;'
     '4194304<(t<e.length?e.length:t)&&!sn.__cmp1i&&(sn.__cmp1i=1,console.info("[CMP1] zip inflate: entries that fit the 32 MB wasm inflater use it (was: only up to 4 MB); larger entries and any wasm failure use the JS inflater as before"));')
for name, t in (('lithium', tr), ('plain', trP)):
    assert t.count(A) == 1, (name, t.count(A))
    assert 'sn.__cmp1i' not in t and '[CMP1]' not in t
recipe = [{"id": "CMP1-645-inflate-wasm-cap", "target": "jvm:js_translator.js", "anchor": A, "replacement": R}]
p = os.path.join(C, 'recipes', '645-CMP1-inflate-wasm-cap.json')
json.dump(recipe, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False); open(p, 'a', newline='\n').write('\n')
EXP_A = 'function Jo(t,a,n){'
assert tr.count(EXP_A) == 1
exp = lambda t: t.replace(EXP_A, 'globalThis.__cmpU=u,globalThis.__cmpPo=Po;' + EXP_A, 1)
old = exp(tr); new = exp(tr.replace(A, R, 1))
# mutant A: wasm result off by one byte (drops the first byte, pads at the end)
mutA = new.replace('return new Uint8Array(n.buffer,n.byteOffset,t)}catch(e){}}return Po(e,t)}',
                   'return (function(x){var y=new Uint8Array(t);y.set(x.subarray(1));return y})(new Uint8Array(n.buffer,n.byteOffset,t))}catch(e){}}return Po(e,t)}', 1)
# mutant B: one bit flipped in the middle of every wasm-inflated entry
mutB = new.replace('if(n&&n.byteLength===t)return new Uint8Array(n.buffer,n.byteOffset,t)}', 'if(n&&n.byteLength===t)return new Uint8Array(n.buffer,n.byteOffset,t).map((v,i)=>i===t>>1?v^1:v)}', 1)
assert mutA != new and mutB != new
for k, v in (('old', old), ('new', new), ('mutA', mutA), ('mutB', mutB)):
    open(os.path.join(C, 'scratch', k + '.js'), 'w', encoding='utf-8', newline='').write(v)
print('ok recipe', p)
