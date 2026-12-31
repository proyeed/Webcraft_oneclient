"""Batch member lookup in Webcraft's 26.3 classes. Usage: python q.py Class:regex [Class:regex ...]
Prints matching member declarations (name + descriptor) of the port/ version (or vanilla)."""
import sys, os, re, subprocess
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
for arg in sys.argv[1:]:
    cls, _, flt = arg.partition(':')
    name = cls.replace('.', '/')
    for base in ('port/' + name, name):
        p = os.path.join(E, base.replace('/', os.sep) + '.class')
        if os.path.exists(p):
            out = subprocess.run(['javap', '-p', '-s', p], capture_output=True, text=True, errors='replace').stdout.splitlines()
            print('###', base)
            for i, l in enumerate(out):
                if l.startswith('  ') and not l.strip().startswith('descriptor') and re.search(flt or '.', l):
                    d = out[i + 1].strip() if i + 1 < len(out) else ''
                    print('   ', l.strip(), '|', d)
            break
    else:
        print('### NOT FOUND', name)
