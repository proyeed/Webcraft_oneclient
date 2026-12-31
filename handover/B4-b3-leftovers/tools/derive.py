"""Make Java rewrites from decompiled mod sources plus exact text replacements (each must match at least once).
Usage: python derive.py <spec.json> <decompiled src root> <out src root> <package dir>
spec.json: {"<relative class path>": {"header": "// comment lines", "pairs": [[old, new], ...]}, ...}"""
import sys, json, os
spec = json.load(open(sys.argv[1], encoding='utf-8-sig'))
src_root, out_root, pkg = sys.argv[2], sys.argv[3], sys.argv[4]
for rel, s in spec.items():
    src = os.path.join(src_root, pkg, rel.replace('/', os.sep) + '.java')
    out = os.path.join(out_root, pkg, rel.replace('/', os.sep) + '.java')
    t = open(src, encoding='utf-8').read()
    for old, new in s['pairs']:
        if old not in t: sys.exit(rel + ': no match: ' + old[:120])
        t = t.replace(old, new)
    i = t.index('\n@')
    t = t[:i + 1] + s['header'].rstrip('\n') + '\n' + t[i + 1:]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8').write(t)
    print('wrote', out)
