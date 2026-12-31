"""S24: for samples in a window whose stack has frame KEY (name@line:col), print self time by innermost frame below it,
and the most common 6-frame chains below it. usage: under.py PROFILE OFFSET_S KEY t0:t1"""
import sys, json, collections
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2]); KEY = sys.argv[3]; w0, w1 = map(float, sys.argv[4].split(':'))
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(i):
    cf = nodes[i]['callFrame']; return '%s@%d:%d' % (cf['functionName'] or '(anon)', cf['lineNumber'], cf['columnNumber'])
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
selfc = collections.Counter(); chains = collections.Counter(); incl = collections.Counter(); tot = 0
for k, s in enumerate(S):
    if not (w0 <= ts[k] < w1): continue
    c = []; j = s
    while j is not None: c.append(key(j)); j = parent.get(j)
    if KEY not in c: continue
    i = c.index(KEY); below = c[:i]; tot += dur[k]
    selfc[below[0] if below else '(self)'] += dur[k]
    chains[' < '.join(reversed(below[-6:]))] += dur[k]
    for f in set(below): incl[f] += dur[k]
print('under %s %.1f-%.1f: %.0f ms' % (KEY, w0, w1, tot))
print('-- self by innermost frame'); [print('%8.0f  %s' % (v, x)) for x, v in selfc.most_common(25)]
print('-- inclusive below'); [print('%8.0f  %s' % (v, x)) for x, v in incl.most_common(25)]
print('-- top-down chains (first 6 frames below)'); [print('%8.0f  %s' % (v, x)) for x, v in chains.most_common(15)]
