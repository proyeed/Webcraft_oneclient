"""S26 (from S18): dump a build's jvm members and js_all members to S18\\src\\<name> (read only on the build).
usage: dump.py <html> <name>"""
import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1])
o = os.path.join(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S31-b93-typed-native-returns\src', sys.argv[2]); os.makedirs(o, exist_ok=True)
for k, b in h.jvm_members().items(): open(os.path.join(o, 'jvm_' + k.replace('/', '_') + '.js'), 'wb').write(b); print('jvm', k, len(b))
for k, b in h.js_all_members().items(): open(os.path.join(o, 'all_' + k.replace('/', '_')), 'wb').write(b); print('all', k, len(b))


