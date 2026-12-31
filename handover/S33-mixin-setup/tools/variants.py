"""S33: write translator variants for the harness into scratch\\:
old.js  = b93-32 lithium translator dump (B32\\src\\b32L), unchanged
new.js  = old + recipe 633 (anchor must match x1)
mutK.js = new with the char-pair check removed (a hit for another pair returns that pair's result)  -> must be caught
mutV.js = new returning the input string on a hit instead of the stored result                    -> must be caught
The lithium and plain dumps differ only outside this anchor; the plain dump gets the same check in build.ps1."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
S = os.path.join(H, 'S33-mixin-setup'); D = os.path.join(S, 'scratch'); os.makedirs(D, exist_ok=True)
src = open(os.path.join(H, 'B32-b93-32-build', 'src', 'b32L', 'jvm_js_translator.js'), encoding='utf-8').read()
rec = json.load(open(os.path.join(S, 'recipes', '633-S33-string-replace-cc-memo.json'), encoding='utf-8'))[0]
assert src.count(rec['anchor']) == 1
new = src.replace(rec['anchor'], rec['replacement'])
K = 'if(void 0!==S33c&&S33c.k===S33k)return S33c.v;'
assert new.count(K) == 1
V = {'old.js': src, 'new.js': new, 'mutK.js': new.replace(K, 'if(void 0!==S33c)return S33c.v;'),
     'mutV.js': new.replace(K, 'if(void 0!==S33c&&S33c.k===S33k)return t;')}
for k, v in V.items():
    open(os.path.join(D, k), 'w', encoding='utf-8', newline='\n').write(v); print(k, len(v))
