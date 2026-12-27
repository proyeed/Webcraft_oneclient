"""Build task W3's entries. W3 jobs (compiled from W3 ports/src) supersede W2/W entries of the same class.
Usage: python port3.py [build-dir-name]
  entries/<id>.json per W3 job; entries/all-entries.json = W3 entries + the W2 all-entries (W2 + W) they do not
  supersede, i.e. the full W+W2+W3 set for reapply.py --ports. With a name also entries-build/<name>/all.json.
  CLASSES=<dir> takes the ported classes from another output dir (test-only variants, e.g. ports/classes-bench);
  such a build is never written to entries/ (only to entries-build/<name>).
  EXCLUDE=id,... leaves W3 jobs or older entries (by name prefix) out (bisects)."""
import os, sys, io, json, base64, zipfile
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds')
H2 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers')
MODS = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
C2 = 'c2me-fabric-mc26.2-*.jar'
JOBS = [
    dict(id='c2me-dfc-BytecodeGen', jar=C2, cls='com/ishland/c2me/opts/dfc/common/gen/jvm/BytecodeGen.class',
         name='c2me-dfc-BytecodeGen: C2ME DFC core for 26.3 sampler trees (fused sampleValue, browser-kept ops only, incl. RangeChoice/SingleThreshold/Lerp selects, Pow, Round, gradients, Slice, IntervalSelect, DistanceToPoint; sampleVolume = fused element-wise root chain, else 26.3 batched tree)'),
]
EXTRA = H / 'tools' / 'jobs3.json'   # more jobs, appended as the work goes on (same fields)
if EXTRA.exists(): JOBS += json.loads(EXTRA.read_text(encoding='utf-8'))

def find_class(jar_glob, cls):
    def search(zf):
        if cls in zf.namelist(): return zf.read(cls)
        for n in zf.namelist():
            if n.endswith('.jar'):
                r = search(zipfile.ZipFile(io.BytesIO(zf.read(n))))
                if r: return r
    for j in sorted(MODS.glob(jar_glob)):
        r = search(zipfile.ZipFile(j))
        if r: return r
    raise FileNotFoundError(cls)

classes = Path(os.environ.get('CLASSES', str(H / 'ports' / 'classes')))
test_variant = 'CLASSES' in os.environ
excl = [x for x in os.environ.get('EXCLUDE', '').split(',') if x]
new, origs = [], set()
for job in JOBS:
    if job['id'] in excl: print('excluded', job['id']); continue
    orig = find_class(job['jar'], job['cls'])
    port = (classes / job['cls']).read_bytes()
    e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(port).decode(), length=len(orig), name=job['name'])
    if not test_variant: (H / 'entries' / (job['id'] + '.json')).write_text(json.dumps(e), encoding='utf-8')
    new.append(e); origs.add(e['original']); print('W3', job['id'])
old = json.loads((H2 / 'entries' / 'all-entries.json').read_text(encoding='utf-8'))
kept = []
for e in old:
    if e['original'] in origs: print('superseded W2/W entry:', e['name']); continue
    if any(e['name'].startswith(x) for x in excl): print('excluded entry:', e['name']); continue
    kept.append(e)
allp = new + kept
if not excl and not test_variant: (H / 'entries' / 'all-entries.json').write_text(json.dumps(allp, indent=0), encoding='utf-8')
print('entries', len(new), 'W3 +', len(kept), 'kept W2/W =', len(allp))
if len(sys.argv) > 1:
    d = H / 'entries-build' / sys.argv[1]; d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*.json'): f.unlink()
    (d / 'all.json').write_text(json.dumps(allp), encoding='utf-8'); print('build dir', d)
