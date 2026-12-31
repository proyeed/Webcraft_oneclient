"""S32: print the pass-1 window ranked with wasm functions named (OUT idx -> IN idx -> class.method).
usage: rank.py PREFIX [N]"""
import sys, json, re
pre = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 60
F = json.load(open(pre + '.funcs.json'))
o2i = {}
for l in open(pre + '.wasmmap.txt'):
    a, b = l.rstrip('\n').split('\t')
    if b: o2i[int(a)] = int(b)
nm = {}
for l in open(pre + '.wasmnames.txt', encoding='utf8'):
    a, b = l.rstrip('\n').split('\t', 1); nm[int(a)] = b
def name(k):
    m = re.match(r'wasm-function\[(\d+)\]', k)
    if not m: return k
    i = int(m.group(1)); return 'wasm[%d] %s' % (i, nm.get(o2i.get(i), '?'))
print('total %.0f ms' % F['total'])
for what in ('self', 'inc'):
    print('\n-- %s' % what)
    for k, v in sorted(F[what].items(), key=lambda x: -x[1])[:N]: print('%8.0f  %s' % (v, name(k)))
