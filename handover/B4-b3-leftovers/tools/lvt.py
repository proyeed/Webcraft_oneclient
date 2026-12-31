"""Print the LocalVariableTable of methods in a Webcraft 26.3 class (port/ version first) or a vanilla jar class.
Usage: python lvt.py <a.b.C> <method-regex> [engine|26.2|26.3] [-c]   (-c also prints the bytecode)"""
import sys, os, re, subprocess, zipfile, tempfile
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
cls = sys.argv[1].replace('.', '/'); flt = sys.argv[2]
src = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != '-c' else 'engine'
code = '-c' in sys.argv
path = None
if src == 'engine':
    for base in ('port/' + cls, cls):
        p = os.path.join(E, base.replace('/', os.sep) + '.class')
        if os.path.exists(p): path = p; print('###', base); break
else:
    jar = rf'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\{src}\minecraft-{src}-client.jar'
    path = os.path.join(tempfile.gettempdir(), 'lvt_' + cls.replace('/', '_').replace('$', '_') + '.class')
    open(path, 'wb').write(zipfile.ZipFile(jar).read(cls + '.class')); print('###', src, cls)
if not path: sys.exit('NOT FOUND')
out = subprocess.run(['javap', '-p', '-c', '-l', path], capture_output=True, text=True, errors='replace').stdout.splitlines()
on = False; inlvt = False
for l in out:
    if l.startswith('  ') and not l.startswith('   ') and ('(' in l or 'static {' in l):
        on = bool(re.search(flt, l)); inlvt = False
        if on: print(l)
        continue
    if not on: continue
    if 'LocalVariableTable' in l: inlvt = True; print(l); continue
    if 'LineNumberTable' in l: inlvt = False; continue
    if inlvt and l.strip(): print(l)
    elif code and re.match(r'\s+\d+: ', l): print(l)
