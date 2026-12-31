"""S22: attribute time under the interpreter Sa. usage: sacall.py PROFILE OFFSET_S name=t0:t1 ...
For each sample with Sa on the stack: innermost Sa frame; time = Sa self, or the direct callee of that Sa (inclusive).
Also: the callee's own direct callees (2 levels), and the frames above the outermost Sa (callers)."""
import sys, json, collections
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2])
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(i):
    cf = nodes[i]['callFrame']; return '%s@%d:%d' % (cf['functionName'] or '(anon)', cf['lineNumber'], cf['columnNumber'])
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
memo = {}
def chain(i):
    if i in memo: return memo[i]
    c = []; j = i
    while j is not None: c.append(j); j = parent.get(j)
    memo[i] = c; return c
for w in sys.argv[3:]:
    nm, r = w.split('='); w0, w1 = map(float, r.split(':'))
    tot = 0; saT = 0; selfT = 0; callee = collections.Counter(); callee2 = collections.Counter(); callers = collections.Counter(); inner = collections.Counter()
    for k, s in enumerate(S):
        if not (w0 <= ts[k] < w1): continue
        tot += dur[k]; c = chain(s); ks = [key(i) for i in c]
        idx = [n for n, x in enumerate(ks) if x.startswith('Sa@4:')]
        if not idx: continue
        saT += dur[k]; ii = idx[0]
        if ii == 0: selfT += dur[k]
        else:
            callee[ks[ii - 1]] += dur[k]
            if ii >= 2: callee2[ks[ii - 1] + ' > ' + ks[ii - 2]] += dur[k]
            else: callee2[ks[ii - 1] + ' (self)'] += dur[k]
        o = idx[-1]; callers[' < '.join(ks[o + 1:o + 4])] += dur[k]
    print('===== %s %.1f-%.1f: window %.0f ms, Sa inclusive %.0f ms, Sa self %.0f ms' % (nm, w0, w1, tot, saT, selfT))
    print('-- direct callees of innermost Sa (inclusive)'); [print('%8.0f  %s' % (v, x)) for x, v in callee.most_common(30)]
    print('-- 2 levels'); [print('%8.0f  %s' % (v, x)) for x, v in callee2.most_common(45)]
    print('-- callers of outermost Sa'); [print('%8.0f  %s' % (v, x)) for x, v in callers.most_common(8)]
