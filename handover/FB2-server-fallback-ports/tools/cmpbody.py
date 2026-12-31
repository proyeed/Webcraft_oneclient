"""FB2: compare one method's code in two class files (labels renumbered, line numbers, LVT signatures and LVT order ignored).
usage: cmpbody.py <a.class> <b.class> <method> [--diff]"""
import difflib, os, re, subprocess, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CP = os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar') + ';' + os.path.join(D, 'tools', 'cls')
def body(p, m):
    out = subprocess.run(['java', '-cp', CP, 'Dump', p, m], capture_output=True, text=True).stdout.splitlines()
    lab = {}
    for x in re.findall(r'\bL\d+\b', '\n'.join(out)): lab.setdefault(x, 'L%d' % len(lab))
    code, lvt = [], []
    for l in out:
        if '// signature' in l or '// declaration' in l: continue
        l = re.sub(r'\bL\d+\b', lambda g: lab[g.group(0)], l)
        (lvt if 'LOCALVARIABLE' in l else code).append(l)
    return code + sorted(lvt)
a, b = body(sys.argv[1], sys.argv[3]), body(sys.argv[2], sys.argv[3])
d = [l for l in difflib.unified_diff(a, b, 'a', 'b', n=1, lineterm='')]
print('%s: %d vs %d lines, identical=%s' % (sys.argv[3], len(a), len(b), a == b))
if '--diff' in sys.argv: print('\n'.join(d[:200]))
