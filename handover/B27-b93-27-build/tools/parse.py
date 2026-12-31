"""S18: read a nocdp chrome_debug.log: [S15] long tasks, [S18] gaps (timer totals across each long task), last [S18q] totals.
usage: parse.py <chrome_debug.log> [min_gap_s=5] [N=60]"""
import sys, re, json
txt = open(sys.argv[1], encoding='utf-8', errors='replace').read()
mg = float(sys.argv[2]) if len(sys.argv) > 2 else 5; N = int(sys.argv[3]) if len(sys.argv) > 3 else 60
msgs = []
for l in txt.splitlines():
    m = re.search(r'CONSOLE[:(]\d+\)?\] "(.*)", source', l)
    if m: msgs.append(m.group(1))
def show(title, d):
    print('==', title)
    rows = sorted(((v[0] if isinstance(v, list) else v, k, v) for k, v in d.items()), key=lambda r: -r[0])
    for ms, k, v in rows[:N]:
        if isinstance(v, list): print('%9.1f ms %9d outer %10d calls  %s' % (v[0], v[1], v[2], k))
        else: print('%9.1f       %s' % (v, k))
for s in msgs:
    if '[S15] long browser task' in s or s.startswith('[S18]') or 'Reloading ResourceManager' in s: print(s[:300])
last = None
for s in msgs:
    m = re.match(r'\[S18gap\] from ([\d.]+) s, ([\d.]+) s: (\{.*\})$', s)
    if m and float(m.group(2)) >= mg: show('gap from %s s, %s s' % (m.group(1), m.group(2)), json.loads(m.group(3)))
    m = re.match(r'\[S18q\] t=([\d.]+) (\{.*\})$', s)
    if m: last = (m.group(1), m.group(2))
if last: show('totals at t=%s s' % last[0], json.loads(last[1]))

