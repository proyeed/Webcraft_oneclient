# CD2: dump boot slot 4 of a page. usage: python dump4.py PAGE OUT
import sys
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1]); s = h.boot_slots(); v = s[4]; v = v if isinstance(v, bytes) else v.encode('utf-8')
open(sys.argv[2], 'wb').write(v); print(len(s), 'slots; slot4', len(v), 'bytes')
