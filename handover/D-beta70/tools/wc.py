"""Read and write Webcraft offline HTML builds (beta.69+ layout: p-jvm, p-ppmd js_all, p-boot slots).

Every chunk keeps its own encoding (uutf4 / b64 / none). Chunks that are not touched are copied byte-for-byte.
"""
import re, mmap, hashlib, base64, json, html, struct, zlib, subprocess, sys, types, os, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work'
CAP = os.environ.get('WEBCRAFT_CAP', WORK + r'\webcraft-cap')
sys.path.insert(0, CAP)
_m = types.ModuleType('build_xz_decoder'); _m.build = None; sys.modules[_m.__name__] = _m
import minecraft_xz as x  # noqa: E402

PPMD_EXE = os.path.join(CAP, 'ppmd7.exe')
NODE = os.environ.get('NODE', 'node')


class Html:
    def __init__(self, path):
        self.path = path
        with open(path, 'rb') as f:
            self.data = f.read()
        self.spans = {}  # id -> (body_start, body_end, enc)
        self.inline = []  # (start, end) of inline <script> bodies without id
        for mt in re.finditer(rb'<script([^>]*)>', self.data):
            end = self.data.find(b'</script>', mt.end())
            idm = re.search(rb'\bid="([^"]+)"', mt.group(1))
            if idm:
                enc = re.search(rb'data-enc="([^"]+)"', mt.group(1))
                self.spans[idm.group(1).decode()] = [mt.end(), end, enc.group(1).decode() if enc else 'none']
            else:
                self.inline.append([mt.end(), end])
        self.new_bodies = {}  # id -> encoded body bytes
        self.new_inline = {}  # index -> body bytes
        self.meta_changes = {}

    # ---- chunk access
    def body(self, cid):
        if cid in self.new_bodies: return self.new_bodies[cid]
        s, e, _ = self.spans[cid]; return self.data[s:e]

    def enc(self, cid): return self.spans[cid][2]

    def raw(self, cid):
        """Bytes that the OTA manifest / webcraft-ota-hashes describe."""
        b = self.body(cid); enc = self.enc(cid)
        if enc == 'uutf4': return x.uutf4_html_decode(b.decode())
        if enc == 'b64' or cid == 'p-boot': return base64.b64decode(b)
        return b

    def set_raw(self, cid, raw):
        enc = self.enc(cid)
        if enc == 'uutf4':
            b = x.uutf4_html_encode(raw).encode(); assert x.uutf4_html_decode(b.decode()) == raw
        elif enc == 'b64' or cid == 'p-boot':
            b = base64.b64encode(raw)
        else:
            b = raw
        self.new_bodies[cid] = b

    def inline_body(self, i):
        if i in self.new_inline: return self.new_inline[i]
        s, e = self.inline[i]; return self.data[s:e]

    def set_inline(self, i, b): self.new_inline[i] = b

    # ---- metas
    def head(self):
        return self.data[:self.data.find(b'<script')] if False else self.data[:200000]

    def meta(self, name):
        if name in self.meta_changes: return self.meta_changes[name]
        m = re.search(rb'<meta name="' + re.escape(name.encode()) + rb'" content="([^"]*)"', self.data[:200000])
        return html.unescape(m.group(1).decode()) if m else None

    def set_meta(self, name, value): self.meta_changes[name] = value

    def ota_hashes(self): return json.loads(self.meta('webcraft-ota-hashes'))

    # ---- p-boot slots (raw deflate of a slot table)
    def boot_slots(self):
        raw = zlib.decompress(self.raw('p-boot'), -15)
        cnt = struct.unpack_from('<I', raw)[0]; lens = struct.unpack_from(f'<{cnt}I', raw, 4); off = 4 + 4 * cnt; out = []
        for L in lens: out.append(raw[off:off + L]); off += L
        assert off == len(raw)
        return out

    def set_boot_slots(self, slots):
        raw = struct.pack('<I', len(slots)) + struct.pack(f'<{len(slots)}I', *(len(s) for s in slots)) + b''.join(slots)
        co = zlib.compressobj(9, zlib.DEFLATED, -15); d = co.compress(raw) + co.flush()
        assert zlib.decompress(d, -15) == raw
        self.set_raw('p-boot', d)

    # ---- p-jvm (MCDC001 + rawlen + complen + raw deflate of an MCXZ001 archive)
    def jvm_members(self):
        d = self.raw('p-jvm'); assert d[:8] == b'MCDC001\x00', d[:8]
        rawlen, clen = struct.unpack_from('<II', d, 8); assert clen == len(d) - 16
        arc = zlib.decompress(d[16:], -15); assert len(arc) == rawlen
        return x.unpack_archive(arc)

    def set_jvm_members(self, members):
        arc = x.archive(members)
        co = zlib.compressobj(9, zlib.DEFLATED, -15); c = co.compress(arc) + co.flush()
        d = b'MCDC001\x00' + struct.pack('<II', len(arc), len(c)) + c
        self.set_raw('p-jvm', d)
        assert self.jvm_members() == members

    # ---- p-ppmd (PP7P01 records; js_all is PPMd7 coded MCXZ archive)
    @staticmethod
    def _records(packed):
        assert packed[:8] == b'PP7P01\x00\x00'; count = struct.unpack_from('<I', packed, 8)[0]; pos = 12; out = []
        for _ in range(count):
            start = pos; nl, order, mem, raw_len, plen = struct.unpack_from('<HBBII', packed, pos); pos += 12
            name = packed[pos:pos + nl]; pos += nl
            out.append((name, order, mem, raw_len, packed[pos:pos + plen], packed[start:pos + plen])); pos += plen
        assert pos == len(packed)
        return out

    def _ppmd_decode(self, payload, order, mem, raw_len):
        boot0 = self.boot_slots()[0]
        with tempfile.TemporaryDirectory() as td:
            open(os.path.join(td, 'boot-0.bin'), 'wb').write(boot0)
            src = open(os.path.join(HERE, 'decode-wasm.cjs')).read()
            open(os.path.join(td, 'dec.cjs'), 'w').write(src)
            open(os.path.join(td, 'in.ppmd'), 'wb').write(payload)
            open(os.path.join(td, 'meta.json'), 'w').write(json.dumps(dict(order=order, mem=mem, rawLen=raw_len)))
            subprocess.run([NODE, os.path.join(td, 'dec.cjs'), os.path.join(td, 'in.ppmd'), os.path.join(td, 'meta.json'), os.path.join(td, 'out.bin')], check=True, stdout=subprocess.DEVNULL)
            return open(os.path.join(td, 'out.bin'), 'rb').read()

    def js_all_members(self):
        recs = self._records(self.raw('p-ppmd'))
        r = [r for r in recs if r[0] == b'js_all']; assert len(r) == 1
        _, order, mem, raw_len, payload, _ = r[0]
        return x.unpack_archive(self._ppmd_decode(payload, order, mem, raw_len))

    def set_js_all_members(self, members):
        packed = self.raw('p-ppmd'); recs = self._records(packed)
        new = bytearray(packed[:12]); arc = x.archive(members)
        for name, order, mem, raw_len, payload, complete in recs:
            if name != b'js_all': new += complete; continue
            with tempfile.TemporaryDirectory() as td:
                open(os.path.join(td, 'a.bin'), 'wb').write(arc)
                subprocess.run([PPMD_EXE, 'e', os.path.join(td, 'a.bin'), os.path.join(td, 'a.ppmd'), str(order), str(mem)], check=True, stdout=subprocess.DEVNULL)
                enc = open(os.path.join(td, 'a.ppmd'), 'rb').read()
            assert self._ppmd_decode(enc, order, mem, len(arc)) == arc
            new += struct.pack('<HBBII', len(name), order, mem, len(arc), len(enc)) + name + enc
        self.set_raw('p-ppmd', bytes(new))

    # ---- consistency + write
    def refresh_hashes(self, engine_key=None):
        """Recompute webcraft-ota-hashes for every chunk and the cache key (sha256(rest+ppmd+limg+jvm)[:16])."""
        hashes = self.ota_hashes()
        for cid in hashes:
            if cid in self.spans: hashes[cid] = hashlib.sha256(self.raw(cid)).hexdigest()
        self.set_meta('webcraft-ota-hashes', json.dumps(hashes, separators=(',', ':')))
        h = hashlib.sha256()
        for cid in ('p-rest', 'p-ppmd', 'p-limg', 'p-jvm'): h.update(self.raw(cid))
        eng, _, variant = self.meta('minecraft-cache-key').split('_')
        eng = engine_key or eng
        self.set_meta('minecraft-cache-key', '%s_%s_%s' % (eng, h.hexdigest()[:16], variant))
        b = self.meta('minecraft-build'); self.set_meta('minecraft-build', re.sub(r'engine [0-9a-f]+', 'engine ' + eng[:12], b))

    def write(self, out):
        edits = []  # (start, end, bytes)
        for cid, b in self.new_bodies.items():
            s, e, _ = self.spans[cid]; edits.append((s, e, b))
        for i, b in self.new_inline.items():
            s, e = self.inline[i]; edits.append((s, e, b))
        for name, value in self.meta_changes.items():
            m = re.search(rb'(<meta name="' + re.escape(name.encode()) + rb'" content=")([^"]*)(")', self.data[:200000])
            assert m, name
            edits.append((m.start(2), m.end(2), html.escape(value, quote=True).replace('&#x27;', "'").encode()))
        edits.sort()
        for a, b in zip(edits, edits[1:]): assert a[1] <= b[0]
        with open(out, 'wb') as f:
            pos = 0
            for s, e, b in edits:
                f.write(self.data[pos:s]); f.write(b); pos = e
            f.write(self.data[pos:])
        return out
