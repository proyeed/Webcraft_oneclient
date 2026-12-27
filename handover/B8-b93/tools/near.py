"""near.py RECIPE_ID [RECIPE_ID...]: for each failing recipe entry, print its anchor (or regex/bind) and where pieces of it
appear in the beta.93 target script (and in beta.90's, for comparison), with context."""
import sys, json, glob, re, os
N = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93'
X90 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\x90'
TGT = {'jvm:js_translator.js': 'jvm/js_translator.js', 'jvm:js_bridge.js': 'jvm/js_bridge.js', 'js_all:js_modrinth.js': 'js_all/js_modrinth.js',
       'boot:5': 'boot/slot5.bin'}
ents = {}
for f in glob.glob(N + r'\recipes\*.json'):
    j = json.load(open(f, encoding='utf-8-sig'))
    for e in (j if isinstance(j, list) else [j]): ents[e['id']] = (os.path.basename(f), e)
for rid in sys.argv[1:]:
    f, e = ents[rid]
    print('=' * 100); print(rid, 'in', f, '| target', e['target'], '| keys', [k for k in e if k not in ('id', 'target')])
    t93 = open(os.path.join(N, 'x93', TGT[e['target']]), encoding='latin-1').read()
    t90 = open(os.path.join(X90, TGT[e['target']]), encoding='latin-1').read() if os.path.exists(os.path.join(X90, TGT[e['target']])) else ''
    a = e.get('anchor') or e.get('regex') or ''
    print('ANCHOR:', a[:600])
    if e.get('bind'): print('BIND:', json.dumps(e['bind'])[:600])
    if not a: continue
    if e.get('regex'):
        print('  regex in b90:', len(re.findall(a, t90)), ' in b93:', len(re.findall(a, t93))); continue
    print('  exact in b90:', t90.count(a), ' in b93:', t93.count(a))
    # longest pieces of the anchor that still occur once in b93
    best = []
    L = len(a)
    for w in (80, 50, 30, 20):
        for i in range(0, max(1, L - w + 1), max(1, w // 3)):
            p = a[i:i + w]
            c = t93.count(p)
            if c == 1: best.append((i, p))
        if best: break
    for i, p in best[:3]:
        k = t93.find(p)
        print('  piece@%d found once in b93 at %d:' % (i, k)); print('    b93:', t93[max(0, k - i - 60):k - i + L + 120].replace('\n', ' ')[:900])
    if not best: print('  no unique piece found')
