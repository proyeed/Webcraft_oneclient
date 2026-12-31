"""S29 (copy of S28 cross580.py): check that 600 applies with and without S27's 580 (read only from S27's folder), in both orders, on the
dumped b93-30 + 570 + 590 translator and bridge. Prints the count of every anchor at the moment it is applied."""
import json, os, hashlib
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
src = {'jvm:js_translator.js': open(os.path.join(S, 'src', 's28L', 'jvm_js_translator.js'), encoding='utf-8').read(),
       'jvm:js_bridge.js': open(os.path.join(S, 'src', 's28L', 'jvm_js_bridge.js'), encoding='utf-8').read()}
p580 = os.path.join(S, '..', 'S27-b93-append-charsequence', 'recipes', '580-S27-charsequence-spec.json')
R580 = json.load(open(p580, encoding='utf-8'))
R600 = json.load(open(os.path.join(S, 'recipes', '600-S29-native-interface-bound.json'), encoding='utf-8'))
print('580 snapshot sha256', hashlib.sha256(open(p580, 'rb').read()).hexdigest().upper(), os.path.getsize(p580), 'bytes')


def apply(t, R, name):
    t = dict(t); bad = 0
    for r in R:
        n = t[r['target']].count(r['anchor'])
        if n != 1: bad += 1; print('  ', name, r['id'], 'anchor count', n)
        else: t[r['target']] = t[r['target']].replace(r['anchor'], r['replacement'], 1)
    print(name, 'anchors not x1:', bad, 'of', len(R))
    return t


a = apply(src, R600, '600 alone')
b = apply(apply(src, R580, '580 first'), R600, '600 after 580')
c = apply(apply(src, R600, '600 first'), R580, '580 after 600')
print('same translator either order:', b['jvm:js_translator.js'] == c['jvm:js_translator.js'], ' bridge:', b['jvm:js_bridge.js'] == c['jvm:js_bridge.js'])
