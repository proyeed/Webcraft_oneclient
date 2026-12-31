"""Count anchors of a recipes file in a JS file and show context. Usage: python anchors.py <js> <recipes.json> [context]"""
import sys, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\tools')
import reapply
s = open(sys.argv[1], encoding='utf-8').read()
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
for r in json.load(open(sys.argv[2], encoding='utf-8')):
    a = r.get('anchor')
    if a is None: print(r['id'], 'regex'); continue
    n = s.count(a)
    rx, _ = reapply.fuzzy_regex(a)
    f = len(list(rx.finditer(s)))
    print(r['id'], 'exact', n, 'fuzzy', f)
    if ctx and n:
        i = s.find(a); print('   ', s[max(0, i - ctx):i + len(a) + ctx])
