"""S26: replay the b93-30 background compiled-leaf rule (__s3Chk/__s3Targets/__s3NatOk in js_translator.js) over the
real Lucene bytecode and print, for each hot method, the first chain of calls that makes the rule say 'interpret'.
Model: classes in the given jars are translated ('defined'); java/*, javax/*, jdk/*, sun/* are native.
Native virtual/interface targets pass only for java/lang/String (as in __s3Targets: native, not final -> null).
usage: why.py [Class.method(desc) ...]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from cf import load_jars

SC = os.path.join(os.path.dirname(__file__), '..', 'scratch')
JARS = [os.path.join(SC, 'lucene-core-10.5.0.jar'), os.path.join(SC, 'lucene-analysis-common-10.5.0.jar')]
MODE = os.environ.get('S26_MODE', 'base')
if os.environ.get('S26_ALL'):
    import glob
    D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
    JARS = JARS + sorted(glob.glob(os.path.join(D, '*.jar')))
C = load_jars(JARS, nested=bool(os.environ.get('S26_ALL')))
import subprocess
KIND = {}
def kind(o):
    if o not in KIND:
        r = subprocess.run(['java', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Kind.java')], input=o + '\n', capture_output=True, text=True).stdout.split()
        KIND[o] = (r[1], r[2]) if len(r) >= 3 else ('?', '-')
    return KIND[o]
ARG = {"Ljava/lang/String;", "Ljava/lang/Object;", "Ljava/lang/CharSequence;", "Ljava/lang/Integer;", "Ljava/lang/Long;",
       "Ljava/lang/Short;", "Ljava/lang/Byte;", "Ljava/lang/Character;", "Ljava/lang/Boolean;", "Ljava/lang/Float;",
       "Ljava/lang/Double;"}
WAITS = {'java/lang/Object.wait', 'java/lang/Thread.sleep', 'java/util/concurrent/locks/LockSupport.park',
         'java/util/concurrent/locks/LockSupport.parkNanos', 'java/lang/Thread.join', 'java/lang/Thread.yield'}
SUB = {}
for c in C.values():
    for p in ([c.super] if c.super else []) + c.ifaces: SUB.setdefault(p, []).append(c.name)


def native(o): return o.split('/')[0] in ('java', 'javax', 'jdk', 'sun')


def params(desc):
    out = []; i = 1
    while desc[i] != ')':
        j = i
        while desc[j] == '[': j += 1
        if desc[j] == 'L': j = desc.index(';', j)
        out.append(desc[i:j + 1]); i = j + 1
    return out


def lookup(cn, key):
    while cn is not None:
        c = C.get(cn)
        if c is None: return ('native', cn, key) if native(cn) else ('unknown', cn, key)
        if key in c.methods: return ('def', cn, key)
        cn = c.super
    return None


def natok(owner, name, desc):
    if owner + '.' + name in WAITS: return 'waits native ' + owner + '.' + name
    for q in params(desc):
        if q[0] == 'L' and q not in ARG: return 'native arg ' + q + ' in ' + owner + '.' + name + desc
    return None


memo = {}


def fn(t, d, stk, path):
    kind, cn, key = t
    if kind == 'native':
        n = key.split('(')[0]; return natok(cn, n, key[len(n):])
    if kind == 'unknown': return 'unknown class ' + cn
    acc, code = C[cn].methods[key]
    if code is None: return None if acc & 0x400 else 'no code (native method) ' + cn + '.' + key
    return chk(cn, key, d + 1, stk, path)


def targets(owner, key):
    if native(owner):
        if owner == 'java/lang/String': return [('native', owner, key)]
        if MODE != '570' or kind(owner)[0] != 'C': return None
        t = [('native', owner, key)]; q = list(SUB.get(owner, [])); got = set()
        while q:
            s_ = q.pop(0)
            if s_ in got: continue
            got.add(s_); f = lookup(s_, key)
            if f and f not in t: t.append(f)
            q += SUB.get(s_, [])
        return t
    if owner not in C: return None
    q = [owner]; seen = set(); t = []; got = set()
    while q:
        s = q.pop(0)
        if s in got: continue
        got.add(s)
        f = lookup(s, key)
        if f and f not in seen: seen.add(f); t.append(f)
        q += SUB.get(s, [])
    return t


def chk(cn, key, d, stk, path):
    k = (cn, key)
    if k in stk: return None
    if d > 8: return 'depth > 8 at ' + cn + '.' + key
    if d == 0 and k in memo: return memo[k]
    c = C[cn]; code = c.methods[key][1]
    stk.add(k); r = None
    for pc, op, idx in c.insns(code):
        if op == 186:
            e = c.cp[idx]; nt = c.cp[e[2]]; nm = c.utf(nt[1]); ds = c.utf(nt[2])
            if MODE == '570' and nm == 'makeConcatWithConstants' and all(q[0] not in 'L[' or q == 'Ljava/lang/String;' for q in params(ds)):
                continue
            r = 'invokedynamic ' + nm + ds + ' in ' + cn + '.' + key + ' @' + str(pc); break
        if op in (183, 184, 182, 185):
            o, n, ds = c.ref(idx)
            if op in (183, 184):
                if o == 'java/lang/String' and n == '<init>': r = 'new String(...) (strInit) in ' + cn + '.' + key; break
                f = lookup(o, n + ds) if not native(o) else ('native', o, n + ds)
                if f is None: r = 'no target ' + o + '.' + n + ds; break
                e = fn(f, d, stk, path)
                if e: r = cn + '.' + key + ' @' + str(pc) + ' -> ' + e; break
            else:
                T = targets(o, n + ds)
                if T is None: r = cn + '.' + key + ' @' + str(pc) + ' -> virtual on native ' + o + '.' + n + ds; break
                for f in T:
                    e = fn(f, d, stk, path)
                    if e: r = cn + '.' + key + ' @' + str(pc) + ' -> [' + f[1] + '] ' + e; break
                if r: break
    stk.discard(k)
    if d == 0: memo[k] = r
    return r


HOT = sys.argv[1:] or [
    'org/apache/lucene/analysis/standard/StandardTokenizerImpl.getNextToken()I',
    'org/apache/lucene/analysis/standard/StandardTokenizer.incrementToken()Z',
    'org/apache/lucene/util/StringHelper.murmurhash3_x86_32([BIII)I',
    'org/apache/lucene/util/StringHelper.murmurhash3_x86_32(Lorg/apache/lucene/util/BytesRef;I)I',
    'org/apache/lucene/util/BytesRefHash.doHash([BII)I',
    'org/apache/lucene/util/BytesRefHash.add(Lorg/apache/lucene/util/BytesRef;)I',
    'org/apache/lucene/util/UnicodeUtil.UTF16toUTF8(Ljava/lang/CharSequence;II[BI)I',
    'org/apache/lucene/util/UnicodeUtil.UTF16toUTF8([CII[B)I',
    'org/apache/lucene/util/BytesRef.<init>(Ljava/lang/CharSequence;)V',
    'org/apache/lucene/analysis/miscellaneous/WordDelimiterGraphFilter.incrementToken()Z',
    'org/apache/lucene/analysis/core/FlattenGraphFilter.incrementToken()Z',
    'org/apache/lucene/analysis/core/FlattenGraphFilter.releaseBufferedToken()Z',
    'org/apache/lucene/analysis/LowerCaseFilter.incrementToken()Z',
    'org/apache/lucene/analysis/CharacterUtils.toLowerCase([CII)V',
]
for h in HOT:
    cn, rest = h.split('.', 1)
    if cn not in C or rest not in C[cn].methods:
        print('MISSING', h); continue
    r = chk(cn, rest, 0, set(), [])
    print(('COMPILED-OK ' if r is None else 'INTERPRET   ') + h + ('' if r is None else '\n      because ' + r))
