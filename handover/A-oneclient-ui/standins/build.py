"""Builds standins\\webcraft-awt-standins.jar from src-base (java.base packages) and src-desktop (java.desktop)."""
import subprocess, zipfile, shutil, os
from pathlib import Path
r = Path(__file__).resolve().parent
out = r / 'classes'
shutil.rmtree(out, ignore_errors=True); out.mkdir()
base = sorted(str(p) for p in (r / 'src-base').rglob('*.java'))
desk = sorted(str(p) for p in (r / 'src-desktop').rglob('*.java'))
subprocess.run(['javac', '-nowarn', '--patch-module', 'java.base=' + str(r / 'src-base'), '-d', str(out / 'base')] + base, check=True)
subprocess.run(['javac', '-nowarn', '--patch-module', 'java.desktop=' + str(r / 'src-desktop'), '-d', str(out / 'desktop')] + desk, check=True)
lw = sorted(str(p) for p in (r / 'src-lwjgl').rglob('*.java'))
stub = sorted(str(p) for p in (r / 'stub').rglob('*.java'))
subprocess.run(['javac', '-nowarn', '-d', str(out / 'stubs')] + stub, check=True)
subprocess.run(['javac', '-nowarn', '-cp', str(out / 'stubs'), '-d', str(out / 'lwjgl')] + lw, check=True)
# STBTTVertex$Buffer.get(int) must have LWJGL's descriptor (I)Lorg/lwjgl/system/Struct; (StbFonts calls it that way and
# casts the result to STBTTVertex). Webcraft's org.lwjgl.system.Struct is a native class that STBTTVertex does not
# extend, so the source returns Object and only the descriptor is rewritten here.
asm = r.parent / 'engine-mixins-asm.jar'
subprocess.run(['javac', '-nowarn', '-cp', str(asm), '-d', str(out / 'tool'), str(r / 'FixDescriptor.java')], check=True)
subprocess.run(['java', '-cp', f"{out / 'tool'};{asm}", 'FixDescriptor', str(out / 'lwjgl' / 'org/lwjgl/stb/STBTTVertex$Buffer.class')], check=True)
glfw = sorted(str(p) for p in (r / 'src-glfw').rglob('*.java'))
subprocess.run(['javac', '-nowarn', '-cp', str(r.parent / 'engine-all'), '-d', str(out / 'glfw')] + glfw, check=True)
jar = r / 'webcraft-awt-standins.jar'
with zipfile.ZipFile(jar, 'w', zipfile.ZIP_DEFLATED) as z:
    z.write(r / 'fabric.mod.json', 'fabric.mod.json')
    for sub in ('base', 'desktop', 'lwjgl', 'glfw'):
        root = out / sub
        for p in sorted(root.rglob('*.class')):
            z.write(p, p.relative_to(root).as_posix())
names = zipfile.ZipFile(jar).namelist()
print(jar, os.path.getsize(jar), len(names), 'entries')
for n in names: print(' ', n)
