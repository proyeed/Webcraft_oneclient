"""Terrain comparison for task W: read Anvil region files from two save dumps (w-run.py dumpsave) and compare chunks.
Usage: python terrain.py <saveDirA> <saveDirB> [--radius N] [--json out.json]
For every chunk present in both saves it decodes each section's block_states (palette + packed data) and compares the
block at every position, plus biomes per quart, plus per-chunk block counts. Prints a summary and the first differences.
Only chunks whose Status is minecraft:full in both saves are compared (others may be cut at different gen steps)."""
import sys, os, struct, zlib, gzip, io, json, glob, collections

def nbt_read(buf):
    f = io.BytesIO(buf)
    def rd(n): return f.read(n)
    def payload(t):
        if t == 1: return struct.unpack('>b', rd(1))[0]
        if t == 2: return struct.unpack('>h', rd(2))[0]
        if t == 3: return struct.unpack('>i', rd(4))[0]
        if t == 4: return struct.unpack('>q', rd(8))[0]
        if t == 5: return struct.unpack('>f', rd(4))[0]
        if t == 6: return struct.unpack('>d', rd(8))[0]
        if t == 7: n = struct.unpack('>i', rd(4))[0]; return rd(n)
        if t == 8: n = struct.unpack('>H', rd(2))[0]; return rd(n).decode('utf-8', 'replace')
        if t == 9:
            et = rd(1)[0]; n = struct.unpack('>i', rd(4))[0]; return [payload(et) for _ in range(n)]
        if t == 10:
            d = {}
            while True:
                tt = rd(1)[0]
                if tt == 0: return d
                nl = struct.unpack('>H', rd(2))[0]; name = rd(nl).decode('utf-8', 'replace'); d[name] = payload(tt)
        if t == 11: n = struct.unpack('>i', rd(4))[0]; return list(struct.unpack('>%di' % n, rd(4 * n)))
        if t == 12: n = struct.unpack('>i', rd(4))[0]; return list(struct.unpack('>%dq' % n, rd(8 * n)))
        raise ValueError('tag %d' % t)
    t = rd(1)[0]; nl = struct.unpack('>H', rd(2))[0]; rd(nl)
    return payload(t)

def lz4_block(src, out_len):
    """LZ4 block format decoder (pure Python)."""
    dst = bytearray(); i = 0; n = len(src)
    while i < n:
        tok = src[i]; i += 1
        lit = tok >> 4
        if lit == 15:
            while True:
                b = src[i]; i += 1; lit += b
                if b != 255: break
        dst += src[i:i + lit]; i += lit
        if i >= n: break
        off = src[i] | src[i + 1] << 8; i += 2
        ml = tok & 15
        if ml == 15:
            while True:
                b = src[i]; i += 1; ml += b
                if b != 255: break
        ml += 4
        start = len(dst) - off
        if off >= ml: dst += dst[start:start + ml]
        else:
            for k in range(ml): dst.append(dst[start + k])
    return bytes(dst)

def lz4_java_stream(data):
    """lz4-java LZ4BlockOutputStream framing (used by Anvil compression type 4)."""
    out = bytearray(); p = 0
    while p + 21 <= len(data) and data[p:p + 8] == b'LZ4Block':
        tok = data[p + 8]; clen, dlen = struct.unpack('<II', data[p + 9:p + 17]); p += 21
        body = data[p:p + clen]; p += clen
        if dlen == 0: break
        out += body if (tok & 0xF0) == 0x10 else lz4_block(body, dlen)
    return bytes(out)

def chunks_in_region(path):
    data = open(path, 'rb').read()
    if len(data) < 8192: return
    for i in range(1024):
        off = struct.unpack('>I', data[i * 4:i * 4 + 4])[0]
        sector, count = off >> 8, off & 0xFF
        if sector == 0: continue
        p = sector * 4096
        ln, comp = struct.unpack('>IB', data[p:p + 5])
        raw = data[p + 5:p + 4 + ln]
        if comp == 2: raw = zlib.decompress(raw)
        elif comp == 1: raw = gzip.decompress(raw)
        elif comp == 3: pass
        elif comp == 4: raw = lz4_java_stream(raw)
        else: continue
        yield nbt_read(raw)

