"""List engine classes that differ between beta.54 (webcraft-B\\engine-classes) and beta.70 (webcraft-W\\engine-classes-v30),
for the classes the W entries target or call. Usage: python v54v30diff.py [prefix ...]"""
import os, sys, hashlib
A = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
B = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30'
def files(root):
    out = {}
    for r, d, f in os.walk(root):
        for x in f:
            if x.endswith('.class'):
                p = os.path.join(r, x); out[os.path.relpath(p, root).replace(os.sep, '/')] = p
    return out
fa, fb = files(A), files(B)
pre = sys.argv[1:] or ['']
h = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
only_a = sorted(k for k in fa if k not in fb and any(k.startswith(x) or k.startswith('port/' + x) for x in pre))
only_b = sorted(k for k in fb if k not in fa and any(k.startswith(x) or k.startswith('port/' + x) for x in pre))
changed = sorted(k for k in fa if k in fb and any(k.startswith(x) or k.startswith('port/' + x) for x in pre) and h(fa[k]) != h(fb[k]))
print('classes', len(fa), len(fb), '| only beta.54', len(only_a), '| only beta.70', len(only_b), '| changed', len(changed))
for k in only_a[:40]: print('  -', k)
for k in only_b[:40]: print('  +', k)
for k in changed[:200]: print('  ~', k)
