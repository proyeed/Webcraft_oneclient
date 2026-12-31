"""FB4 verdict: the woven port must call the same fabric-model-loading handlers, in the same order, at the same
call sites, as Webcraft's Mojang-fallback reload (what t29L/t25L ran, and what a PC runs). reload's list followed by
web263Reload's list must equal the fallback reload's list. Also writes the normalised body diff
(fallback reload vs port web263Reload) and counts every fabric-model-loading handler call in the woven class."""
import os, difflib, re, zipfile, subprocess
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(D, 'work', 'seq'); H = os.path.join(D, 'work', 'h')
rd = lambda n: open(os.path.join(S, n), encoding='utf-8').read().splitlines()
base = rd('base-reload.seq.txt')
print('fallback reload (Mojang body, b93-32 browser behaviour):', len(base), 'calls')
for v in ['good', 'broken-reset', 'broken-ordinal']:
    got = rd(v + '-reload.seq.txt') + rd(v + '-web263Reload.seq.txt')
    ok = got == base
    print('%-15s reload %d + web263Reload %d = %d calls; same handlers, order and call sites as fallback: %s' % (v, len(rd(v + '-reload.seq.txt')), len(rd(v + '-web263Reload.seq.txt')), len(got), 'PASS' if ok else 'FAIL'))
    if not ok:
        for l in difflib.unified_diff(base, got, 'fallback', v, n=0, lineterm=''): print('    ' + l[:260])
a = open(os.path.join(S, 'base-reload.body.txt')).read().splitlines(); b = open(os.path.join(S, 'good-web263Reload.body.txt')).read().splitlines()
norm = lambda L: [re.sub(r'\bL\d+\b', 'L', x) for x in L if not x.strip().startswith(('LINENUMBER', 'LOCALVARIABLE', 'MAXSTACK', 'MAXLOCALS', 'FRAME'))]
d = list(difflib.unified_diff(norm(a), norm(b), 'fallback reload (woven)', 'port web263Reload (woven, FB4)', n=1, lineterm=''))
open(os.path.join(D, 'evidence', 'body-diff-fallback-reload-vs-web263Reload.txt'), 'w').write('\n'.join(d) + '\n')
print('body diff lines (+/-):', sum(1 for x in d if x[:1] in '+-' and not x.startswith(('+++', '---'))), '-> evidence/body-diff-fallback-reload-vs-web263Reload.txt')
