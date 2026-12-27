"""Task C6: scope C2's 96 added GPU relocations to Polydium's own classes.
Instead of a global relocation (webcraftGpuRelocations applies to every mod), each Polydium class that names one of the
26.2 classes in gpu-relocations-C-added.json gets a source-port entry whose constant pool names the 26.3 class instead
(slash form, dot form for string targets such as @Mixin(targets=...), and inside descriptors/signatures). Classes that
already have a C entry (ports\\C-entries.json, compiled against 26.3 names) are left to those entries.
Output: WC\\ports-extra-c6\\C6-polydium-relocated.json (reapply.py --ports entries)."""
import zipfile, json, base64, struct, os, re
W = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-C'
JAR = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar'
added = json.load(open(W + r'\gpu-relocations-C-added.json', encoding='utf-8'))
pairs = []
for old, new in added.items():
    pairs.append((old.encode(), new.encode()))
    pairs.append((old.replace('/', '.').encode(), new.replace('/', '.').encode()))
pairs.sort(key=lambda p: -len(p[0]))
NAMECH = re.compile(rb'[A-Za-z0-9_$]')


def remap_utf8(b):
    out = bytearray(); i = 0; changed = False
    while i < len(b):
        for old, new in pairs:
            if b.startswith(old, i):
                j = i + len(old)
                # whole name only: next byte must not continue a Java identifier (a nested '$X' or longer name)
                if j < len(b) and NAMECH.match(b[j:j + 1]):
                    continue
                out += new; i = j; changed = True
                break
        else:
            out.append(b[i]); i += 1
    return bytes(out), changed


def rewrite(cls):
    if cls[:4] != b'\xca\xfe\xba\xbe': return None
    n = struct.unpack('>H', cls[8:10])[0]
    out = bytearray(cls[:10]); p = 10; i = 1; changed = False
    while i < n:
        tag = cls[p]
        if tag == 1:
            ln = struct.unpack('>H', cls[p + 1:p + 3])[0]; s = cls[p + 3:p + 3 + ln]
            ns, ch = remap_utf8(s); changed |= ch
            out += bytes([1]) + struct.pack('>H', len(ns)) + ns; p += 3 + ln
        else:
            size = {3: 5, 4: 5, 5: 9, 6: 9, 7: 3, 8: 3, 9: 5, 10: 5, 11: 5, 12: 5, 15: 4, 16: 3, 17: 5, 18: 5, 19: 3, 20: 3}[tag]
            out += cls[p:p + size]; p += size
            if tag in (5, 6): i += 1
        i += 1
    out += cls[p:]
    return bytes(out) if changed else None


_POLY = None


def poly_originals():
    global _POLY
    if _POLY is None:
        z = zipfile.ZipFile(JAR)
        _POLY = {base64.b64encode(z.read(n)).decode() for n in z.namelist() if n.endswith('.class')}
    return _POLY


def scope_entry(e):
    """c-build hook: a port entry for a class of Polydium's jar (whatever its name: C2/C4 sources, D's v29 ports such as
    "26.3 RenderPearl calls: DhLodDepth") gets the same 26.3 names in its ported bytes. Other mods' entries are untouched."""
    if e['original'] not in poly_originals(): return e
    nb = rewrite(base64.b64decode(e['ported']))
    if nb is None: return e
    e = dict(e); e['ported'] = base64.b64encode(nb).decode(); return e


def main():
    # classes that have a Polydium port entry elsewhere (C entries, D's v29 ports) are scoped in place by c-build (scope_entry)
    have = {e['original'] for e in json.load(open(W + r'\ports\C-entries.json', encoding='utf-8'))}
    have |= {e['original'] for e in json.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\ports\000-v29-ports.json', encoding='utf-8'))
             if ' left out (' not in e['name']}  # D's real ports of Polydium classes are scoped in place; switch-offs are dropped in full builds
    z = zipfile.ZipFile(JAR); entries = []; skipped = []
    for name in sorted(z.namelist()):
        if not name.endswith('.class'): continue
        b = z.read(name); nb = rewrite(b)
        if nb is None: continue
        ob = base64.b64encode(b).decode()
        if ob in have: skipped.append(name); continue
        entries.append({'original': ob, 'ported': base64.b64encode(nb).decode(), 'length': len(b),
                        'name': 'Polydium: ' + name[:-6].rsplit('/', 1)[1] + ' names the 26.3 renderpearl GL/Vulkan backend classes '
                                '(com/mojang/blaze3d/{opengl,vulkan,util} -> com/mojang/renderpearl/backend/...; C2 relocations scoped to Polydium\'s jar)'})
    d = W + r'\ports-extra-c6'; os.makedirs(d, exist_ok=True)
    json.dump(entries, open(d + r'\C6-polydium-relocated.json', 'w'), indent=0)
    print('relocated classes', len(entries), 'scoped in place by c-build', len(skipped))
    for s in skipped: print('   in place:', s)


if __name__ == '__main__':
    main()
