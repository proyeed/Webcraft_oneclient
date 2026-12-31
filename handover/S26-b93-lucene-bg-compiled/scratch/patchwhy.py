p='tools/why.py'; s=open(p,encoding='utf-8').read()
a="""C = load_jars(JARS)"""
assert s.count(a)==1
s=s.replace(a,"""MODE = os.environ.get('S26_MODE', 'base')
if os.environ.get('S26_ALL'):
    import glob
    D = r'C:\\Users\\JJ\\Desktop\\OneClient_Decompile\\input_mods'
    JARS = JARS + sorted(glob.glob(os.path.join(D, '*.jar')))
C = load_jars(JARS, nested=bool(os.environ.get('S26_ALL')))
import subprocess
KIND = {}
def kind(o):
    if o not in KIND:
        r = subprocess.run(['java', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Kind.java')], input=o + '\\n', capture_output=True, text=True).stdout.split()
        KIND[o] = (r[1], r[2]) if len(r) >= 3 else ('?', '-')
    return KIND[o]""")
a="""        if op == 186: r = 'invokedynamic in ' + cn + '.' + key + ' @' + str(pc); break"""
assert s.count(a)==1
s=s.replace(a,"""        if op == 186:
            e = c.cp[idx]; nt = c.cp[e[2]]; nm = c.utf(nt[1]); ds = c.utf(nt[2])
            if MODE == '570' and nm == 'makeConcatWithConstants' and all(q[0] not in 'L[' or q == 'Ljava/lang/String;' for q in params(ds)):
                continue
            r = 'invokedynamic ' + nm + ds + ' in ' + cn + '.' + key + ' @' + str(pc); break""")
a="""    if native(owner): return [('native', owner, key)] if owner == 'java/lang/String' else None"""
assert s.count(a)==1
s=s.replace(a,"""    if native(owner):
        if owner == 'java/lang/String': return [('native', owner, key)]
        if MODE != '570' or kind(owner)[0] != 'C': return None
        t = [('native', owner, key)]; q = list(SUB.get(owner, [])); got = set()
        while q:
            s_ = q.pop(0)
            if s_ in got: continue
            got.add(s_); f = lookup(s_, key)
            if f and f not in t: t.append(f)
            q += SUB.get(s_, [])
        return t""")
open(p,'w',encoding='utf-8').write(s)
p='tools/cf.py'; s=open(p,encoding='utf-8').read()
a="""def load_jars(paths):
    C = {}
    for jp in paths:
        z = zipfile.ZipFile(jp)
        for n in z.namelist():"""
assert s.count(a)==1
s=s.replace(a,"""def load_jars(paths, nested=False):
    import io
    C = {}
    zs = [zipfile.ZipFile(jp) for jp in paths]
    k = 0
    while k < len(zs):
        z = zs[k]; k += 1
        names = z.namelist()
        if nested:
            for n in names:
                if n.endswith('.jar'):
                    try: zs.append(zipfile.ZipFile(io.BytesIO(z.read(n))))
                    except Exception: pass
        for n in names:""")
open(p,'w',encoding='utf-8').write(s)
print('patched')
