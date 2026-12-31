"""RULE1 check: evaluates the woven ParticleGroup (harness output work/h-<scen>/ParticleGroup-client-out.class) the way the JVM runs it.
A small stack interpreter walks javap -c of <clinit>, <init> and add() for lowmem = false/true. Each merged mod handler is evaluated
from its own woven bytecode: a handler whose body reads PcConfigImpl.getMaxParticlesPerSheet returns cfg (particle_core's setting);
any other int/float handler body is interpreted (polytone's is `x * 50`). Prints, per mode: queue capacity passed to
ArrayDeque.<init>, add() cap (first if_icmplt bound), reservoir start/size, and which polytone handlers are merged and called.
usage: check_rule1.py <scen> [--expect pc|rule1]   (exit 1 when the expectation fails)
  --expect pc:    capacity == cfg in every mode, cap 16384 / start 12288 / band 4096 in normal mode, polytone merged with 0 call sites
  --expect rule1: same as pc, plus low-memory mode capacity == cfg too (cap/reservoir in low mode = the port's 1024/768/256)."""
import re, subprocess, sys, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
scen = sys.argv[1]; expect = sys.argv[sys.argv.index('--expect') + 1] if '--expect' in sys.argv else None
f = os.path.join(D, 'work', 'h-' + scen, 'ParticleGroup-client-out.class')
txt = subprocess.run(['javap', '-c', '-p', '-constants', f], capture_output=True, text=True).stdout
blocks = {}
for b in re.split(r'\n(?=  \S)', txt):
    head = b.strip().split('\n')[0]
    m = re.search(r'([\w$<>]+)\(', head) or (re.match(r'static \{\};', head) and re.match(r'(static)', head))
    if m: blocks['<clinit>' if head.startswith('static {}') else m.group(1)] = b
INS = re.compile(r'^\s+(\d+): (\w+)\s*(.*)$')
def code(name):
    out = []
    for l in blocks[name].split('\n'):
        m = INS.match(l)
        if m: out.append((int(m.group(1)), m.group(2), m.group(3)))
    return out

