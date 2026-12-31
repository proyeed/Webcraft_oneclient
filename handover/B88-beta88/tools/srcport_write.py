import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srcport as S
f, target, rfile, rid = sys.argv[1:5]
new = S.port(f, target, rfile, rid, dry=True)
open(f, 'w', encoding='utf-8', newline='').write(new); print('written (dry-run text, no local check)')
