import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
for f in sys.argv[1:]:
    h = Html(f); m = h.jvm_members()
    for k, b in m.items():
        px1 = b.count(b'PolyPlus PX1: Ktor CIOEngine WebSocket'); net1 = b.count(b'PolyPlus NET1: Ktor CIOEngine.execute')
        if px1 or net1: print(os.path.basename(f), k, len(b), 'PX1 port name x', px1, 'NET1 port name x', net1)
