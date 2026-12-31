"""CMP2: for the 11 plugin configs with real pre/postApply, find the plugin class (and its supers in the same jar tree),
write class files to scratch/plug/<cfg>/ and print the chain."""
import zipfile, io, os, json, glob, re
SRC = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave\scratch\plug'
CFG = ['c2me-fixes-worldgen-threading-issues.mixins.json', 'c2me-opts-allocs.mixins.json', 'mixins.crashpatch.json', 'modernfix-fabric.mixins.json',
       'modernfix-common.mixins.json', 'particle_core.mixins.json', 'mixins.polycompose.json', 'mixins.polycompose.optional.json', 'polycrosshair.mixins.json',
       'mixins.polydium.json', 'spark.mixins.json']
zips = []
def walk(name, data, d):
    try: z = zipfile.ZipFile(io.BytesIO(data))
    except Exception: return
    zips.append((name, z))
    for n in z.namelist():
        if n.endswith('.jar') and d < 3: walk(name + '!' + n, z.read(n), d + 1)
for p in sorted(glob.glob(os.path.join(SRC, '*.jar'))): walk(os.path.basename(p), open(p, 'rb').read(), 0)
def find_class(cn):
    for name, z in zips:
        try: return name, z.read(cn + '.class')
        except KeyError: pass
    return None, None
import struct
def supers(b):
    # minimal class-file parse: constant pool -> this/super/interfaces
    cp = [None]; i = 10; n = struct.unpack_from('>H', b, 8)[0]; k = 1
    while k < n:
        t = b[i]
        if t == 1: L = struct.unpack_from('>H', b, i + 1)[0]; cp.append(('u', b[i + 3:i + 3 + L].decode('utf-8', 'replace'))); i += 3 + L
        elif t in (3, 4): cp.append(None); i += 5
        elif t in (5, 6): cp.append(None); cp.append(None); i += 9; k += 1
        elif t == 7: cp.append(('c', struct.unpack_from('>H', b, i + 1)[0])); i += 3
        elif t in (8, 16, 19, 20): cp.append(None); i += 3
        elif t == 15: cp.append(None); i += 4
        else: cp.append(None); i += 5
        k += 1
    sup = struct.unpack_from('>H', b, i + 4)[0]; ni = struct.unpack_from('>H', b, i + 6)[0]
    nm = lambda ix: cp[cp[ix][1]][1] if ix else None
    return nm(sup), [nm(struct.unpack_from('>H', b, i + 8 + 2 * j)[0]) for j in range(ni)]
for c in CFG:
    hit = None
    for name, z in zips:
        if c in z.namelist(): hit = (name, z); break
    if not hit: print(c, 'NOT FOUND'); continue
    txt = hit[1].read(c).decode('utf-8', 'replace'); m = re.search(r'"plugin"\s*:\s*"([^"]+)"', txt)
    pl = m.group(1) if m else None; print('==', c, 'in', hit[0], 'plugin', pl)
    if not pl: continue
    od = os.path.join(OUT, c); os.makedirs(od, exist_ok=True)
    cn = pl.replace('.', '/')
    while cn and not cn.startswith('java/') and not cn.startswith('org/spongepowered/'):
        src, b = find_class(cn)
        if b is None: print('   missing', cn); break
        open(os.path.join(od, cn.replace('/', '_') + '.class'), 'wb').write(b)
        s, ifs = supers(b); print('   ', cn, '<-', s, ifs, 'from', src); cn = s
