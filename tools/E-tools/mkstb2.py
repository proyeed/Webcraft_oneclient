"""Copy the org/lwjgl/stb and webcraft/compat classes of A's stand-in jar (read-only, 19:46 version) into
ET\standin-stb2\webcraft-stb-standin.jar with its own fabric.mod.json. webcraft/compat holds the static-field holders that A2's
reload ports (webcraft-A2\ports) need. Prints references from the copied classes to the jar's other (AWT/java.text/GLFW) classes."""
import zipfile, json, hashlib, os
SRC = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-A\\standins\\webcraft-awt-standins.jar'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\standin-stb2\webcraft-stb-standin.jar'
z = zipfile.ZipFile(SRC); names = z.namelist()
keep = [n for n in names if n.startswith(('org/lwjgl/stb/', 'webcraft/compat/'))]
others = [n[:-6] for n in names if n.endswith('.class') and n not in keep]
bad = [(n, o) for n in keep for o in others if o.encode() in z.read(n)]
print('refs to other stand-in classes:', bad)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as w:
    w.writestr('fabric.mod.json', json.dumps({"schemaVersion": 1, "id": "webcraft_stb_standin", "version": "0.2.0",
        "name": "Webcraft STB stand-in + compat static holders (from task A's webcraft-awt-standins.jar)", "environment": "*", "depends": {}}, indent=2))
    for n in keep: w.writestr(n, z.read(n))
print('src sha256', hashlib.sha256(open(SRC, 'rb').read()).hexdigest().upper())
print('wrote', OUT, len(keep), 'entries:', ' '.join(n for n in keep if n.startswith('webcraft/')))
