"""Build task B's source ports and (optionally) a test translator.
Usage: python port.py [build-tag]
  - For each job in jobs.py: pull the mixin class out of the mod jar (nested jars too), run PortMixin with
    the job's spec, write ports/<id>-original.class, -port.class, -spec.txt, and entries/<id>.json.
  - entries/all-entries.json gets the list of every entry.
  - With a build tag: write webcraft-B/patched-js/js_translator.js = v29 translator + all entries.
"""
import os, base64, io, json, subprocess, sys, zipfile, hashlib
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B4-b3-leftovers')
B = Path(r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B')
MODS = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
sys.path.insert(0, str(H / 'tools'))
from jobs import JOBS

def find_class(jar_glob, cls):
    jars = sorted(MODS.glob(jar_glob))
    assert jars, jar_glob
    def search(zf):
        if cls in zf.namelist():
            return zf.read(cls)
        for n in zf.namelist():
            if n.endswith('.jar'):
                r = search(zipfile.ZipFile(io.BytesIO(zf.read(n))))
                if r: return r
        return None
    for j in jars:
        r = search(zipfile.ZipFile(j))
        if r: return r
    raise FileNotFoundError(f'{cls} in {jar_glob}')

def build_ports(only=None):
    (H / 'ports').mkdir(exist_ok=True); (H / 'entries').mkdir(exist_ok=True)
    cp = f"{H / 'ports'};{B / 'engine-mixins-asm.jar'}"
    entries, ok = [], True
    for job in JOBS:
        jid = job['id']
        if only and jid not in only: continue
        if jid in os.environ.get('EXCLUDE', '').split(','): print('excluded', jid); continue
        orig = find_class(job['jar'], job['cls'])
        src, dst, spec = H / 'ports' / f'{jid}-original.class', H / 'ports' / f'{jid}-port.class', H / 'ports' / f'{jid}-spec.txt'
        src.write_bytes(orig)
        if job.get('identity'):
            # undo an earlier port of the same class: ported bytes = the mod's own bytes (this entry must win over the old one)
            dst.write_bytes(orig)
            e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(orig).decode(), length=len(orig), name=job['name'])
            (H / 'entries' / f'{jid}.json').write_text(json.dumps(e, indent=0), encoding='utf-8'); entries.append(e)
            print(jid, 'identity'); continue
        if job.get('compiled') and job.get('post', '').strip():
            # compiled rewrite plus a spec pass (e.g. field descriptors javac cannot name, like private nested types)
            comp = H / 'ports' / f'{jid}-compiled.class'
            comp.write_bytes((H / 'ports' / 'classes' / job['compiled']).read_bytes())
            spec.write_text(job['post'].strip() + '\n', encoding='utf-8')
            out = subprocess.run(['java', '-cp', cp, 'PortMixin', str(comp), str(dst), str(spec)], capture_output=True, text=True)
            print(jid, 'compiled+spec', (out.stdout + out.stderr).strip()[:300])
            if out.returncode: ok = False; continue
            e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(dst.read_bytes()).decode(), length=len(orig), name=job['name'])
            (H / 'entries' / f'{jid}.json').write_text(json.dumps(e, indent=0), encoding='utf-8'); entries.append(e)
            continue
        if job.get('compiled'):
            # ported bytes are a class compiled from ports/src (see build-src in HANDOVER.md)
            dst.write_bytes((H / 'ports' / 'classes' / job['compiled']).read_bytes())
            e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(dst.read_bytes()).decode(), length=len(orig), name=job['name'])
            (H / 'entries' / f'{jid}.json').write_text(json.dumps(e, indent=0), encoding='utf-8'); entries.append(e)
            print(jid, 'compiled', job['compiled']); continue
        inp = src
        if job.get('chain'):
            # the class already has a v29 source port: start from v29's ported bytes, keep the jar bytes as 'original'
            v29 = (B / 'js_translator.v29.js').read_text(encoding='utf-8')
            b64 = base64.b64encode(orig).decode()
            i = v29.index(b64)
            j = v29.index('ported', i)
            q = v29.index('"', j + 7) + 1
            prev = base64.b64decode(v29[q:v29.index('"', q)])
            inp = H / 'ports' / f'{jid}-v29port.class'; inp.write_bytes(prev)
        spec.write_text(job['spec'].strip() + '\n', encoding='utf-8')
        out = subprocess.run(['java', '-cp', cp, 'PortMixin', str(inp), str(dst), str(spec)], capture_output=True, text=True)
        print(jid, (out.stdout + out.stderr).strip()[:400])
        if out.returncode: ok = False; continue
        e = dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(dst.read_bytes()).decode(), length=len(orig), name=job['name'])
        (H / 'entries' / f'{jid}.json').write_text(json.dumps(e, indent=0), encoding='utf-8')
        entries.append(e)
    return entries, ok

if __name__ == '__main__':
    entries, ok = build_ports()
    (H / 'entries' / 'all-entries.json').write_text(json.dumps(entries, indent=0), encoding='utf-8')
    print('entries', len(entries), 'ok' if ok else 'SOME FAILED')
    if len(sys.argv) > 1 and ok:
        tag = sys.argv[1]
        s = (B / 'js_translator.v29.js').read_text(encoding='utf-8')
        marker = 'const webcraftSourcePorts=['
        assert s.count(marker) == 1
        s = s.replace(marker, marker + ''.join(json.dumps(e, separators=(',', ':')) + ',' for e in entries), 1)
        for a, b in (('v63-beta54-nec-async:', f'v65-beta54-{tag}:'), ('v64-beta54-nec-async:', f'v66-beta54-{tag}:')):
            assert s.count(a) == 1, a
            s = s.replace(a, b)
        (B / 'patched-js' / 'js_translator.js').write_text(s, encoding='utf-8')
        print('translator written for', tag, hashlib.sha256(s.encode()).hexdigest()[:12])

