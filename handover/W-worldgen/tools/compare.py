"""Compare two full-pack logs: status counts and per-mod left-out mixins. Usage: python compare.py old.log new.log"""
import re, sys, json, collections
def load(p):
    t = open(p, encoding='utf-8', errors='replace').read()
    i = t.rfind('MOD RECORDS ')
    recs = json.loads(t[i + 12:].split('\n')[0]) if i >= 0 else []
    by = collections.defaultdict(set)
    for l in t.splitlines():
        m = re.match(r'CONSOLE warning \[mods\] ([A-Za-z0-9_\-]+): (Mixin .* left out: .*)', l)
        if m:
            for part in m.group(2).split(' | Mixin '):
                q = re.match(r'(?:Mixin )?(\S+?):(\S+)', part)
                if q: by[m.group(1)].add(q.group(2).rsplit('.', 1)[-1])
    return {r['id']: r['status'] for r in recs}, by
(os_, ob), (ns, nb) = load(sys.argv[1]), load(sys.argv[2])
print('old', collections.Counter(os_.values()))
print('new', collections.Counter(ns.values()))
print('old non-active', sum(1 for v in os_.values() if v != 'active'), 'new non-active', sum(1 for v in ns.values() if v != 'active'))
for mod in sorted(set(ob) | set(nb)):
    gone, new = ob[mod] - nb[mod], nb[mod] - ob[mod]
    print(f'{mod}: {os_.get(mod)} -> {ns.get(mod)} | fixed {sorted(gone)} | still {sorted(ob[mod] & nb[mod])} | new {sorted(new)}')
