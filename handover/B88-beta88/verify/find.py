import sys
s=open(sys.argv[1],encoding='utf-8').read()
for k in open(sys.argv[2],encoding='utf-8').read().split('\n'):
    if not k: continue
    i=s.find(k); print('###',k,s.count(k)); print(s[max(0,i-int(sys.argv[3])):i+int(sys.argv[4])]); print('----')
