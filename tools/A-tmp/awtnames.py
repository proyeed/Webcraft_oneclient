import re, sys, collections
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
c = collections.Counter(re.findall(r'java/awt/[\w/$]+', t))
for k, v in sorted(c.items()): print(v, k)
