"""CMP1: check a 645+646 page against the 645-only page: only js_simd_kernels (js_all) and js_translator (jvm) differ,
each equal to old + the 646 entry (anchor x1), translator after cache-tag normalisation. usage: pd646.py OLD NEW RECIPE DUMPDIR"""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
A, B = Html(sys.argv[1]), Html(sys.argv[2]); R = json.load(open(sys.argv[3], encoding='utf-8')); dump = sys.argv[4]
TAG = re.compile(rb'wc-[0-9a-f]{10}')
print('chunks whose body differs:', [c for c in sorted(set(A.spans) | set(B.spans)) if c not in A.spans or c not in B.spans or A.body(c) != B.body(c)])
print('inline differ:', [i for i in range(len(A.inline)) if A.inline_body(i) != B.inline_body(i)])
ja, jb, aa, ab = A.jvm_members(), B.jvm_members(), A.js_all_members(), B.js_all_members()
print('jvm differ:', sorted(k for k in ja if ja[k] != jb.get(k)), 'js_all differ:', sorted(k for k in aa if aa[k] != ab.get(k)))
src = {'jvm:js_translator.js': ja['js_translator'].decode('utf-8'), 'js_all:js_simd_kernels.js': aa['js_simd_kernels'].decode('utf-8')}
for e in R:
    c = src[e['target']].count(e['anchor']); assert c == 1, (e['id'], c); src[e['target']] = src[e['target']].replace(e['anchor'], e['replacement'], 1)
t, k = src['jvm:js_translator.js'].encode(), src['js_all:js_simd_kernels.js'].encode()
print('translator old+646b == new after tag normalisation:', TAG.sub(b'wc-T', t) == TAG.sub(b'wc-T', jb['js_translator']), sorted(set(x.decode() for x in TAG.findall(t)) ^ set(x.decode() for x in TAG.findall(jb['js_translator']))))
print('kernels old+646a == new:', k == ab['js_simd_kernels'])
os.makedirs(dump, exist_ok=True)
open(os.path.join(dump, 'jvm_js_translator.js'), 'wb').write(jb['js_translator']); open(os.path.join(dump, 'all_js_simd_kernels.js'), 'wb').write(ab['js_simd_kernels'])
