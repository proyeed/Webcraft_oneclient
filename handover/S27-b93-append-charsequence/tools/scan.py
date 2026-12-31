"""S27: scan the 140 mod jars (and their nested META-INF jars) for call sites of the CharSequence paths 580 changes, and for
classes that implement java/lang/CharSequence. Read only. Uses S26's class-file reader (cf.py).
A site matters only when the object passed at run time is a defined (mod/library) CharSequence: Strings are unchanged.
'likely wrong text' = the mod has such call sites AND its own jar (or a jar nested in it) defines CharSequence classes."""
import sys, os, glob, io, zipfile, json, collections
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S26-b93-lucene-bg-compiled\tools')
from cf import CF
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
CS = 'Ljava/lang/CharSequence;'

def target(o, n, d):
    if o in ('java/lang/StringBuilder', 'java/lang/StringBuffer', 'java/lang/AbstractStringBuilder'):
        if n in ('append', 'insert', '<init>') and CS in d: return o.split('/')[-1] + '.' + n + d.split(')')[0] + ')'
    if o == 'java/lang/String' and n in ('contentEquals', 'contains', 'join') and CS in d: return 'String.' + n + d.split(')')[0] + ')'
    if o == 'java/lang/CharSequence' and n in ('isEmpty', 'chars', 'codePoints', 'compare'): return 'CharSequence.' + n
    if o == 'java/lang/Character' and n.startswith(('codePoint', 'offsetByCodePoints')) and CS in d: return 'Character.' + n + '(CS..)'
    if o == 'java/util/regex/Pattern' and n in ('matcher', 'split', 'splitAsStream', 'matches', 'splitWithDelimiters') and CS in d: return 'Pattern.' + n
    if o == 'java/util/regex/Matcher' and n == 'reset' and CS in d: return 'Matcher.reset(CS)'
    if o == 'java/util/StringJoiner' and CS in d: return 'StringJoiner.' + n
    if o == 'java/lang/Appendable' and n == 'append' and CS in d: return 'Appendable.append(CS..)'
    if o == 'java/nio/CharBuffer' and n == 'wrap' and CS in d: return 'CharBuffer.wrap(CS..)'
    if o in ('java/lang/Integer', 'java/lang/Long') and n.startswith('parse') and CS in d: return o.split('/')[-1] + '.' + n + '(CS,III)'
    if o == 'java/util/stream/Collectors' and n == 'joining' and d.startswith('()'): return 'Collectors.joining()'
    return None

def classes(jp):
    out = []; zs = [(os.path.basename(jp), zipfile.ZipFile(jp))]; k = 0
    while k < len(zs):
        nm, z = zs[k]; k += 1
        for n in z.namelist():
            if n.endswith('.jar'):
                try: zs.append((nm + '!' + n.split('/')[-1], zipfile.ZipFile(io.BytesIO(z.read(n)))))
                except Exception: pass
            elif n.endswith('.class') and not n.startswith('META-INF/versions/'):
                try: out.append((nm, CF(z.read(n))))
                except Exception: pass
    return out

jars = sorted(glob.glob(os.path.join(D, '*.jar')))
per = {}; allc = {}
for jp in jars:
    cl = classes(jp); per[os.path.basename(jp)] = cl
    for src, c in cl: allc.setdefault(c.name, c)
# CharSequence closure over every loaded class (classes and interfaces)
memo = {}
def iscs(n, depth=0):
    if n == 'java/lang/CharSequence': return True
    if n in memo: return memo[n]
    c = allc.get(n); r = False
    if c is not None and depth < 40:
        memo[n] = False
        r = any(iscs(i, depth + 1) for i in c.ifaces) or (c.super is not None and iscs(c.super, depth + 1))
    memo[n] = r; return r
rep = {}
for mod, cl in per.items():
    sites = collections.Counter(); ex = collections.defaultdict(list); defs = []; strong = collections.Counter(); sx = collections.defaultdict(list)
    for src, c in cl:
        if not (c.access & 0x0200 and c.access & 0x2000) and iscs(c.name) and c.name != 'java/lang/CharSequence':
            defs.append(c.name + ('' if not (c.access & 0x0200) else ' (interface)'))
        for mk, (acc, code) in c.methods.items():
            if not code: continue
            ins = c.insns(code); ty = set()
            for p, op, idx in ins:
                if idx is None: continue
                try: r = c.ref(idx)
                except Exception: r = None
                if not r: continue
                if op in (187, 192) and r[1] is None: ty.add(r[0])
                elif op in (178, 180) and r[2]: ty.add(r[2].strip('L;'))
                elif op in (182, 183, 184, 185) and r[2]: ty.add(r[2].split(')')[1].strip('L;'))
            dcs = sorted(x for x in ty if x in allc and iscs(x))
            for p, op, idx in ins:
                if op in (182, 183, 184, 185) and idx is not None:
                    r = c.ref(idx)
                    if not r or r[1] is None: continue
                    t = target(*r)
                    if t:
                        sites[t] += 1
                        if len(ex[t]) < 3: ex[t].append(c.name + '.' + mk.split('(')[0])
                        if dcs:
                            strong[t] += 1
                            if len(sx[t]) < 3: sx[t].append(c.name + '.' + mk.split('(')[0] + ' <- ' + ','.join(x.split('/')[-1] for x in dcs[:3]))
    if sites or defs:
        rep[mod] = dict(sites=dict(sites), examples={k: v for k, v in ex.items()}, cs_classes=sorted(defs),
                        likely_wrong=bool(sites) and bool(defs), strong=dict(strong), strong_examples={k: v for k, v in sx.items()})
json.dump(rep, open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('jars', len(jars), 'mods with sites or CharSequence classes', len(rep))
print('--- sites in a method that also handles a defined CharSequence type (new/checkcast/field/return type) ---')
for mod, r in sorted(rep.items()):
    if r['strong']: print('STRONG', mod, r['strong'], json.dumps(r['strong_examples'])[:600])
for mod, r in sorted(rep.items(), key=lambda kv: (not kv[1]['likely_wrong'], kv[0])):
    print(('WRONG ' if r['likely_wrong'] else 'sites ' if r['sites'] else 'csdef '), mod, sum(r['sites'].values()), 'sites;', len(r['cs_classes']), 'CS classes:', ', '.join(x.split('/')[-1] for x in r['cs_classes'][:6]))
