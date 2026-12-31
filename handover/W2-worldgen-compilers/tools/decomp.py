"""Decompile v30 engine classes (port/ copy first) with Vineflower into %TEMP%-style scratch dir w263\\v30.
Usage: python decomp.py net/minecraft/.../Class [...]   (prints the output path of each .java)"""
import os, sys, shutil, subprocess, tempfile
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30'
VF = r'C:\Users\JJ\eaglercraft-26.2-patcher\inputs\vineflower-1.12.0.jar'
OUT = os.path.join(os.environ.get('TEMP', '.'), 'w263', 'v30')
tmp = tempfile.mkdtemp()
for cls in sys.argv[1:]:
    for base in ('port/' + cls, cls):
        p = os.path.join(E, base.replace('/', os.sep) + '.class')
        if os.path.exists(p): break
    else:
        print('NOT FOUND', cls); continue
    d = os.path.join(tmp, os.path.dirname(cls)); os.makedirs(d, exist_ok=True)
    shutil.copy(p, os.path.join(tmp, cls + '.class'))
    pre = os.path.join(E, os.path.dirname(base).replace('/', os.sep))
    stem = os.path.basename(cls)
    for f in os.listdir(pre):  # inner classes
        if f.startswith(stem + '$'): shutil.copy(os.path.join(pre, f), d)
os.makedirs(OUT, exist_ok=True)
subprocess.run(['java', '-jar', VF, '-log=WARN', tmp, OUT], check=True)
for cls in sys.argv[1:]: print(os.path.join(OUT, cls.replace('/', os.sep) + '.java'))

