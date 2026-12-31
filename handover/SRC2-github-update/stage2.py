# Copies the b93-12..b93-15 source dirs into SRC1's tree (source files only).
import os, shutil, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(H, 'SRC1-b93-11-src', 'tree', 'handover')
DIRS = sys.argv[1:] or ['B93-12-lobby-avatar','NET1-polyplus-connection','LAG1-lobby-lag','B93-13','S11-startup-freezes','B93-14','S13-long-calls','S14-compile-cache','B93-15']
EXT = {'.md','.json','.py','.js','.cjs','.mjs','.java','.ps1','.txt','.tsv'}
SKIPDIR = {'scratch','tmp','cls','lib','build','logs','shots','out','tout','bin','__pycache__','p12','p12L','x12','x12L','p13','p13L','x13L','p14','p14L','x14L','p15','p15L','x15L','p16','p16L','x16','x16L'}
n = 0
for d in DIRS:
    for root, dirs, files in os.walk(os.path.join(H, d)):
        dirs[:] = [x for x in dirs if x not in SKIPDIR]
        rel = os.path.relpath(root, H)
        inwork = os.sep + 'work' in os.sep + rel
        for f in files:
            e = os.path.splitext(f)[1].lower(); p = os.path.join(root, f)
            if e not in EXT or os.path.getsize(p) > 200_000: continue
            if inwork and e != '.txt': continue
            dst = os.path.join(T, rel, f); os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(p, dst); n += 1
            print(os.path.join(rel, f))
src = os.path.join(H, 'B90-beta90', 'tools', 'reapply.py')
shutil.copy2(src, os.path.join(T, 'B90-beta90', 'tools', 'reapply.py')); print('B90-beta90\\tools\\reapply.py')
print('copied', n + 1)
