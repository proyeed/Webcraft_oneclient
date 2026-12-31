"""One-off setup of the W2 port workspace: copy task W's port tooling (my own earlier folder) and point it at beta.70."""
import os, shutil, glob
W = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen'
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers'
os.makedirs(H + r'\ports\ct', exist_ok=True)
for f in glob.glob(W + r'\ports\ct\*'): shutil.copy(f, H + r'\ports\ct')
for f in ['Widen.java', 'PortMixin.java'] + [os.path.basename(p) for p in glob.glob(W + r'\ports\*.class')]:
    shutil.copy(os.path.join(W, 'ports', f), os.path.join(H, 'ports', f))
extra = [
    'accessible\tclass\tnet/minecraft/world/level/levelgen/material/MaterialRuleContext',
    'accessible\tmethod\tnet/minecraft/world/level/levelgen/material/MaterialRuleContext\t<init>\t()V',
    'accessible\tmethod\tnet/minecraft/world/level/levelgen/material/MaterialRuleContext\tupdateXZ\t(IIII)V',
    'accessible\tmethod\tnet/minecraft/world/level/levelgen/material/MaterialRuleContext\tupdateY\t(IIII)V',
]
p = H + r'\ports\ct\w-compile-only.ct'
s = open(p).read().rstrip('\n') + '\n' + '\n'.join(extra) + '\n'
open(p, 'w').write(s); print(s)
t = H + r'\tools\widen.py'
s = open(t).read().replace(r'W-worldgen\ports', r'W2-worldgen-compilers\ports').replace(r'webcraft-B\engine-classes', r'webcraft-W\engine-classes-v30')
open(t, 'w').write(s)
b = H + r'\tools\build-src.ps1'
s = open(b).read()
s = s.replace(r"$H = 'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen\ports'",
              "$H = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\W2-worldgen-compilers\\ports'\n$L = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\W-worldgen\\ports\\libs'")
s = s.replace(r'webcraft-B\engine-classes', r'webcraft-W\engine-classes-v30').replace('"$H\\libs"', '"$L"').replace('"$H\\libs\\nested"', '"$L\\nested"')
open(b, 'w').write(s); print(s)
