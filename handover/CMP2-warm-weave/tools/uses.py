"""CMP2: from a javap -c -p text, take one method and list every use of a local (aload_N) with the next 2 instructions."""
import sys, re
t = open(sys.argv[1], encoding='utf-8').read(); meth = sys.argv[2]; reg = sys.argv[3]
i = t.index(meth); j = t.find('\n\n', i); body = t[i:j].split('\n')
ins = [l.strip() for l in body if re.match(r'\s+\d+: ', l)]
from collections import Counter
pat = Counter()
for k, l in enumerate(ins):
    if re.match(r'\d+: (%s)\b' % reg, l):
        nxt = ' ; '.join(re.sub(r'^\d+:\s+', '', x) for x in ins[k + 1:k + 3])
        nxt = re.sub(r'#\d+(,\s*\d+)?', '#', nxt); nxt = re.sub(r'\s+', ' ', nxt)
        pat[re.sub(r'// String .*? ;', '// String S ;', nxt)] += 1
        print(l.split(':', 1)[0], '|', nxt)
print('---- shapes'); [print(v, k) for k, v in pat.most_common()]
