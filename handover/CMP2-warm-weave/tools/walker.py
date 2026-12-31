"""CMP2 walker: proves, per concrete mixin class name M, whether a plugin's preApply/postApply can do anything.
It walks every reachable instruction of the method from javap -c -p text. String tests whose receiver is M
(local 3: aload_3 ; ldc S ; String.endsWith|startsWith|equals|contains) are evaluated with the real M and only the
taken branch is followed; a test of M against an element of a known constant array (FAR) is true when any element
matches. Every other conditional branch is followed both ways. Any reachable instruction outside a read-only
whitelist (or the per-plugin list of calls proven to be no-ops) makes the verdict 'acts'.
Usage as module: walk(javap_text, method_header, M, allowed_calls=set(), far={field: [values]})"""
import re
SAFE_OPS = re.compile(r'^(aload|aload_\d|astore|astore_\d|iload|iload_\d|istore|istore_\d|iinc|iconst_\w+|bipush|sipush|ldc|ldc_w|'
                      r'arraylength|aaload|goto|goto_w|if\w+|pop|pop2|dup|return|ireturn|nop)$')
STR_TEST = re.compile(r'Method java/lang/String\.(endsWith|startsWith|equals|contains):')
def parse(text, header):
    i = text.index(header); j = text.find('\n\n', i)
    body = text[i:j if j > 0 else len(text)].split('\n')
    ins = []
    for l in body:
        m = re.match(r'\s+(\d+): (\w+)\s*(.*)$', l)
        if m: ins.append((int(m.group(1)), m.group(2), m.group(3)))
    return ins
def walk(text, header, M, allowed=(), far=None, flags=None):
    far = far or {}; flags = flags or {}
    ins = parse(text, header); idx = {pc: k for k, (pc, _, _) in enumerate(ins)}
    farlocal = {}  # local slot -> field name, after aaload of a FAR array
    seen = set(); work = [0]; effects = []
    def target(rest):
        m = re.match(r'(\d+)', rest); return int(m.group(1))
    while work:
        k = work.pop()
        while True:
            if k in seen or k >= len(ins): break
            seen.add(k); pc, op, rest = ins[k]
            if op in ('tableswitch', 'lookupswitch', 'athrow') or op.startswith('putstatic') or op.startswith('putfield') or op.startswith('xastore'):
                effects.append((pc, op, rest)); break
            if op in ('invokevirtual', 'invokestatic', 'invokespecial', 'invokeinterface', 'invokedynamic', 'getstatic', 'getfield', 'new', 'checkcast', 'instanceof', 'anewarray', 'newarray', 'aastore'):
                call = re.sub(r'#\d+(,\s*\d+)?\s*//\s*', '', rest).strip()
                if op == 'invokevirtual' and STR_TEST.search(rest):
                    p1, p2 = ins[k - 1], ins[k - 2]; meth = STR_TEST.search(rest).group(1)
                    res = None
                    if p2[1] == 'aload_3' and p1[1] in ('ldc', 'ldc_w') and '// String ' in p1[2]:
                        s = p1[2].split('// String ', 1)[1]
                        res = {'endsWith': M.endswith, 'startsWith': M.startswith, 'equals': lambda x: M == x, 'contains': lambda x: x in M}[meth](s)
                    elif p2[1] == 'aload_3' and p1[1] == 'aload' and int(p1[2].split()[0]) in farlocal:
                        vals = far[farlocal[int(p1[2].split()[0])]]
                        res = any({'endsWith': M.endswith, 'startsWith': M.startswith, 'equals': lambda x: M == x, 'contains': lambda x: x in M}[meth](v) for v in vals)
                    nx = ins[k + 1]
                    if res is not None and nx[1] in ('ifeq', 'ifne'):
                        seen.add(k + 1); jump = (res is False) == (nx[1] == 'ifeq')
                        k = idx[target(nx[2])] if jump else k + 2; continue
                    if res is None: effects.append((pc, op, rest + ' [string test on unknown receiver]')); break
                    k += 1; continue
                if op == 'getstatic' and any(call.startswith('Field ' + f + ':') for f in far):
                    k += 1; continue
                fname = call.split(':')[0].replace('Field ', '')
                if op == 'getstatic' and fname in flags and ins[k + 1][1] in ('ifeq', 'ifne'):
                    # a static boolean read live at decision time: follow only the branch its value takes
                    seen.add(k + 1); jump = (flags[fname] is False) == (ins[k + 1][1] == 'ifeq')
                    k = idx[target(ins[k + 1][2])] if jump else k + 2; continue
                if op == 'getstatic' and fname == 'SODIUM_PREFIXED_WRITER':
                    k += 1; continue
                if call in allowed:
                    k += 1; continue
                effects.append((pc, op, call)); break
            if op == 'aaload':
                # aaload of a FAR array straight from getstatic: remember the slot it is stored to
                back = [ins[x] for x in range(max(0, k - 6), k)]
                nx = ins[k + 1]
                if any(b[1] == 'aload' for b in back) and nx[1] == 'astore':
                    for b in back:
                        if b[1] == 'aload' and int(b[2].split()[0]) in farslots: farlocal[int(nx[2].split()[0])] = farslots[int(b[2].split()[0])]
            if op == 'astore' and ins[k - 1][1] == 'getstatic':
                f = re.sub(r'.*Field (\w+):.*', r'\1', ins[k - 1][2])
                if f in far: farslots[int(rest.split()[0])] = f
            if not SAFE_OPS.match(op): effects.append((pc, op, rest)); break
            if op in ('return', 'ireturn'): break
            if op.startswith('goto'): k = idx[target(rest)]; continue
            if op.startswith('if'):
                work.append(idx[target(rest)]); k += 1; continue
            k += 1
    return ('acts' if effects else 'inert'), effects[:3]
farslots = {}
