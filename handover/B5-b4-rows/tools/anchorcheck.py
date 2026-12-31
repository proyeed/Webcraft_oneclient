"""Apply recipe files in order to v30's dumped scripts (in memory) and report each anchor's count; then syntax-check the
patched scripts with KiroCrew.exe as node. Read-only. Usage: anchorcheck.py <recipe.json> ..."""
import json, os, sys, subprocess, tempfile
root = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\b3-v30a'
files = {'jvm:js_bridge.js': 'jvm_js_bridge.js', 'jvm:js_translator.js': 'jvm_js_translator.js'}
texts = {k: open(os.path.join(root, v), encoding='utf-8').read() for k, v in files.items()}
for f in sys.argv[1:]:
    d = json.load(open(f, encoding='utf-8')); d = d['recipes'] if isinstance(d, dict) else d
    for r in d:
        if r['target'] not in texts: continue
        n = texts[r['target']].count(r['anchor'])
        mine = 'B5' if 'B5-b4-rows' in f else ''
        if mine or n != 1: print(f'{os.path.basename(f):28} {r["id"]:30} anchor x{n}')
        if n == 1: texts[r['target']] = texts[r['target']].replace(r['anchor'], r['replacement'])
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
for k, t in texts.items():
    p = os.path.join(tempfile.gettempdir(), 'b5chk_' + files[k])
    open(p, 'w', encoding='utf-8').write(t)
    r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', '--check', p], capture_output=True, text=True, env=env)
    print(k, 'syntax', 'ok' if r.returncode == 0 else 'FAIL ' + (r.stderr or r.stdout)[:400])
