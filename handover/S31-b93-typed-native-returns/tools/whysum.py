import json,sys
for l in open(sys.argv[1],encoding='utf-8'):
    if not l.startswith('S29 '): continue
    n,_,j=l[4:].partition(' ')
    try: a=json.loads(j)
    except Exception: continue
    if a[1]: continue
    m=a[0].replace('org/apache/lucene/','')
    w=a[2].replace('org/apache/lucene/','')
    print(n, m[:80], '|', w[:200])
