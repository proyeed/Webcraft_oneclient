"""FB3: check a check-build page against its b93-32 page (read only on both). Dumps the jvm members to FB3\\src\\<name>,
counts the source-port entries, finds FB3's 6 entry names, and lists which jvm/js_all members differ from b93-32.
usage: check.py <fb3 html> <b93-32 html> <name>"""
import sys, os, re, json, hashlib
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
new, old, name = sys.argv[1:4]
a, b = Html(new), Html(old)
o = os.path.join(D, 'src', name); os.makedirs(o, exist_ok=True)
ja, jb = a.jvm_members(), b.jvm_members()
for k, v in ja.items(): open(os.path.join(o, 'jvm_' + k.replace('/', '_') + '.js'), 'wb').write(v)
print('page', new, hashlib.sha256(open(new, 'rb').read()).hexdigest().upper(), os.path.getsize(new))
print('jvm members differ from b93-32:', [k for k in ja if ja[k] != jb.get(k)], 'missing:', [k for k in jb if k not in ja])
aa, ab = a.js_all_members(), b.js_all_members()
print('js_all members differ:', [k for k in aa if aa[k] != ab.get(k)])
def ports(t):
    i = t.index(b'const webcraftSourcePorts=') + len(b'const webcraftSourcePorts=')
    j = t.index(b';const webcraftSourcePortsByLength', i)
    return json.loads(t[i:j])
tr = [k for k in ja if 'translator' in k][0]
pa, pb = ports(ja[tr]), ports(jb[tr])
print('source ports: fb3', len(pa), 'b93-32', len(pb))
nb = {e['original'] for e in pb}
added = [e for e in pa if e['original'] not in nb]
for e in added: print('  added:', e['name'][:150])
print('  entries of b93-32 kept unchanged:', sum(1 for e in pb if e in pa), '/', len(pb))
fb3 = [e['name'] for e in pa if e['name'].endswith('(FB3)')]
print('  FB3 names found:', len(fb3))
