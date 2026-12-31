"""S30: per optimisation of Sa in an --trace-turbo-inlining log, the set of functions inlined into Sa (and refusals).
usage: inlsum.py a.txt [b.txt]  -> per file: each Sa TurboFan compile, inlined callees (count), and diff a vs b of the last compile"""
import re, sys, collections
def parse(p):
    comps = []; cur = None
    for ln in open(p, encoding='utf-8', errors='replace'):
        if 'compiling method' in ln and '<JSFunction Sa ' in ln and 'TURBOFAN' in ln:
            cur = {'hdr': ln.strip()[:160], 'in': collections.Counter(), 'other': collections.Counter()}; comps.append(cur); continue
        if cur is None: continue
        m = re.search(r'Inlining .*?<SharedFunctionInfo ([^>]*)>\} into .*?<SharedFunctionInfo ([^>]*)>', ln)
        if m:
            cur['in'][m.group(1) + ' -> ' + m.group(2)] += 1; continue
        if 'Inlining' in ln or 'inlin' in ln.lower() and ('budget' in ln.lower() or 'not inlin' in ln.lower()):
            cur['other'][re.sub(r'0x[0-9a-f]+', '', ln.strip())[:160]] += 1
        if 'completed compiling' in ln and '<JSFunction Sa ' in ln: cur = None
    return comps
A = parse(sys.argv[1]); B = parse(sys.argv[2]) if len(sys.argv) > 2 else []
for nm, C in (('A', A), ('B', B)):
    print(nm, 'Sa turbofan compiles', len(C))
    for c in C: print('  ', c['hdr'][:120], 'inlined', sum(c['in'].values()), 'other', sum(c['other'].values()))
if A and B:
    a = A[-1]['in']; b = B[-1]['in']
    print('--- only/more in A (last compile)'); [print('  ', k, a[k], b.get(k, 0)) for k in sorted(a) if a[k] > b.get(k, 0)]
    print('--- only/more in B'); [print('  ', k, a.get(k, 0), b[k]) for k in sorted(b) if b[k] > a.get(k, 0)]
    print('--- other A'); [print('  ', k, v) for k, v in A[-1]['other'].most_common(8)]
    print('--- other B'); [print('  ', k, v) for k, v in B[-1]['other'].most_common(8)]
