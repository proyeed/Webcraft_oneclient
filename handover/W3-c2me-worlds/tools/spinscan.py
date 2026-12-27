# Lists every class in the C2ME jar (and its nested jars) whose constant pool names onSpinWait, LockSupport.park*,
# Thread.sleep or Object.wait, to find other loops that could starve the server-realm fibers.
import zipfile, io, sys
JAR = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar'
KEYS = [b'onSpinWait', b'parkNanos', b'park', b'sleep', b'yield', b'getAndIncrement']
def scan(z, prefix):
    for n in z.namelist():
        if n.endswith('.jar'):
            scan(zipfile.ZipFile(io.BytesIO(z.read(n))), prefix + n.split('/')[-1] + '!')
        elif n.endswith('.class'):
            b = z.read(n)
            hits = [k.decode() for k in KEYS[:4] if k in b]
            if hits:
                print(prefix + n, ','.join(hits))
scan(zipfile.ZipFile(JAR), '')
