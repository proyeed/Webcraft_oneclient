import json,collections,sys
P=json.load(open(sys.argv[1])); nodes={n['id']:n for n in P['nodes']}
t=0; idle=collections.Counter(); allc=collections.Counter()
for s,d in zip(P['samples'],P['timeDeltas']):
    t+=d; sec=int(t/1e6); allc[sec]+=d
    if nodes[s]['callFrame']['functionName'] in ('(idle)','(program)'): idle[sec]+=d
print(' '.join('%d:%d'%(k,100-100*idle[k]//max(1,allc[k])) for k in sorted(allc)))
