"""TEST ONLY: entries-build/<name>/all.json = W3 shipped entries (entries/all-entries.json) + test-only probe classes
from ports/classes-probe (each swaps the C2ME class of the same name). Never written to entries/.
usage: probe-build.py <name> <internal/Class> [...]"""
import sys, os, json, base64
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds')
import importlib.util
spec = importlib.util.spec_from_file_location('p3', H / 'tools' / 'port3.py')
src = (H / 'tools' / 'port3.py').read_text(encoding='utf-8')
find_src = src[src.index('def find_class'):src.index('classes = Path')]
ns = {}
exec('import io, zipfile\nfrom pathlib import Path\nMODS = Path(r"C:\\Users\\JJ\\Desktop\\OneClient_Decompile\\input_mods")\n' + find_src, ns)
entries = json.loads(Path(os.environ['PROBE_BASE']).read_text(encoding='utf-8')) if os.environ.get('PROBE_BASE') else json.loads((H / 'entries' / 'all-entries.json').read_text(encoding='utf-8'))
for cls in sys.argv[2:]:
    orig = ns['find_class'](os.environ.get('PROBE_JAR', 'c2me-fabric-mc26.2-*.jar'), cls + '.class')
    port = (Path(os.environ.get('PROBE_CLASSES', str(H / 'ports' / 'classes-probe'))) / (cls + '.class')).read_bytes()
    o64 = base64.b64encode(orig).decode()
    before = len(entries); entries = [e for e in entries if e['original'] != o64]
    if len(entries) != before: print('probe replaces', before - len(entries), 'entry of the same class')
    entries.append(dict(original=base64.b64encode(orig).decode(), ported=base64.b64encode(port).decode(), length=len(orig),
                        name='W3-TEST-probe ' + cls.split('/')[-1] + ' (test build only)'))
    print('probe', cls)
d = H / 'entries-build' / sys.argv[1]; d.mkdir(parents=True, exist_ok=True)
for f in d.glob('*.json'): f.unlink()
(d / 'all.json').write_text(json.dumps(entries), encoding='utf-8'); print('build dir', d, len(entries), 'entries')
