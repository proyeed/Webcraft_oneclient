"""javap a 26.3 class from Webcraft's engine-classes (port/ copy first, as that is the one Webcraft runs).
Usage: python jp.py [-c] [-m name] net/minecraft/...Class [...]
  -c   show bytecode; -m NAME  only members whose line contains NAME (with -c, only that method's code)"""
import os, sys, subprocess, tempfile, shutil
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30'
args = sys.argv[1:]
code = '-c' in args
filt = None
if '-m' in args:
    i = args.index('-m'); filt = args[i + 1]; del args[i:i + 2]
args = [a for a in args if a != '-c']
tmp = tempfile.mkdtemp()
for cls in args:
    cls = cls.replace('.', '/')
    for base in ('port/' + cls, cls):
        p = os.path.join(E, base.replace('/', os.sep) + '.class')
        if os.path.exists(p): break
    else:
        print('NOT FOUND', cls); continue
    q = os.path.join(tmp, 'x.class'); shutil.copy(p, q)
    out = subprocess.run(['javap', '-p'] + (['-c'] if code else []) + [q], capture_output=True, text=True, errors='replace').stdout
    print('=====', base)
    if not filt: print(out); continue
    keep = False
    for line in out.splitlines():
        if line.startswith('  ') and not line.startswith('    '):
            keep = filt in line
        if keep or (not code and filt in line): print(line)
