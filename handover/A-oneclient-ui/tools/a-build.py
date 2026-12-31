"""Task A build: python a-build.py <tag> <jobs.json> [--nopack]
jobs.json: [{"jar": "polycompose*.jar", "cls": "org/x/Y.class" (or "nested.jar!org/x/Y.class"), "tool": "PortX",
             "args": ["extra", "tool", "args"], "name": "description", "stem": "optional file stem"}]
Each job writes ports/<stem>-original.class, ports/<stem>-port.class and ports/<stem>.json (the webcraftSourcePorts entry).
The translator is v29 + all entries, with the two v29 cache keys renamed per tag. Then repack.py packs
..\\..\\outputs\\A-<tag>.html while holding the shared browser lock (memory: a repack is heavy)."""
import sys, json, base64, zipfile, io, subprocess, os, time
from pathlib import Path
r = Path(__file__).resolve().parent
mods = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
LOCK = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock'
tag, jobsf = sys.argv[1], sys.argv[2]
ports = r / 'ports'; ports.mkdir(exist_ok=True)
cp = f"{r};{r / 'engine-mixins-asm.jar'}"
entries = []
V29 = (r / 'js_translator.v29.js').read_text(encoding='utf-8')
for job in json.loads(Path(jobsf).read_text(encoding='utf-8-sig')):
    jar = next(mods.glob(job['jar']))
    parts = job['cls'].split('!')
    z = zipfile.ZipFile(jar)
    for nested in parts[:-1]: z = zipfile.ZipFile(io.BytesIO(z.read(nested)))
    raw = z.read(parts[-1])
    stem = job.get('stem') or parts[-1].rsplit('/', 1)[1][:-6]
    src = ports / f'{stem}-original.class'; dst = ports / f'{stem}-port.class'
    src.write_bytes(raw)
    # A class that v29 already ports: the first matching entry wins at runtime, so chain onto v29's ported bytes
    # and record which v29 entry this one supersedes (the integrator replaces it instead of adding a second one).
    b64 = base64.b64encode(raw).decode()
    k = V29.find(b64)
    supersedes = None
    if k >= 0:
        import re
        m = re.compile(r'"?ported"?:"([A-Za-z0-9+/=]+)"').search(V29, k + len(b64))
        n = re.compile(r'"?name"?:"([^"]*)"').search(V29, k + len(b64))
        tool_in = ports / f'{stem}-v29port.class'
        tool_in.write_bytes(base64.b64decode(m.group(1)))
        supersedes = n.group(1)
        print('  chaining onto v29 entry:', supersedes, flush=True)
    else:
        tool_in = src
    # one tool, or a chain: "then": [[tool, [args]], ...] applied after the first tool
    chain = [(job['tool'], job.get('args', []))] + [(t, a) for t, a in job.get('then', [])]
    cur = tool_in
    for k, (tool, targs) in enumerate(chain):
        nxt = dst if k == len(chain) - 1 else ports / f'{stem}-step{k}.class'
        out = subprocess.run(['java', '-cp', cp, tool, str(cur), str(nxt)] + targs, capture_output=True, text=True)
        print(tool, stem, out.stdout.strip(), out.stderr.strip()[:500], flush=True)
        assert out.returncode == 0, stem
        cur = nxt
    e = dict(original=b64, ported=base64.b64encode(dst.read_bytes()).decode(), length=len(raw), name=job['name'] + (f' (includes v29 "{supersedes}")' if supersedes else ''))
    (ports / f'{stem}.json').write_text(json.dumps(e, separators=(',', ':')))
    if supersedes: (ports / f'{stem}.supersedes.txt').write_text(supersedes)
    entries.append(e)
s = (r / 'js_translator.v29.js').read_text(encoding='utf-8')
marker = 'const webcraftSourcePorts=['
assert s.count(marker) == 1
s = s.replace(marker, marker + ''.join(json.dumps(e, separators=(',', ':')) + ',' for e in entries), 1)
for a in ('v63-beta54-nec-async:', 'v64-beta54-nec-async:'):
    assert s.count(a) == 1, a
    s = s.replace(a, a[:4] + 'A-' + tag + '-' + a[4:])
(r / 'patched-js' / 'js_translator.js').write_text(s, encoding='utf-8')
print('translator written with', len(entries), 'A entries', flush=True)
if '--nopack' in sys.argv: sys.exit(0)
sys.path.insert(0, str(r))
import a_lock
a_lock.take('repack ' + tag, lambda m: print(m, flush=True))
try:
    out = r.parent.parent / 'outputs' / f'A-{tag}.html'
    subprocess.run([sys.executable, str(r / 'repack.py'), 'pack', str(out)], check=True)
finally:
    a_lock.release()  # removes our lock, then keeps it free 2 minutes
