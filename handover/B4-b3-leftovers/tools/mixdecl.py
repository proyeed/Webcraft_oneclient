"""Declared mixins per config for task B4's mods (client side: "mixins" + "client"). Configs are the ones each mod's
fabric.mod.json names (nested jars included). Usage: python mixdecl.py [out.json]"""
import sys, io, re, json, glob, zipfile


def lenient(b):
    # Mixin reads configs with lenient Gson: trailing commas are allowed
    return json.loads(re.sub(r',(\s*[\]}])', r'\1', b.decode('utf-8', 'replace')), strict=False)
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
MINE = ['overflowanimations', 'polytone', 'debugify', 'entity_texture_features', 'cwb', 'ukulib', 'betterscreens',
        'smoothskies', 'quick-pack', 'asynclogger']


def configs(zf, out, mod):
    names = zf.namelist()
    if 'fabric.mod.json' in names:
        fm = lenient(zf.read('fabric.mod.json'))
        for m in fm.get('mixins', []) or []:
            name = m if isinstance(m, str) else m.get('config')
            env = 'both' if isinstance(m, str) else m.get('environment', 'both')
            if name in names and env in ('both', '*', 'client'):
                c = lenient(zf.read(name))
                pkg = c.get('package', '')
                lst = list(c.get('mixins', []) or []) + list(c.get('client', []) or [])
                out.append(dict(mod=mod, id=fm.get('id'), config=name, package=pkg, required=c.get('required', False),
                                plugin=c.get('plugin'), declared=len(lst), mixins=[pkg + '.' + x for x in lst]))
    for n in names:
        if n.endswith('.jar'):
            configs(zipfile.ZipFile(io.BytesIO(zf.read(n))), out, mod)


out = []
for mod in MINE:
    for j in sorted(glob.glob(MODS + '\\' + mod + '*.jar')):
        configs(zipfile.ZipFile(j), out, mod)
for c in out:
    print(c['mod'].ljust(24), c['id'].ljust(24), c['config'].ljust(44), 'declared', c['declared'], 'required' if c['required'] else '', c['plugin'] or '')
if len(sys.argv) > 1:
    json.dump(out, open(sys.argv[1], 'w'), indent=1)
