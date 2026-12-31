"""S30: mean self time per function over two profiles of A and two of B. usage: profsum2.py a1 a2 b1 b2 [N]"""
import sys, importlib.util, os
spec = importlib.util.spec_from_file_location('ps', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'profsum_lib.py'))
import json
def load(p):
    d = json.load(open(p, encoding='utf-8')); nodes = {n['id']: n for n in d['nodes']}; s = {}
    for x, t in zip(d['samples'], d['timeDeltas']):
        cf = nodes[x]['callFrame']; k = (cf['functionName'] or '(anon)') + ' ' + ('tr' if 'tr' in cf['url'].split('\\')[-1].split('/')[-1][:3] or 'translator' in cf['url'] else cf['url'].split('\\')[-1].split('/')[-1])
        s[k] = s.get(k, 0) + t
    return s
def mean(a, b): return {k: (a.get(k, 0) + b.get(k, 0)) / 2 for k in set(a) | set(b)}
A = mean(load(sys.argv[1]), load(sys.argv[2])); B = mean(load(sys.argv[3]), load(sys.argv[4]))
N = int(sys.argv[5]) if len(sys.argv) > 5 else 20
print('total ms A %.0f B %.0f' % (sum(A.values()) / 1000, sum(B.values()) / 1000))
for k in sorted(set(A) | set(B), key=lambda k: -max(A.get(k, 0), B.get(k, 0)))[:N]: print('%8.1f %8.1f  %s' % (A.get(k, 0) / 1000, B.get(k, 0) / 1000, k[:110]))
print('--- biggest B - A')
for k in sorted(set(A) | set(B), key=lambda k: -(B.get(k, 0) - A.get(k, 0)))[:12]: print('%8.1f %8.1f  %+7.1f  %s' % (A.get(k, 0) / 1000, B.get(k, 0) / 1000, (B.get(k, 0) - A.get(k, 0)) / 1000, k[:110]))
