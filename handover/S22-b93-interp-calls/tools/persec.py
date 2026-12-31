import json,collections,sys,re
P=json.load(open(sys.argv[1])); rx=re.compile(sys.argv[2]); nodes={n['id']:n for n in P['nodes']}; par={}
for n in P['nodes']:
    for c in n.get('children',[]): par[c]=n['id']
memo={}
def has(i):
    if i in memo: return memo[i]
    r = bool(rx.search(nodes[i]['callFrame']['functionName'])) or (par.get(i) is not None and has(par[i]))
    memo[i]=r; return r
t=0; c=collections.Counter()
for s,d in zip(P['samples'],P['timeDeltas']):
    t+=d
    if has(s): c[int(t/1e6)]+=d/1000
print(' '.join('%d:%d'%(k,c[k]) for k in sorted(c)))