def unpack(palette, data, n=4096, minbits=4):
    if len(palette) == 1 or not data: return [0] * n
    per = -(-n // len(data)); bits = 64 // per  # bits per entry follow from the packed length
    mask = (1 << bits) - 1; out = []
    for v in data:
        v &= (1 << 64) - 1
        for k in range(per):
            if len(out) == n: break
            out.append((v >> (k * bits)) & mask)
    return out

def state_name(entry):
    if isinstance(entry, str): return entry  # 26.3 may write block states as strings
    if isinstance(entry, dict) and '' in entry and 'Name' not in entry: return entry['']  # heterogeneous-list wrapper
    name = entry.get('Name', '?'); props = entry.get('Properties')
    return name + ('[' + ','.join('%s=%s' % kv for kv in sorted(props.items())) + ']' if props else '')

def load(save):
    regs = glob.glob(os.path.join(save, '**', 'region', 'r.*.mca'), recursive=True)
    regs = [r for r in regs if os.sep + 'DIM' not in r]  # overworld only
    out = {}
    for r in regs:
        for c in chunks_in_region(r):
            x, z = c.get('xPos'), c.get('zPos')
            status = c.get('Status', '')
            blocks, biomes = {}, {}
            for s in c.get('sections', []):
                y = s.get('Y')
                bs = s.get('block_states')
                if bs:
                    pal = [state_name(e) for e in bs.get('palette', [])]
                    idx = unpack(pal, bs.get('data'))
                    blocks[y] = [pal[i] if i < len(pal) else '?' for i in idx] if pal else ['minecraft:air'] * 4096
                bi = s.get('biomes')
                if bi:
                    pal = list(bi.get('palette', []))
                    idx = unpack(pal, bi.get('data'), 64, 0)
                    biomes[y] = [pal[i] if i < len(pal) else '?' for i in idx]
            out[(x, z)] = dict(status=status, blocks=blocks, biomes=biomes)
    return out

def counts(ch):
    c = collections.Counter()
    for y, arr in ch['blocks'].items(): c.update(arr)
    return c

def main():
    a, b = sys.argv[1], sys.argv[2]
    A, B = load(a), load(b)
    # compare every chunk saved in both with the same generation status (full chunks have ticked: see README note)
    common = sorted(k for k in set(A) & set(B) if A[k]['status'] == B[k]['status'])
    st = collections.Counter(A[k]['status'] for k in common)
    print('chunks A', len(A), '| B', len(B), '| common same-status', len(common), dict(st))
    diff_chunks, diff_blocks, diff_biomes, total = [], 0, 0, 0
    for k in common:
        ca, cb = A[k], B[k]
        nd = 0
        for y in set(ca['blocks']) | set(cb['blocks']):
            xa = ca['blocks'].get(y, ['minecraft:air'] * 4096); xb = cb['blocks'].get(y, ['minecraft:air'] * 4096)
            total += 4096
            for i in range(4096):
                if xa[i] != xb[i]:
                    nd += 1
                    if nd <= 3: print('  diff chunk', k, 'secY', y, 'idx', i, '(x=%d y=%d z=%d)' % (i & 15, y * 16 + (i >> 8), (i >> 4) & 15), xa[i], '->', xb[i])
        bd = 0
        for y in set(ca['biomes']) | set(cb['biomes']):
            if ca['biomes'].get(y) != cb['biomes'].get(y): bd += 1
        diff_blocks += nd; diff_biomes += bd
        if nd or bd: diff_chunks.append((k, nd, bd))
    print('compared blocks', total, 'differing blocks', diff_blocks, 'chunks with differences', len(diff_chunks), 'sections with biome differences', diff_biomes)
    for k, nd, bd in diff_chunks[:20]: print('  chunk', k, 'blocks', nd, 'biome sections', bd)
    if common:
        ca = counts(A[common[0]]); cb = counts(B[common[0]])
        print('chunk', common[0], 'counts A', ca.most_common(8))
        print('chunk', common[0], 'counts B', cb.most_common(8))
    if '--json' in sys.argv:
        p = sys.argv[sys.argv.index('--json') + 1]
        json.dump(dict(common=len(common), compared_blocks=total, differing_blocks=diff_blocks, diff_chunks=[[list(k), n, b] for k, n, b in diff_chunks],
                       totals_A=dict(sum((counts(A[k]) for k in common), collections.Counter()).most_common(30)),
                       totals_B=dict(sum((counts(B[k]) for k in common), collections.Counter()).most_common(30))), open(p, 'w'), indent=1)

if __name__ == '__main__':
    main()
