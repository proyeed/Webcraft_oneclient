import sys, os, json, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reapply import apply_recipe
src = open(sys.argv[1], encoding='utf-8').read(); target = sys.argv[2]
recipes = [r for f in sys.argv[3:] for r in json.load(open(f, encoding='utf-8')) if r['target'] == target]
sub = {'@@PORT_BLOCK@@': 'const webcraftGpuRelocations={};const webcraftSourcePorts=[];function webcraftSourcePort(b){return b}', '@@CACHE_TAG@@': 'x'}
td = tempfile.mkdtemp()
for r in recipes:
    s2, how = apply_recipe(src, r, sub)
    p = os.path.join(td, 'a.js'); open(p, 'w', encoding='utf-8').write(s2)
    res = subprocess.run(['node', '--check', p], capture_output=True, text=True)
    print(r['id'], 'OK' if res.returncode == 0 else 'SYNTAX: ' + res.stderr.strip().splitlines()[-3][:200] if res.returncode else '')
