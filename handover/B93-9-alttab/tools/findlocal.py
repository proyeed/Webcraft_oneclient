"""Find mixin classes (in all pack jars + nested jars) that use MixinExtras @Local inside a wrapper injector and name a target."""
import zipfile, io, os, sys
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
need = [b'Lcom/llamalad7/mixinextras/sugar/Local;', b'Lorg/spongepowered/asm/mixin/Mixin;']
wrap = [b'WrapOperation', b'WrapWithCondition', b'WrapMethod']
filt = [x.encode() for x in sys.argv[1:]]
def scan(z, pre):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), pre + n + '!/')
            except Exception: pass
            continue
        if not n.endswith('.class'): continue
        b = z.read(n)
        if all(x in b for x in need) and any(w in b for w in wrap) and all(f in b for f in filt):
            print(pre + n, [w.decode() for w in wrap if w in b])
for f in sorted(os.listdir(D)):
    if f.endswith('.jar'): scan(zipfile.ZipFile(os.path.join(D, f)), f + '!/')
