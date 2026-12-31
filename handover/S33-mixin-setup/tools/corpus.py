"""S33: build the class-file corpus for the offline harness from JJ's real mod jars (and their nested jars).
Takes up to PER classes from each jar, in jar-name order, until MAX classes. Output: logs\\corpus.bin
(u32 count, then u32 length + bytes per class) and logs\\corpus.txt (jar and entry per class)."""
import zipfile, io, os, struct, sys
SRC = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs')
MAX = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
PER = int(sys.argv[2]) if len(sys.argv) > 2 else 120
items = []
def take(z, label):
    n = 0
    for e in z.namelist():
        if len(items) >= MAX: return
        if e.endswith('.jar'):
            try: take(zipfile.ZipFile(io.BytesIO(z.read(e))), label + '!' + e)
            except Exception: pass
        elif e.endswith('.class') and not e.endswith('module-info.class') and n < PER:
            b = z.read(e)
            if b[:4] == b'\xca\xfe\xba\xbe' and 45 <= struct.unpack('>H', b[6:8])[0] <= 69:
                items.append((label + ' ' + e, b)); n += 1
for j in sorted(os.listdir(SRC)):
    if j.endswith('.jar') and len(items) < MAX:
        try: take(zipfile.ZipFile(os.path.join(SRC, j)), j)
        except Exception as ex: print('skip', j, ex)
with open(os.path.join(OUT, 'corpus.bin'), 'wb') as f:
    f.write(struct.pack('<I', len(items)))
    for _, b in items: f.write(struct.pack('<I', len(b))); f.write(b)
open(os.path.join(OUT, 'corpus.txt'), 'w', encoding='utf-8').write('\n'.join(k for k, _ in items) + '\n')
print('classes', len(items), 'bytes', sum(len(b) for _, b in items), 'jars', len({k.split(' ')[0] for k, _ in items}))
