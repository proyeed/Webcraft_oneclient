"""win.py <log> <t0> <t1> [exclude-regex] : timestamped lines in [t0,t1], continuation lines skipped"""
import sys, re
f, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
ex = re.compile(sys.argv[4]) if len(sys.argv) > 4 else re.compile(r'fakeMethod|oshi|Failed retrieving|SRVTICK')
for line in open(f, encoding='utf-8', errors='replace'):
    m = re.match(r'\s*([\d.]+) (\w+) ', line)
    if not m: continue
    t = float(m.group(1))
    if t0 <= t <= t1 and not ex.search(line): print(line.rstrip()[:330])
