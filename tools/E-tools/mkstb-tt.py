"""Variant of mkstb.py: copy only the TrueType/CFF classes of A's stand-in jar (read-only), no STBRectPack/STBRP*.
Used to tell whether a hang comes from the new rect-pack classes or from the font (SDF/bitmap) path."""
import zipfile, json, hashlib, os
W = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\'
SRC = W + 'webcraft-A\\standins\\webcraft-awt-standins.jar'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\standin-stb-tt\webcraft-stb-standin.jar'
z = zipfile.ZipFile(SRC)
keep = [n for n in z.namelist() if n.startswith('org/lwjgl/stb/') and not n.startswith(('org/lwjgl/stb/STBRectPack', 'org/lwjgl/stb/STBRP'))]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as w:
    w.writestr('fabric.mod.json', json.dumps({"schemaVersion": 1, "id": "webcraft_stb_standin", "version": "0.1.0",
        "name": "Webcraft STB TrueType stand-in (task A's webcraft-awt-standins.jar, TrueType/CFF classes only)",
        "environment": "client", "depends": {}}, indent=2))
    for n in keep: w.writestr(n, z.read(n))
print('src sha256', hashlib.sha256(open(SRC, 'rb').read()).hexdigest())
print('wrote', OUT, len(keep), 'classes:', ' '.join(n.split('/')[-1] for n in keep))
