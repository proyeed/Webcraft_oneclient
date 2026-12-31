"""FB4: which mod classes (outside Fabric API's own model-loading module) reference the model-loading plugin API,
FabricModelManager.getModel / ExtraModelKey, or the BakedModelManager getters. Static byte scan, not a call proof."""
import zipfile, collections
z = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB1-mojang-fallbacks\work\modcp-noplugin.zip')
pats = {b'ModelLoadingPlugin': 'plugin API', b'ExtraModelKey': 'ExtraModelKey (getModel)', b'FabricModelManager': 'FabricModelManager',
        b'ModelModifier$AfterBake': 'AfterBake modifier', b'PreparableModelLoadingPlugin': 'preparable plugin'}
hits = collections.defaultdict(set)
for n in z.namelist():
    if not n.endswith('.class') or n.startswith('net/fabricmc/fabric/'): continue
    b = z.read(n)
    for p, lab in pats.items():
        if p in b: hits[lab].add(n.rsplit('/', 1)[0])
for lab, s in hits.items():
    print('==', lab, len(s), 'packages'); [print('  ', x) for x in sorted(s)]
