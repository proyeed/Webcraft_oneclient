"""Write B5's source-port entries ({original, ported, length, name}, base64) to entries\\<id>.json and
entries\\b5-entries.json, plus ports\\<id>-original.class / -port.class. original = the class in the mod jar, ported =
ports\\classes (compiled by tools\\build-src.ps1). An entry whose original bytes equal a B4 entry's replaces it (B5 entries
go before B4's in --ports order; reapply.py keeps the first entry it reads for an original class)."""
import base64, glob, json, zipfile
from pathlib import Path
B = Path(__file__).resolve().parent.parent
M = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
JOBS = [
    ('polytone-GlProgramMixin', 'polytone-fabric-*.jar', 'net/mehvahdjukaar/polytone/mixins/GlProgramMixin',
     "Polytone: GlProgramMixin's built-in uniform blocks (PolyGlobals + expression uniforms) on 26.3 PipelineBuilder: a block a shader declares whose name is in Polytone's set joins the pipeline's uniforms"),
    ('cwb-WindowPlacementStrategies', 'cwb-*.jar', 'dev/kirant/cwb/WindowPlacementStrategies',
     "Cubes Without Borders: window placement on 26.3 Monitor/SDL and the browser's screens (Window Management API, else window.screen)"),
    ('cwb-WindowHints', 'cwb-*.jar', 'dev/kirant/cwb/WindowHints',
     "Cubes Without Borders: window hints on 26.3 SDL (bordered, resizable, minimise-on-focus-loss hint, raise + restore)"),
    ('cwb-WindowMixin', 'cwb-*.jar', 'dev/kirant/cwb/mixin/WindowMixin',
     "Cubes Without Borders: WindowMixin on 26.3 Window, fullscreen through the browser, with cwb's fullscreen type and placement on the page's screen (replaces B3/B4 cwb-WindowMixin)"),
]
b4 = {}
for f in glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers\entries\*.json'):
    if f.endswith('all-entries.json'): continue
    e = json.load(open(f)); e = e[0] if isinstance(e, list) else e
    b4[e['original']] = (Path(f).stem, e['name'])
all_e = []
(B / 'entries').mkdir(exist_ok=True)
for jid, jar, cls, name in JOBS:
    jp = sorted(M.glob(jar))[0]
    orig = zipfile.ZipFile(jp).read(cls + '.class')
    port = (B / 'ports' / 'classes' / (cls + '.class')).read_bytes()
    (B / 'ports' / f'{jid}-original.class').write_bytes(orig)
    (B / 'ports' / f'{jid}-port.class').write_bytes(port)
    e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(port).decode(), length=len(orig), name=name)
    (B / 'entries' / f'{jid}.json').write_text(json.dumps(e))
    all_e.append(e)
    rep = b4.get(e['original'])
    print(f'{jid:32} {len(orig):6} -> {len(port):6}', f'replaces B4 entry {rep[0]}' if rep else 'new')
(B / 'entries' / 'b5-entries.json').write_text(json.dumps(all_e))
print('wrote', len(all_e))
