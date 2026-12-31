"""CMP1: recipe 646 (after 645): entries too big for the shared 32 MB wasm inflater space go to a one-shot wasm memory
sized for that one entry (up to 256 MB), released right after; the translator's u() sends them there.
Writes recipes/646-*.json, scratch/k646.js (kernel with 646), scratch/new646.js (translator 645+646 + test export),
scratch/kmut.js (kernel mutant: output read one byte late)."""
import json, os
C = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile'
k = open(os.path.join(C, 'src', 'b32L', 'all_js_simd_kernels'), 'r', encoding='utf-8').read()
kP = open(os.path.join(C, 'src', 'cmpP_all_js_simd_kernels'), 'r', encoding='utf-8').read() if os.path.exists(os.path.join(C, 'src', 'cmpP_all_js_simd_kernels')) else k
KA = 'i.inflateJs=function(A,I,B,g,Q){var C=o();if(!C)return null;'
KR = ('i.inflateJs=function(A,I,B,g,Q){var C=o();if(!C)return null;'
      'if("number"==typeof Q&&0<Q&&0<=B&&(33488896<B||33554432-(16463+B&-16)<Q)&&(16463+B&-16)+Q<=268435456)return(function(C,A,I,B,g,Q){'
      'var w=16448+B+15&-16,M,X,f;try{M=new WebAssembly.Memory({initial:w+Q+65535>>>16});X=new WebAssembly.Instance(C,{env:{memory:M}}).exports}catch(e){return null}'
      'if(!X||"function"!=typeof X.wasm_inflate)return null;N.__cmp1b||(N.__cmp1b=1,console.info("[CMP1] wasm inflate: an entry too big for the shared 32 MB space ("+Q+" bytes) is inflated in its own wasm memory, released right after"));'
      'new Uint8Array(M.buffer).set(0===I&&B===A.length?A:A.subarray(I,I+B),16448);f=0|X.wasm_inflate(16448,0|B,w,0|Q,0|g,64);'
      'return f<0?null:0==f?new Int8Array(0):new Int8Array(M.buffer.slice(w,w+f))})(C,A,I,B,g,Q);')
assert k.count(KA) == 1 and '__cmp1b' not in k
TA = 'function u(e,t){if(0<t&&e.length<=33488896&&t<=33554432-(16463+e.length&-16)){'
TR = 'function u(e,t){if(0<t&&t<=268435456-(16463+e.length&-16)){'
recipe = [{"id": "CMP1-646a-inflate-big-entry-own-memory", "target": "js_all:js_simd_kernels.js", "anchor": KA, "replacement": KR},
          {"id": "CMP1-646b-inflate-big-entry-route", "target": "jvm:js_translator.js", "anchor": TA, "replacement": TR}]
p = os.path.join(C, 'recipes', '646-CMP1-inflate-big-entry.json')
json.dump(recipe, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False); open(p, 'a', newline='\n').write('\n')
new = open(os.path.join(C, 'scratch', 'new.js'), 'r', encoding='utf-8').read()
assert new.count(TA) == 1
open(os.path.join(C, 'scratch', 'new646.js'), 'w', encoding='utf-8', newline='').write(new.replace(TA, TR, 1))
k646 = k.replace(KA, KR, 1)
open(os.path.join(C, 'scratch', 'k646.js'), 'w', encoding='utf-8', newline='').write(k646)
km = k646.replace('new Int8Array(M.buffer.slice(w,w+f))})(C,A,I,B,g,Q);', 'new Int8Array(M.buffer.slice(w+1,w+f+1))})(C,A,I,B,g,Q);', 1)
assert km != k646
open(os.path.join(C, 'scratch', 'kmut.js'), 'w', encoding='utf-8', newline='').write(km)
print('ok', p)
