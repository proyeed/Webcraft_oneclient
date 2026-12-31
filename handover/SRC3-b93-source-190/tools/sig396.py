import gzip
S = bytes([35,237,148,10,65,172,2,78,13,1,35,134,147,5,65,2,72,13,1])
def count(u, v):
    pat = bytearray(S); pat[5], pat[6] = v
    pat = bytes(pat); c = 0; i = u.find(pat); at = []
    while i >= 0: at.append(i); i = u.find(pat, i + 1)
    return at
R = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload\src\p-engine-wasm.bin'
for nm, p in (('release (RLD1 dump)', R), ('src classes263m', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\wasm-gc\classes263m.wasm'), ('src classes263', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\wasm-gc\classes263.wasm')):
    u = open(p, 'rb').read()
    if u[:2] == b'\x1f\x8b': u = gzip.decompress(u)
    print(nm, len(u), 'sig(300)', count(u, (0xac, 2)), 'sig(patched)', count(u, (0x80, 0)), 'const300+ge_s+br_if', u.count(bytes([65,172,2,78,13,1])))
