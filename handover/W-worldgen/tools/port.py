"""Build task W's source ports and (optionally) a test translator.
Usage: python port.py [build-tag] [--no-b]
  - For each job in wjobs.py: pull the mixin class out of the mod jar (nested jars too), take the ported bytes
    (compiled from ports/src, or PortMixin + spec), write ports/<id>-original.class, -port.class, entries/<id>.json.
  - entries/all-entries.json = W's entries only (the hand-over).
  - With a build tag: webcraft-W/patched-js/js_translator.js = v29 translator + W entries + task B's 66 entries
    (B's are the b13 baseline the full run is compared with; --no-b leaves them out) + bumped cache keys.
  - EXCLUDE=id1,id2 leaves jobs out (for bisecting); ONLY=id1,id2 builds only those.
"""
import os, base64, io, json, subprocess, sys, zipfile, hashlib
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen')
HB = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B-partial-mods')
W = Path(r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W')
MODS = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
sys.path.insert(0, str(H / 'tools'))
from wjobs import JOBS

def find_class(jar_glob, cls):
    def search(zf):
        if cls in zf.namelist(): return zf.read(cls)
        for n in zf.namelist():
            if n.endswith('.jar'):
                r = search(zipfile.ZipFile(io.BytesIO(zf.read(n))))
                if r: return r
        return None
    for j in sorted(MODS.glob(jar_glob)):
        r = search(zipfile.ZipFile(j))
        if r: return r
    raise FileNotFoundError(f'{cls} in {jar_glob}')

def build_ports():
    cp = f"{H / 'ports'};{W / 'engine-mixins-asm.jar'}"
    entries, ok = [], True
    only = [x for x in os.environ.get('ONLY', '').split(',') if x]
    for job in JOBS:
        jid = job['id']
        if only and jid not in only: continue
        if jid in os.environ.get('EXCLUDE', '').split(','): print('excluded', jid); continue
        orig = find_class(job['jar'], job['cls'])
        src, dst = H / 'ports' / f'{jid}-original.class', H / 'ports' / f'{jid}-port.class'
        src.write_bytes(orig)
        if job.get('compiled', True) and not job.get('spec'):
            dst.write_bytes((H / 'ports' / 'classes' / job['cls']).read_bytes())
        else:
            spec = H / 'ports' / f'{jid}-spec.txt'
            spec.write_text(job['spec'].strip() + '\n', encoding='utf-8')
            out = subprocess.run(['java', '-cp', cp, 'PortMixin', str(src), str(dst), str(spec)], capture_output=True, text=True)
            print(jid, (out.stdout + out.stderr).strip()[:400])
            if out.returncode: ok = False; continue
        e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(dst.read_bytes()).decode(), length=len(orig), name=job['name'])
        (H / 'entries' / f'{jid}.json').write_text(json.dumps(e, indent=0), encoding='utf-8')
        entries.append(e); print('ok', jid)
    return entries, ok

if __name__ == '__main__':
    entries, ok = build_ports()
    if not os.environ.get('ONLY') and not os.environ.get('EXCLUDE'):
        (H / 'entries' / 'all-entries.json').write_text(json.dumps(entries, indent=0), encoding='utf-8')
        (H / 'entries' / 'index.txt').write_text('\n'.join(j['id'] + '  ' + j['name'] for j in JOBS) + '\n', encoding='utf-8')
    print('entries', len(entries), 'ok' if ok else 'SOME FAILED')
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if args and ok:
        tag = args[0]
        s = (W / 'js_translator.v29.js').read_text(encoding='utf-8')
        allp = list(entries)
        if '--no-b' not in sys.argv:
            allp += json.loads((HB / 'entries' / 'all-entries.json').read_text(encoding='utf-8'))
        marker = 'const webcraftSourcePorts=['
        assert s.count(marker) == 1
        s = s.replace(marker, marker + ''.join(json.dumps(e, separators=(',', ':')) + ',' for e in allp), 1)
        for a, b in (('v63-beta54-nec-async:', f'v65-beta54-W{tag}:'), ('v64-beta54-nec-async:', f'v66-beta54-W{tag}:')):
            assert s.count(a) == 1, a
            s = s.replace(a, b)
        (W / 'patched-js' / 'js_translator.js').write_text(s, encoding='utf-8')
        print('translator written for', tag, len(allp), 'entries', hashlib.sha256(s.encode()).hexdigest()[:12])
