"""Test-only variant of the W3 ports: copies ports/src to ports/src-bench with BytecodeGen.BENCH = true and compiles it
to ports/classes-bench (build-src.ps1). Never shipped: port3.py with CLASSES=...classes-bench writes only entries-build."""
import shutil, subprocess
from pathlib import Path
P = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\ports')
dst = P / 'src-bench'
if dst.exists(): shutil.rmtree(dst)
shutil.copytree(P / 'src', dst)
f = dst / 'com/ishland/c2me/opts/dfc/common/gen/jvm/BytecodeGen.java'
s = f.read_text(encoding='utf-8')
assert 'static final boolean BENCH = false;' in s
f.write_text(s.replace('static final boolean BENCH = false;', 'static final boolean BENCH = true;'), encoding='utf-8')
r = subprocess.run(['powershell', '-NoProfile', '-File', str(P.parent / 'tools' / 'build-src.ps1'), str(dst), str(P / 'classes-bench')],
                   capture_output=True, text=True)
print(r.stdout, r.stderr)
