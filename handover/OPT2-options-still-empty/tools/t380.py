r"""OPT2: apply recipe 380 (reapply.apply_recipe) to the js_translator.js of a copy of the BUILT b93-21-lithium page,
write work\t380\translator.js, node --check it, and show both edited spots.
usage: python t380.py [HTML]   (default: the Desktop b93-21-lithium page, read only)"""
import sys, os, json, subprocess
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
O = H + r'\OPT2-options-still-empty'
sys.path.insert(0, H + r'\B90-beta90\tools')
from reapply import apply_recipe
from wc import Html
html = sys.argv[1] if len(sys.argv) > 1 else r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21-lithium.html'
src = Html(html).jvm_members()['js_translator'].decode('utf-8')
os.makedirs(O + r'\work\t380', exist_ok=True)
open(O + r'\work\t380\translator-before.js', 'w', encoding='utf-8').write(src)
out = src
for rec in json.load(open(O + r'\recipes\380-OPT2-gson-gap-engine-class.json', encoding='utf-8')):
    out, how = apply_recipe(out, rec, {})
    print('ok  ', rec['id'], how)
f = O + r'\work\t380\translator.js'
open(f, 'w', encoding='utf-8').write(out)
for k in ('_wcGsonGap(n,c,sig,o){', 'var gv=t._wcGsonGap(n,r.name,i+a.d,a.o);', 'this._wcGsonGap(e,t,a+i)'):
    i = out.find(k); print('count', out.count(k), repr(out[i:i + 420]) if i >= 0 else 'MISSING')
r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', '--check', f], env=dict(os.environ, ELECTRON_RUN_AS_NODE='1'),
                   capture_output=True, text=True)
print('node --check rc', r.returncode, (r.stderr or '').strip()[:300])
sys.exit(r.returncode)
