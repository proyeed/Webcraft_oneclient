r"""P1: dry-apply recipe 250 with reapply.apply_recipe to the stock beta.93, b93-7 and b93-7-lithium js_translator.js,
write each result to work\t250\<name>.js, run node --check on it, and cut the replaced expression to work\t250\<name>.expr.js
for t250.js."""
import sys, os, json, subprocess, shutil
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
P = H + r'\P1-pruned-injectors'
sys.path.insert(0, H + r'\B90-beta90\tools')
from reapply import apply_recipe
rec = json.load(open(P + r'\recipes\250-P1-pruner-names-designed-drops.json', encoding='utf-8'))[0]
SRC = {'stock-b93': H + r'\B93-7\x93stock\jvm\js_translator.js',
       'b93-7': H + r'\B93-7\x7\jvm\js_translator.js',
       'b93-7-lithium': H + r'\B93-7\x7L\jvm\js_translator.js'}
NODE = r'C:\Program Files\KiroCrew\KiroCrew.exe'
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
os.makedirs(P + r'\work\t250', exist_ok=True)
rc = 0
for name, f in SRC.items():
    if not os.path.exists(f): print(name, 'MISSING', f); rc = 1; continue
    src = open(f, encoding='utf-8').read()
    try: out, how = apply_recipe(src, rec, {})
    except Exception as e: print(name, 'FAIL', e); rc = 1; continue
    o = P + r'\work\t250\%s.js' % name
    open(o, 'w', encoding='utf-8').write(out)
    i = out.index('0<d.length&&((__p1recs'); j = out.index('})(_,r,d)', i) + len('})(_,r,d)')
    open(P + r'\work\t250\%s.expr.js' % name, 'w', encoding='utf-8').write(out[i:j])
    r = subprocess.run([NODE, '--check', o], env=env, capture_output=True, text=True)
    print(name, how, '| node --check rc', r.returncode, (r.stderr or '').strip()[:300])
    rc |= r.returncode
sys.exit(rc)
