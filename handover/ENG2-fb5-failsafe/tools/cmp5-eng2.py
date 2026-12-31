"""FB5: compare two harness tags class by class: [result] line (restored set, failures), [FAILED] lines, culprits, and the
woven class method by method (Textifier text, labels renumbered). usage: cmp5.py <tagA> <tagB> [--methods]"""
import glob, os, re, subprocess, sys, hashlib
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB5-chop-frame-locals'   # ENG2: FB5's Dump class
CP = os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar') + ';' + os.path.join(D, 'tools', 'cls')
NOCUL = '--no-culprits' in sys.argv   # ENG2: an engine-class run prints no [FB1 culprit] lines
sys.argv = [x for x in sys.argv if x != '--no-culprits']
a, b = sys.argv[1], sys.argv[2]
HA, HB = a, b   # ENG2: full paths to two tag folders
def facts(txt):
    t = open(txt, encoding='utf-8', errors='replace').read()
    res = re.search(r'^\[result\].*$', t, re.M)
    return (res.group(0) if res else 'NO RESULT'), sorted(set(re.findall(r'^\[FB1 culprit\] \S+ <- (\S+)', t, re.M))), sorted(set(re.findall(r'^\[FAILED\] target=\S+ mixin=(\S+)', t, re.M)))
def bodies(p):
    if not os.path.exists(p): return {}
    out = subprocess.run(['java', '-cp', CP, 'Dump', p, '*'], capture_output=True, text=True).stdout.split()
    names = [x for x in out if '(' in x]
    r = subprocess.run(['java', '-cp', CP, 'Dump', p] + names, capture_output=True, text=True).stdout
    res, cur = {}, None
    for l in r.splitlines():
        if l.startswith('### '): cur = l[4:]; res[cur] = []; continue
        if cur: res[cur].append(l)
    for k, v in res.items():
        lab = {}
        txt = '\n'.join(v)
        for x in re.findall(r'\bL\d+\b', txt): lab.setdefault(x, 'L%d' % len(lab))
        res[k] = hashlib.sha1(re.sub(r'\bL\d+\b', lambda m: lab[m.group(0)], txt).encode()).hexdigest()
    return res
diff = 0
for txt in sorted(glob.glob(os.path.join(HA, '*.txt'))):
    base = os.path.basename(txt)[:-4]
    tb = os.path.join(HB, base + '.txt')
    if not os.path.exists(tb): print('only in', a, base); continue
    fa, fb = facts(txt), facts(tb)
    if NOCUL: fa, fb = (fa[0], [], fa[2]), (fb[0], [], fb[2])
    oa, ob = os.path.join(HA, base + '-out.class'), os.path.join(HB, base + '-out.class')
    same_bytes = os.path.exists(oa) and os.path.exists(ob) and open(oa, 'rb').read() == open(ob, 'rb').read()
    if fa == fb and same_bytes: continue
    ba, bb = bodies(oa), bodies(ob)
    dm = sorted(k for k in set(ba) | set(bb) if ba.get(k) != bb.get(k))
    if fa == fb and not dm: continue
    diff += 1
    print('==', base)
    if fa[0] != fb[0]: print('  %s: %s\n  %s: %s' % (a, fa[0][:400], b, fb[0][:400]))
    if fa[1] != fb[1]: print('  culprits %s: %s\n  culprits %s: %s' % (a, fa[1], b, fb[1]))
    if fa[2] != fb[2]: print('  failed %s: %s\n  failed %s: %s' % (a, fa[2], b, fb[2]))
    for m in dm: print('  method differs:', m[:200])
print('classes/sides that differ:', diff)
