import os, re, sys
a, b = 'dumpP', 'dumpLref'
for f in sorted(set(os.listdir(a)) | set(os.listdir(b))):
    pa, pb = os.path.join(a, f), os.path.join(b, f)
    if not (os.path.exists(pa) and os.path.exists(pb)): print('only one side:', f); continue
    x, y = open(pa, encoding='utf-8', errors='replace').read(), open(pb, encoding='utf-8', errors='replace').read()
    nx, ny = re.sub(r'L1-dry-[0-9a-f]{10}', 'TAG', x), re.sub(r'L1-dry-[0-9a-f]{10}', 'TAG', y)
    if nx == ny: print('same', f, len(x), '(cache tag aside)' if x != y else ''); continue
    i = next(k for k in range(min(len(nx), len(ny))) if nx[k] != ny[k])
    print('DIFF', f, len(nx), len(ny), 'first at', i); print('  P:', nx[i-150:i+250]); print('  L:', ny[i-150:i+250])
