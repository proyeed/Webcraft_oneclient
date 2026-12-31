"""FB1: for each fallback class: browser restored set vs harness restored set; per restored method the Textifier
text of Mojang's body, the port body and the woven result (harness out), plus a unified diff Mojang -> port.
Writes work/diff/<Class>.txt. Labels (L0..) are renumbered per method so the diff shows code, not label noise."""
import os, re, subprocess, zipfile, difflib, json
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = os.path.join(D, 'work'); OUT = os.path.join(W, 'diff'); os.makedirs(OUT, exist_ok=True)
T = os.path.join(D, 'tools')
CP = os.path.join(T, 'cls') + ';' + os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar')
EZ = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\mod-engine\engine-classes.zip')
pat = re.compile(r"Mixins into (\S+) fit Mojang's bodies, not the port's, for (.*?)(?:\"|\s*$)")
browser = {}
for line in open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T29-b93-29-test\logs\t29L.console.log', encoding='utf-8', errors='replace'):
    m = pat.search(line)
    if m: browser.setdefault(m.group(1), set()).update(x.strip() for x in re.split(r', (?=[\w$<])', m.group(2).strip()))
def dump(path, methods):
    r = subprocess.run(['java', '-cp', CP, 'Dump', path] + methods, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out, cur = {}, None
    for l in r.stdout.splitlines():
        if l.startswith('### '): cur = l[4:]; out[cur] = []; continue
        if cur: out[cur].append(l)
    for k, v in out.items():
        lab = {}
        txt = '\n'.join(v)
        for x in re.findall(r'\bL\d+\b', txt):
            lab.setdefault(x, 'L%d' % len(lab))
        out[k] = [re.sub(r'\bL\d+\b', lambda m: lab[m.group(0)], l) for l in v]
    return out
summary = {}
for t in [l.strip() for l in open(os.path.join(T, 'targets.txt')) if l.strip()]:
    s = t.split('/')[-1]
    os.makedirs(os.path.join(W, 'cls'), exist_ok=True)
    po = os.path.join(W, 'cls', s + '-port.class'); of = os.path.join(W, 'cls', s + '-mojang.class')
    open(po, 'wb').write(EZ.read('port/' + t + '.class')); open(of, 'wb').write(EZ.read(t + '.class'))
    hres = None
    txt = open(os.path.join(W, 'h', s + '-client.txt'), encoding='utf-8').read()
    m = re.search(r'restored=\[(.*)\]', txt)
    hres = set(x.split(' ')[0] for x in re.split(r', (?=[\w$<])', m.group(1))) if m else set()
    br = browser.get(t, set())
    methods = sorted(br | hres)
    a, b = dump(of, methods), dump(po, methods)
    c = dump(os.path.join(W, 'h', s + '-client-out.class'), methods)
    with open(os.path.join(OUT, s + '.txt'), 'w', encoding='utf-8') as f:
        f.write('class %s\nbrowser restored: %s\nharness restored: %s\nsame set: %s\n\n' % (t, sorted(br), sorted(hres), br == hres))
        for k in methods:
            f.write('=' * 100 + '\n### %s\n--- diff Mojang -> port (%d vs %d lines)\n' % (k, len(a.get(k, [])), len(b.get(k, []))))
            f.writelines(l + '\n' for l in difflib.unified_diff(a.get(k, []), b.get(k, []), 'mojang', 'port', n=2, lineterm=''))
        for k in methods:
            f.write('=' * 100 + '\n### PORT %s\n' % k); f.writelines(l + '\n' for l in b.get(k, ['(absent)']))
        for k in methods:
            f.write('=' * 100 + '\n### WOVEN (harness out) %s\n' % k); f.writelines(l + '\n' for l in c.get(k, ['(absent)']))
    summary[s] = {'same': br == hres, 'browser_only': sorted(br - hres), 'harness_only': sorted(hres - br),
                  'lines': {k: [len(a.get(k, [])), len(b.get(k, []))] for k in methods}}
json.dump(summary, open(os.path.join(OUT, 'summary.json'), 'w'), indent=1)
for k, v in summary.items(): print(k, v['same'], v['browser_only'], v['harness_only'], v['lines'])
