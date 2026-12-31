"""Copy only the org/lwjgl/stb classes of A's stand-in jar (read-only) into ET\webcraft-stb-standin.jar, with its own fabric.mod.json.
Prints every reference from those classes to other stand-in classes so a dependency on the AWT part is visible."""
import zipfile, json, hashlib
W = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\'
SRC = W + 'webcraft-A\\standins\\webcraft-awt-standins.jar'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\standin-stb\webcraft-stb-standin.jar'
z = zipfile.ZipFile(SRC)
names = z.namelist()
stb = [n for n in names if n.startswith('org/lwjgl/stb/')]
others = [n[:-6] for n in names if n.endswith('.class') and not n.startswith('org/lwjgl/stb/')]
for n in names: print(n, z.getinfo(n).file_size)
bad = []
for n in stb:
    b = z.read(n)
    for o in others:
        if o.encode() in b: bad.append((n, o))
print('refs from stb to other stand-in classes:', bad)
import os; os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as w:
    w.writestr('fabric.mod.json', json.dumps({"schemaVersion": 1, "id": "webcraft_stb_standin", "version": "0.1.0",
        "name": "Webcraft STB TrueType stand-in (from task A's webcraft-awt-standins.jar, org/lwjgl/stb only)",
        "environment": "client", "depends": {}}, indent=2))
    for n in stb: w.writestr(n, z.read(n))
print('src sha256', hashlib.sha256(open(SRC, 'rb').read()).hexdigest())
print('wrote', OUT, len(stb), 'classes')
