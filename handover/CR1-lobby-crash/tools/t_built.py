"""CR1: run t_cr1.js on the code cut from a BUILT b93-21 HTML (vault inline script = cr1 part + guard part, PP2 360 included).
usage: python t_built.py OUT_DIR HTML"""
import sys, os, subprocess
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
out, html = sys.argv[1], sys.argv[2]
h = Html(html)
idx = [i for i in range(len(h.inline)) if b'webcraft-auth-vault-v1' in h.inline_body(i)]
assert len(idx) == 1, idx
body = h.inline_body(idx[0]).decode('utf-8')
A = '(H=>{"use strict";if(!(!H||H.__webcraftAuthGuard&&H.__webcraftAuthVault)){'
i = body.index(A)
cr1, guard = body[:i], body[i:]
assert body.count('/* CR1 crash-safe Console log (recipe 370)') == 1 and 'joinServerRaw' in guard, 'CR1 once + PP2 360 present'
os.makedirs(out, exist_ok=True)
open(os.path.join(out, 'built-cr1.js'), 'w', encoding='utf-8').write(cr1)
open(os.path.join(out, 'built-guard.js'), 'w', encoding='utf-8').write(guard)
bridge = h.jvm_members()['js_bridge'].decode('utf-8')
print('CR1-371 cap in built bridge:', bridge.count('lines.push(r.length>2e3?'))
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
t = os.path.join(os.path.dirname(os.path.abspath(__file__)), 't_cr1.js')
r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', t, os.path.join(out, 'built-cr1.js'), os.path.join(out, 'built-guard.js')],
                   env=env, capture_output=True, text=True, encoding='utf-8', errors='replace')
open(os.path.join(out, 't_cr1.txt'), 'w', encoding='utf-8').write(r.stdout + r.stderr)
print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-500:])
sys.exit(r.returncode)
