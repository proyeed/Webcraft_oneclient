"""List X-audit not-covered rows for W2's mods, grouped by nested jar and class package.
Usage: python auditrows.py [mod] [-v]  (writes logs\\audit-rows.tsv with every row)"""
import json, sys, collections
A = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\X-audit\AUDIT.json'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\logs\audit-rows.tsv'
MODS = ['c2me', 'zmatcomp', 'zfastnoise', 'zfastsurface']
d = json.load(open(A, encoding='utf-8'))
rows = [r for r in d['rows'] if r['mod'] in MODS and r['coverage'] == 'not covered']
args = [a for a in sys.argv[1:] if a != '-v']
if args: rows = [r for r in rows if r['mod'] == args[0]]
with open(OUT, 'w', encoding='utf-8') as f:
    for r in rows:
        f.write('\t'.join([r['mod'], r['nested'].split('/')[-1], r['class'], r['kind'], r['target'], r.get('member', ''), r.get('coverage_detail', '')]) + '\n')
g = collections.Counter()
for r in rows:
    nest = r['nested'].split('/')[-1].replace('-mc26.2-0.4.2-alpha.0.73', '')
    pkg = '/'.join(r['class'].split('/')[:-1])
    g[(r['mod'], nest, pkg)] += 1
for k, n in sorted(g.items()): print(n, *k, sep='\t')
print('total', len(rows))
if '-v' in sys.argv:
    for r in rows: print(r['class'].split('/')[-1], r['kind'], r['target'].split('/')[-1], r.get('member', '')[:70], sep='\t')
