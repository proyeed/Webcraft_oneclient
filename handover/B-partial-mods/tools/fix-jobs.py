"""One-off edit of jobs.py after JJ's rule 'the mod has to work in the web' (no forced values / removed calls)."""
from pathlib import Path
p = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B-partial-mods\tools\jobs.py')
s = p.read_text(encoding='utf-8')
s = s.replace("({ENT}F){AABB} fconst1'", "({ENT}F){AABB} partialtick'")
s += '''
# ---- JJ rule: real ports only. Replace earlier shortcut jobs. ----
_DROP = {'nbtac-DecoratedPotRendererFields', 'quickpack-FileResourcesSupplierMixin'}
_COMPILED = {
    'nbtac-PotDecorationType': ('net/mt1006/nbtac/autocomplete/type/complex/PotDecorationType.class',
        'NBTac: pot decoration suggestions from the 26.3 PROVIDES_POTTERY_PATTERN item component'),
    'respackopts-VanillaPackResourcesMixin': ('dev/jfronny/respackopts/mixin/cachetag/VanillaPackResourcesMixin.class',
        'Respackopts: vanilla cache tag from the 26.3 VanillaPackResources.fullResources paths'),
    'walksylib-MouseHandlerMixin': ('main/walksy/lib/core/mixin/events/MouseHandlerMixin.class',
        'WalksyLib: MouseHandlerMixin for 26.3 onDrop(long, List<String>) (paths converted, invalid ones counted as failed)'),
}
JOBS = [j for j in JOBS if j['id'] not in _DROP]
for j in JOBS:
    if j['id'] in _COMPILED:
        j['compiled'], j['name'] = _COMPILED[j['id']]
'''
p.write_text(s, encoding='utf-8')
print('ok')
