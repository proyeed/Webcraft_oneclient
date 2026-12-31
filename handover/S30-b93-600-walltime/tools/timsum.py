"""S30: summarise logs\\tim-<tag>.txt: per translator ms list, median, min, max, mean; ops, outBytes; sha256 of outputs."""
import json, sys, re, statistics as st, hashlib, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
p = os.path.join(S, 'logs', 'tim-%s.txt' % sys.argv[1])
by = {}
for ln in open(p, encoding='utf-8', errors='replace'):
    m = re.match(r'R(\d+) T(\d+) (\S+) :: (\{.*\})', ln.strip())
    if not m: continue
    d = json.loads(m.group(4)); k = (int(m.group(2)), m.group(3))
    by.setdefault(k, []).append(d)
base = None
for k in sorted(by):
    L = by[k]; ms = [d['ms'] for d in L]
    med = st.median(ms)
    if base is None: base = med
    f = os.path.join(S, 'scratch', 'tim-%s-%d.txt' % (sys.argv[1], k[0]))
    h = hashlib.sha256(open(f, 'rb').read()).hexdigest()[:16] if os.path.exists(f) else '-'
    print('T%d %-34s n=%d ms=%s median=%d min=%d max=%d mean=%.0f (%+.1f%% vs T0 median) ops=%s yields=%s out=%s sha=%s' % (
        k[0], os.path.basename(k[1]), len(ms), ms, med, min(ms), max(ms), st.mean(ms), 100 * (med - base) / base,
        sorted(set(d['opsReturned'] for d in L)), sorted(set(d['yieldSleeps'] for d in L)), sorted(set(d['outBytes'] for d in L)), h))
