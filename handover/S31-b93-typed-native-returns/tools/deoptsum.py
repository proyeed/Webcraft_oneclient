"""S30: summarise a --trace-deopt/--trace-opt log: per function, deopts (with top reasons) and completed optimisations."""
import re, sys, collections
de = collections.Counter(); op = collections.Counter(); why = collections.defaultdict(collections.Counter)
for ln in open(sys.argv[1], encoding='utf-8', errors='replace'):
    m = re.search(r'<JSFunction (\S+)', ln)
    fn = m.group(1) if m else '?'
    if 'bailout' in ln or 'deoptimizing' in ln.lower() and 'reason' in ln:
        de[fn] += 1
        r = re.search(r'reason: ([^)\]]+)', ln)
        if r: why[fn][r.group(1).strip()] += 1
    elif 'completed optimizing' in ln or 'completed compiling' in ln:
        op[fn] += 1
print('deopts total', sum(de.values()), 'opts total', sum(op.values()))
for fn, n in de.most_common(15):
    print('%5d deopt %5d opt  %s  %s' % (n, op[fn], fn, dict(why[fn].most_common(3))))