def run(name, args, statics, cfg, trace):
    ins = code(name); pos = {o: i for i, (o, _, _) in enumerate(ins)}
    st = []; loc = dict(enumerate(args)); i = 0
    while i < len(ins):
        off, op, arg = ins[i]; i += 1
        def jump():
            nonlocal i; i = pos[int(arg.split()[0])]
        if op in ('sipush', 'bipush'): st.append(int(arg.split()[0]))
        elif op.startswith('iconst_'): st.append(-1 if op.endswith('m1') else int(op[-1]))
        elif op in ('ldc', 'ldc_w'): v = arg.split('//')[-1].strip().split()[-1]; st.append(float(v.rstrip('f')) if v.endswith('f') else v)
        elif op in ('aload_0', 'aload_1', 'aload', 'iload', 'iload_1', 'iload_2', 'iload_3', 'fload_1', 'fload_3', 'fload'):
            k = int(op[-1]) if op[-1].isdigit() else int(arg.split()[0]); st.append(loc.get(k))
        elif op.startswith(('istore', 'fstore', 'astore')):
            k = int(op[-1]) if op[-1].isdigit() else int(arg.split()[0]); loc[k] = st.pop()
        elif op == 'getstatic':
            fld = arg.split('Field ')[-1].split(':')[0]
            st.append(statics.get(fld, ('?', fld)))
        elif op == 'putstatic': statics[arg.split('Field ')[-1].split(':')[0]] = st.pop()
        elif op == 'invokestatic' and 'Boolean.getBoolean' in arg: v = st.pop(); st.append(1 if statics['__lowmem'] and v == 'web263.lowmemCull' else 0)  # WebMain sets web263.lowmemCull; nothing sets minecraft.lowmem
        elif op == 'ifeq': (jump() if st.pop() == 0 else None)
        elif op == 'ifne': (jump() if st.pop() != 0 else None)
        elif op == 'goto': jump()
        elif op in ('imul', 'fmul'): b, a = st.pop(), st.pop(); st.append(a * b)
        elif op == 'isub': b, a = st.pop(), st.pop(); st.append(a - b)
        elif op in ('i2f',): st.append(float(st.pop()))
        elif op in ('fdiv',): b, a = st.pop(), st.pop(); trace['band'] = b; return None  # band known; the rest is the random draw
        elif op == 'aconst_null': st.append(None)
        elif op == 'invokevirtual' and ':(Lnet/minecraft/client/particle/Particle;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable;)V' in arg:
            st.pop(); st.pop(); st.pop(); trace.setdefault('calls', []).append(arg.split('Method ')[-1].split(':')[0])  # polydium flagModded @Inject HEAD
        elif op == 'invokeinterface' and 'Queue.add' in arg: return 'added'
        elif op in ('ireturn', 'freturn', 'areturn'): return st.pop()
        elif op == 'return': return None
        elif op in ('new',): st.append(('new', arg))
        elif op == 'dup': st.append(st[-1])
        elif op == 'invokespecial' and 'ArrayDeque."<init>":(I)V' in arg: trace['capacity'] = st.pop(); st.pop(); st.pop(); st.append('deque')
        elif op == 'invokespecial': st.pop()
        elif op == 'putfield': st.pop(); st.pop()
        elif op == 'getfield': st.pop(); st.append(('field', arg))
        elif op == 'invokevirtual' and re.search(r'Method (constant|modify|handler)\$\w+\$(\w+)\$(\w+):\((I|F)\)(I|F)', arg):
            hm = re.search(r'Method ((constant|modify|handler)\$\w+\$(\w+)\$(\w+)):', arg)
            v = st.pop(); st.pop()
            trace.setdefault('calls', []).append(hm.group(3) + '.' + hm.group(4))
            if 'PcConfigImpl.getMaxParticlesPerSheet' in blocks[hm.group(1)]: st.append(cfg)
            else: st.append(run(hm.group(1), [None, v], statics, cfg, {}))
        elif op == 'if_icmplt':
            b, a = st.pop(), st.pop(); trace.setdefault('bounds', []).append(b)
            if a < b: jump()
        elif op == 'invokeinterface' and 'Queue.size' in arg: st.pop(); st.append(trace['size'])
        else: raise SystemExit('unmodelled %s %s in %s' % (op, arg, name))
    return None

polymerged = sorted(re.findall(r'private \w+ ((?:constant|modify|handler)\$\w+\$polytone\$\w+)\(', txt))
polycalls = re.findall(r'invokevirtual.*Method ((?:constant|modify|handler)\$\w+\$polytone\$\w+)', txt)
ok = True
print('==', scen, '| polytone handlers merged:', [p.split('$')[-1] for p in polymerged], '| polytone call sites:', len(polycalls))
for cfg in (16384, 2000):
    for low in (False, True):
        statics = {'__lowmem': low}
        if '<clinit>' in blocks: run('<clinit>', [], statics, cfg, {})
        t = {}; run('ParticleGroup', [None, None], statics, cfg, t)
        a1 = {'size': 0}; run('add', [None, None], statics, cfg, a1)            # below the reservoir: shows the cap and start
        cap, start = (a1['bounds'] + [None, None])[:2]
        a2 = {'size': start}; run('add', [None, None], statics, cfg, a2) if isinstance(start, int) else None
        band = a2.get('band')
        line = 'cfg=%-5d lowmem=%-5s capacity=%-7s cap=%-7s reservoir_start=%-7s band=%-8s particle_core calls=%d polytone calls=%d' % (
            cfg, low, t['capacity'], cap, start, band, sum(c.startswith('particle_core') for c in t.get('calls', [])),
            sum(c.startswith('polytone') for c in t.get('calls', []) + a1.get('calls', []) + a2.get('calls', [])))
        good = True
        if expect in ('pc', 'rule1'):
            good = t['capacity'] == cfg and len(polycalls) == 0 and len(polymerged) >= 1 and (low or (cap, start, band) == (16384, 12288, 4096.0))
            if expect == 'pc' and low: good = good  # Mojang bytes have no low-memory branch: same values
        ok &= good
        print('  ', 'ok  ' if good else 'FAIL', line)
print('RESULT', scen, 'expect', expect, 'PASS' if ok else 'FAIL')
sys.exit(0 if ok or not expect else 1)
