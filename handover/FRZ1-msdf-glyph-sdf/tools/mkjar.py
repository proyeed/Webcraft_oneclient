"""Builds FRZ1-msdf-glyph-sdf\\webcraft-awt-standins.jar: a copy of the shared P1-preview stand-ins jar with FRZ1's classes (STBTruetype, STBTruetype$Shape replaced; SdfCache added) (fast stb-exact stbtt_GetGlyphSDF).
Every other entry is copied byte for byte. Compile first:
  javac -nowarn -cp <standins>\\classes\\lwjgl;<standins>\\classes\\stubs -d classes src\\org\\lwjgl\\stb\\STBTruetype.java"""
import hashlib, os, zipfile
from pathlib import Path
r = Path(__file__).resolve().parent.parent
src = r.parent / 'P1-preview' / 'webcraft-awt-standins.jar'
jar, tmp = r / 'webcraft-awt-standins.jar', r / 'webcraft-awt-standins.jar.tmp'
repl = {p.relative_to(r / 'classes').as_posix(): p.read_bytes() for p in sorted((r / 'classes').rglob('*.class'))}
done = set()
with zipfile.ZipFile(src) as zi, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zo:
    for info in zi.infolist():
        data = repl.get(info.filename)
        if data is not None: done.add(info.filename)
        zo.writestr(info, data if data is not None else zi.read(info.filename))
    for n in sorted(set(repl) - done): zo.writestr(n, repl[n])  # new classes (SdfCache)
os.replace(tmp, jar)  # temp name + rename, so a queued run never reads a half-written jar
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest().upper()
print('source', src, os.path.getsize(src), h(src))
print('built ', jar, os.path.getsize(jar), h(jar), len(zipfile.ZipFile(jar).namelist()), 'entries, replaced', sorted(done))
