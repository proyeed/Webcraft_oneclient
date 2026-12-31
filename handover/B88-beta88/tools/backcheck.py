"""Apply the beta.70 recipes to beta.54's original member (fuzzy matching) and diff against v29's member.
usage: backcheck.py b54.js v29.js target recipes.json..."""
import sys, os, json, re, difflib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reapply import apply_recipe
src = open(sys.argv[1], encoding='utf-8').read(); v29 = open(sys.argv[2], encoding='utf-8').read(); target = sys.argv[3]
recipes = [r for f in sys.argv[4:] for r in json.load(open(f, encoding='utf-8')) if r['target'] == target]
a = v29.find('const webcraftGpuRelocations=')
if a >= 0:
    b = v29.index('return entry.portedBytes}return bytes}', a) + len('return entry.portedBytes}return bytes}')
    v29 = v29[:a] + '@@BLOCK@@' + v29[b:]
for r in recipes:
    try:
        src, how = apply_recipe(src, r, {'@@PORT_BLOCK@@': '@@BLOCK@@', '@@CACHE_TAG@@': 'TAG'})
        print('ok', r['id'], how[:200])
    except Exception as e:
        print('FAIL', r['id'], e)
tok = lambda s: [t for t in re.findall(r'[^;,{}()]*[;,{}()]?', s) if t]
A, B = tok(src), tok(v29)
sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    n += 1
    print('DIFF', tag, 'mine:', ''.join(A[i1:i2])[:300], '| v29:', ''.join(B[j1:j2])[:300])
print('remaining differences vs v29:', n)
