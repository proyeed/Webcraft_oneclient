"""List every 'left out' mixin per mod from a Webcraft test log.
Source: the per-mod summary line '[mods] <id>: Mixin ... left out: ... | Mixin ... left out: ...'
(the full list, one line per mod), plus the MOD RECORDS status.
Usage: python leftout.py <log> [out.txt] [mod ids...]"""
import re, sys, json, collections
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
only = set(a.lower() for a in sys.argv[3:])
by = collections.defaultdict(dict)
for l in t.splitlines():
    m = re.match(r'CONSOLE warning \[mods\] ([A-Za-z0-9_\-]+): (Mixin .* left out: .*)', l)
    if not m:
        continue
    mod = m.group(1)
    for part in m.group(2).split(' | Mixin '):
        if not part.startswith('Mixin '):
            part = 'Mixin ' + part
        p = re.match(r'Mixin (\S+?):(\S+)(?: into (\S+))? left out: (.*)', part)
        if p:
            by[mod][p.group(2)] = (p.group(1), p.group(3) or '', p.group(4))
rec = re.search(r'MOD RECORDS (\[.*\])', t)
records = json.loads(rec.group(1)) if rec else []
skip = ('polydium', 'polycompose', 'polyplus', 'oneconfig', 'sodium', 'iris', 'sspb')
out = open(sys.argv[2], 'w', encoding='utf-8') if len(sys.argv) > 2 and sys.argv[2] != '-' else sys.stdout
n = 0
for k in sorted(by, key=str.lower):
    if any(s in k.lower() for s in skip) or (only and k.lower() not in only):
        continue
    out.write('## %s (%d)\n' % (k, len(by[k])))
    for mx, (cfg, tgt, r) in sorted(by[k].items()):
        out.write('- %s | %s | %s | %s\n' % (mx, cfg, tgt, r[:600]))
        n += 1
out.write('TOTAL %d\n' % n)
out.write('RECORDS (not active):\n')
for r in records:
    if r['status'] != 'active' and (not only or r['id'].lower() in only):
        out.write('  %s | %s | %s\n' % (r['id'], r['filename'], r['status']))
