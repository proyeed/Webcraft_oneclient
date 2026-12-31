"""S30: make tools\\mk600b.py from the copied mk600.py (JS from s30.js.txt, ids S30-600b-*, outputs 600b)."""
import os
T = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(T, 'mk600.py'), encoding='utf-8').read()
R = [("'s29.js.txt'", "os.environ.get('S30_JS', 's30.js.txt')"),
     ("'S29-600a-fns'", "'S30-600b-a-fns'"), ("'S29-600b-bound-root'", "'S30-600b-b-bound-root'"), ("'S29-600c-bound-run'", "'S30-600b-c-bound-run'"),
     ("'600-S29-native-interface-bound.json'", "'600b-S30-native-interface-bound-fast.json'"),
     ("'translator-600' +", "os.environ.get('S30_OUT', 'translator-600b') +"),
     ("'translator-600.js'", "os.environ.get('S30_OUT', 'translator-600b') + '.js'")]
for a, b in R:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
t = t.replace('"""S29: build recipe 600', '"""S30 (copy of S29 mk600.py): build recipe 600b (replaces 600) on b93-31 (src\\\\b31L);\nS29: build recipe 600', 1)
open(os.path.join(T, 'mk600b.py'), 'w', encoding='utf-8').write(t)
print('ok')
