"""C12: are any of C2ME's unregistered natives-math mixin classes (df.MixinDFTNoise/Shift/ShiftA/ShiftB,
MixinAquiferSamplerImpl) registered some other way? Scans every JSON (mixin configs, refmaps, fabric.mod.json) in the
outer C2ME jar and all nested module jars, prints each config that names them with its "mixins"/"client"/"server" lists,
and every mixin plugin class whose getMixins could add them (checks the plugin bytecode for their names)."""
import zipfile, io, json
J = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar'
NAMES = ['df.MixinDFTNoise', 'df.MixinDFTShift', 'df.MixinDFTShiftA', 'df.MixinDFTShiftB', 'MixinAquiferSamplerImpl']
def walk(z, where):
    for n in z.namelist():
        if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n))), n); continue
        b = z.read(n)
        if n.endswith('.json'):
            t = b.decode('utf8', 'replace')
            try: d = json.loads(t)
            except Exception: d = None
            if isinstance(d, dict) and 'package' in d:
                lists = {k: d.get(k, []) for k in ('mixins', 'client', 'server')}
                hit = [f"{d['package']}.{m}" for v in lists.values() for m in v if any(m == x or m.endswith('.' + x) or m == x.split('.')[-1] for x in NAMES)]
                print(f"config {where} :: {n} package={d['package']} plugin={d.get('plugin')} entries={sum(len(v) for v in lists.values())} matches={hit}")
            elif any(x.split('.')[-1] in t for x in NAMES):
                print(f"json mentions a name: {where} :: {n}")
        elif n.endswith('.class') and b'IMixinConfigPlugin' in b:
            print(f"plugin {where} :: {n} names-any={[x for x in NAMES if x.split('.')[-1].encode() in b]}")
walk(zipfile.ZipFile(J), 'outer')
