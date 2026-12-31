"""FB4: b93-32 translator + recipe 625 vs FB4 page translator: show every remaining difference (expected: the one
FB4 port entry in the page's source-port table) and confirm the port name and dormant rule."""
import re, json, os, sys, difflib
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(D, '..', 'B32-b93-32-build', 'src')
rec = json.load(open(os.path.join(D, 'recipes', '625-FB4-dormant-web263reload.json'), encoding='utf-8'))[0]
for k in ('L', 'P'):
    old = open(os.path.join(B, 'b32' + k, 'jvm_js_translator.js'), encoding='utf-8').read()
    new = open(os.path.join(D, 'src', 'fb4' + k, 'jvm_js_translator.js'), encoding='utf-8').read()
    old = old.replace(rec['anchor'], rec['replacement'], 1)
    T = re.compile(r'wc-[0-9a-f]{10}'); old = T.sub('wc-TAG', old); new = T.sub('wc-TAG', new)
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False) if len(old) < 10**5 else None
    # cheap diff: common prefix / suffix
    i = 0
    while i < min(len(old), len(new)) and old[i] == new[i]: i += 1
    j = 0
    while j < min(len(old), len(new)) - i and old[-1 - j] == new[-1 - j]: j += 1
    ins_old, ins_new = old[i:len(old) - j], new[i:len(new) - j]
    print('== page', k, ': old+625 len', len(old), 'new len', len(new), '| differing span old', len(ins_old), 'chars, new', len(ins_new), 'chars')
    print('   new span starts:', ins_new[:160].replace('\n', ' '))
    print('   FB4 port name in new:', new.count('ModelManagerMixin hookModels/hookBlockStateModels'), ' in old:', old.count('ModelManagerMixin hookModels/hookBlockStateModels'))
    print('   dormant rule web263Reload:', new.count(rec['replacement']), ' old reload rule left:', new.count(rec['anchor']))
