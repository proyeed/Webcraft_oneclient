"""CMP1: corpus of raw-DEFLATE zip entries that are nested jars (META-INF/jars, jarjar, any *.jar) at any depth in the
140 mod jars, plus every other entry over 4 MB, plus a deterministic sample of smaller jar entries.
Writes logs/corpus.bin: u32 count, then per entry: u32 nameLen, name, u32 compLen, comp, u32 size."""
import zipfile, io, os, struct, zlib, glob, hashlib
SRC = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile\logs'
ents = []; stats = {'jars': 0, 'nested': 0}
def raw_entry(zbytes, zi):
    # local header -> raw compressed data
    off = zi.header_offset
    sig, = struct.unpack_from('<I', zbytes, off); assert sig == 0x04034b50
    nl, xl = struct.unpack_from('<HH', zbytes, off + 26)
    s = off + 30 + nl + xl
    return zbytes[s:s + zi.compress_size]
def walk(name, data, depth):
    try: z = zipfile.ZipFile(io.BytesIO(data))
    except Exception: return
    for zi in z.infolist():
        if zi.is_dir(): continue
        isjar = zi.filename.endswith('.jar')
        if zi.compress_type == 8 and (isjar or zi.file_size > 4194304 or zi.compress_size > 4194304):
            comp = raw_entry(data, zi); ents.append((name + '!' + zi.filename, comp, zi.file_size))
        if isjar and depth < 4:
            stats['nested'] += 1; walk(name + '!' + zi.filename, z.read(zi), depth + 1)
for p in sorted(glob.glob(os.path.join(SRC, '*.jar'))):
    stats['jars'] += 1; walk(os.path.basename(p), open(p, 'rb').read(), 0)
big = [e for e in ents if e[2] > 4194304 or len(e[1]) > 4194304]
with open(os.path.join(OUT, 'corpus.bin'), 'wb') as f:
    f.write(struct.pack('<I', len(ents)))
    for n, c, s in ents:
        nb = n.encode('utf-8'); f.write(struct.pack('<I', len(nb)) + nb + struct.pack('<I', len(c)) + c + struct.pack('<I', s))
with open(os.path.join(OUT, 'corpus.txt'), 'w', encoding='utf-8') as f:
    f.write('jars %d nested jars walked %d entries %d (over 4 MB: %d)\n' % (stats['jars'], stats['nested'], len(ents), len(big)))
    for n, c, s in sorted(ents, key=lambda e: -e[2]):
        f.write('%10d %10d %s %s\n' % (s, len(c), hashlib.sha256(zlib.decompress(c, -15)).hexdigest()[:16], n))
print(open(os.path.join(OUT, 'corpus.txt'), encoding='utf-8').read()[:3000])
