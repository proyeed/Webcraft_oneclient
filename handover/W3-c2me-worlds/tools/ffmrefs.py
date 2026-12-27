"""List every java/lang/foreign/* (and VarHandle) method/field reference made by C2ME's classes (all nested jars), with
the classes that make it, by running javap -v on each class that names java/lang/foreign. usage: ffmrefs.py"""
import zipfile, io, subprocess, tempfile, os, re, collections
JAR = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar'
refs = collections.defaultdict(set)
tmp = tempfile.mkdtemp()
def scan(z, prefix):
    for n in z.namelist():
        if n.endswith('.jar'):
            scan(zipfile.ZipFile(io.BytesIO(z.read(n))), prefix + n.split('/')[-1] + '!')
        elif n.endswith('.class'):
            b = z.read(n)
            if b'java/lang/foreign' not in b: continue
            p = os.path.join(tmp, 'C.class'); open(p, 'wb').write(b)
            out = subprocess.run(['javap', '-v', '-p', p], capture_output=True, text=True).stdout
            for m in re.finditer(r'= (InterfaceMethodref|Methodref|Fieldref)\s+#\d+\.#\d+\s+//\s+(\S+)', out):
                r = m.group(2)
                if r.startswith('java/lang/foreign/') or r.startswith('java/lang/invoke/VarHandle') or r.startswith('java/lang/invoke/MethodHandle.'):
                    refs[m.group(1)[0] + ' ' + r].add(n.split('/')[-1])
scan(zipfile.ZipFile(JAR), '')
print(len(refs), 'refs')
for r in sorted(refs):
    print(r, '  <-', ','.join(sorted(refs[r]))[:160])
