"""Static scan (no JVM): for each mixin class in the given C2ME module jars, list
  - instance fields the mixin's constructor writes (field initializers: Mixin merges them into the target's <init>),
  - the @Mixin targets, and whether each target is a Webcraft engine class (v30 engine-classes dir, i.e. defined early),
  - constructor-injected handlers (@Inject at <init>).
Usage: python mixinfields.py <out.tsv> [module-substring ...]"""
import sys, io, struct, zipfile
from pathlib import Path
NEST = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen\ports\libs\nested')
ENG = Path(r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30')

def parse(b):
    p = 8; n = struct.unpack('>H', b[p:p+2])[0]; p += 2; cp = [None]*n; i = 1
    while i < n:
        t = b[p]; p += 1
        if t == 1:
            l = struct.unpack('>H', b[p:p+2])[0]; cp[i] = ('u', b[p+2:p+2+l].decode('utf-8', 'replace')); p += 2+l
        elif t in (3, 4): cp[i] = ('i', b[p:p+4]); p += 4
        elif t in (5, 6): cp[i] = ('l', b[p:p+8]); p += 8; i += 1
        elif t in (7, 8, 16, 19, 20): cp[i] = (t, struct.unpack('>H', b[p:p+2])[0]); p += 2
        elif t in (9, 10, 11, 12, 17, 18): cp[i] = (t,) + struct.unpack('>HH', b[p:p+4]); p += 4
        elif t == 15: cp[i] = (t, b[p], struct.unpack('>H', b[p+1:p+3])[0]); p += 3
        else: raise ValueError(t)
        i += 1
    u = lambda k: cp[k][1]
    acc, this, sup = struct.unpack('>HHH', b[p:p+6]); p += 6
    ni = struct.unpack('>H', b[p:p+2])[0]; p += 2 + 2*ni
    def attrs(p):
        n = struct.unpack('>H', b[p:p+2])[0]; p += 2; out = []
        for _ in range(n):
            nm, l = struct.unpack('>HI', b[p:p+6]); out.append((u(nm), b[p+6:p+6+l])); p += 6+l
        return p, out
    def members(p):
        n = struct.unpack('>H', b[p:p+2])[0]; p += 2; out = []
        for _ in range(n):
            a, nm, d = struct.unpack('>HHH', b[p:p+6]); p, at = attrs(p+6); out.append((a, u(nm), u(d), at))
        return p, out
    p, fields = members(p); p, methods = members(p); p, cattrs = attrs(p)
    return cp, u(cp[this][1]), fields, methods, cattrs

def strings_in(blob, cp):
    """UTF8 constants referenced from an annotation blob (rough but enough for @Mixin targets / method names)."""
    out = []
    for k in range(0, len(blob) - 2):
        if blob[k] in (0x73, 0x63):  # 's' or 'c' element tag
            idx = struct.unpack('>H', blob[k+1:k+3])[0]
            if 0 < idx < len(cp) and cp[idx] and cp[idx][0] == 'u': out.append(cp[idx][1])
    return out

def putfields(code, cp, owner):
    # scan bytecode for PUTFIELD (0xb5) to this class; operand is a Fieldref
    res = set(); c = code[8:8+struct.unpack('>I', code[4:8])[0]]
    for k in range(len(c) - 2):
        if c[k] == 0xb5:
            idx = struct.unpack('>H', c[k+1:k+3])[0]
            e = cp[idx] if idx < len(cp) else None
            if e and e[0] == 9:
                cl = cp[cp[e[1]][1]][1]; nt = cp[e[2]]
                if cl == owner and nt and nt[0] == 12: res.add(cp[nt[1]][1])
    return res

def main():
    out = Path(sys.argv[1]); mods = sys.argv[2:]
    rows = []
    for j in sorted(NEST.glob('c2me-fabric-*.jar')):
        if mods and not any(m in j.name for m in mods): continue
        z = zipfile.ZipFile(j)
        for n in z.namelist():
            if not n.endswith('.class') or '/mixin/' not in n: continue
            b = z.read(n)
            try: cp, me, fields, methods, cattrs = parse(b)
            except Exception as e: rows.append((j.name, n, 'PARSE', str(e), '', '')); continue
            targets = []
            for nm, blob in cattrs:
                if nm == 'RuntimeInvisibleAnnotations' or nm == 'RuntimeVisibleAnnotations':
                    targets += [s.strip('L;') for s in strings_in(blob, cp) if s.startswith('L') and '/' in s and not s.startswith('Lorg/spongepowered')]
            inst = {f[1]: f[2] for f in fields if not (f[0] & 8)}
            init_w = set()
            for a, nm, d, at in methods:
                if nm == '<init>':
                    for an, ab in at:
                        if an == 'Code': init_w |= putfields(ab, cp, me)
            ctor_inj = [nm for a, nm, d, at in methods if any(an.endswith('Annotations') and b'<init>' in ab for an, ab in at)]
            eng = [t for t in targets if (ENG / 'port' / (t + '.class')).exists() or (ENG / (t + '.class')).exists()]
            wr = sorted(x for x in init_w if x in inst)
            if wr or ctor_inj:
                rows.append((j.name.replace('-mc26.2-0.4.2-alpha.0.73', ''), me, ','.join(targets), ','.join(eng) or '-',
                             ';'.join(f'{x}:{inst[x]}' for x in wr) or '-', ','.join(ctor_inj) or '-'))
    with out.open('w', encoding='utf-8') as f:
        f.write('module\tmixin\ttargets\tengine_targets\tinit_fields\tctor_injectors\n')
        for r in rows: f.write('\t'.join(r) + '\n')
    print(len(rows), 'rows ->', out)

main()
