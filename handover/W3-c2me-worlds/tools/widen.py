"""Extract the z-mods' .ct files and build ports/widened (compile-time only copies of 26.3 classes with the mods'
access wideners applied). Usage: python widen.py"""
import zipfile, glob, subprocess, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\ports'
E = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-classes-v30'
ASM = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\engine-mixins-asm.jar'
cts = []
for m in ['zfastnoise', 'zfastsurface', 'zmatcomp']:
    z = zipfile.ZipFile(glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\%s*.jar' % m)[0])
    for n in z.namelist():
        if n.endswith('.ct'):
            p = os.path.join(H, 'ct', n); os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(z.read(n)); cts.append(p)
cts.append(os.path.join(H, 'ct', 'w-compile-only.ct'))  # Webcraft package-private methods the merged handler calls from inside NoiseBasedChunkGenerator's package
subprocess.run(['javac', '-cp', ASM, '-d', H, os.path.join(H, 'Widen.java')], check=True)
subprocess.run(['java', '-cp', H + ';' + ASM, 'Widen', E, os.path.join(H, 'widened')] + cts, check=True)
