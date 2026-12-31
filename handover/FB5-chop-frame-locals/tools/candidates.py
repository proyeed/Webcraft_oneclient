"""FB1: for each fallback class, the handlers whose method selectors name a restored method (by name)."""
import json, re, sys, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
idx = json.load(open(os.path.join(D, 'work', 'index.json')))
rest = {}
pat = re.compile(r"Mixins into (\S+) fit Mojang's bodies, not the port's, for (.*?)(?:\"|\s*$)")
for line in open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T29-b93-29-test\logs\t29L.console.log', encoding='utf-8', errors='replace'):
    m = pat.search(line)
    if m:
        rest.setdefault(m.group(1), set()).update(x.strip() for x in re.split(r', (?=[\w$<])', m.group(2).strip()))
targets = [l.strip() for l in open(os.path.join(D, 'tools', 'targets.txt')) if l.strip()]
def sname(sel):
    s = sel.split(';')[-1] if sel.startswith('L') and ';' in sel and '(' not in sel.split(';')[0] else sel
    s = re.sub(r'^L[^;]+;', '', s)
    return re.split(r'[(:]', s)[0]
for t in targets:
    names = {r.split('(')[0] for r in rest.get(t, ())}
    print('==', t)
    print('   restored:', sorted(rest.get(t, ())))
    for e in idx:
        if t not in e['targets']: continue
        for h in e['handlers']:
            hit = [s for s in h['method'] if sname(s) in names or (s.startswith('/') )]
            if hit:
                print('   %-28s %-55s %s %s -> %s' % (e['mod'], e['config'] + ':' + e['mixin'], h['ann'].split('/')[-1], h['handler'].split('(')[0], hit))
