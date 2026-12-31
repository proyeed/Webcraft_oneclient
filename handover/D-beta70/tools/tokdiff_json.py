"""Token diff of minified JS -> JSON hunks with full text and 400 chars of context each side.
usage: tokdiff_json.py a b out.json"""
import sys, re, difflib, json
a = open(sys.argv[1], encoding='utf-8').read(); b = open(sys.argv[2], encoding='utf-8').read()
tok = lambda s: [t for t in re.findall(r'[^;,{}()]*[;,{}()]?', s) if t]
ta, tb = tok(a), tok(b)
sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
pa = [0]
for t in ta: pa.append(pa[-1] + len(t))
out = []
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    out.append(dict(n=len(out) + 1, tag=tag, pos=pa[i1], old=''.join(ta[i1:i2]), new=''.join(tb[j1:j2]),
                    pre=a[max(0, pa[i1] - 400):pa[i1]], post=a[pa[i2]:pa[i2] + 400]))
json.dump(out, open(sys.argv[3], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('hunks', len(out))
