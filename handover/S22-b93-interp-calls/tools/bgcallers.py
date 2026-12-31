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
for w in sys.argv[3:]:
    nm, r = w.split('='); w0, w1 = map(float, r.split(':'))
    tot=0; sa=0; callers=collections.Counter(); per=collections.Counter()
    for k, s in enumerate(S):
        if not (w0 <= ts[k] < w1): continue
        tot+=dur[k]; c=[]; j=s
        while j is not None: c.append(key(j)); j=parent.get(j)
        if any(x.startswith('Sa@4:23314') for x in c): sa+=dur[k]; per[int(ts[k])]+=dur[k]
        for n,x in enumerate(c):
            if x.startswith('q.stepBackgroundThreads@607'):
                callers[' < '.join(c[n+1:n+7])]+=dur[k]; break
    print('== %s window %.0f ms, Sa incl %.0f ms'%(nm,tot,sa))
    for x,v in callers.most_common(12): print('%8.0f %s'%(v,x))
    print('Sa ms per second:', ' '.join('%d:%.0f'%(s_,per[s_]) for s_ in sorted(per)))
