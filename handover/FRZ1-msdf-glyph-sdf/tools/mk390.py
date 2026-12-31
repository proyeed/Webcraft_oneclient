"""Generates FRZ1-msdf-glyph-sdf\\recipes\\390-FRZ1-standins-fast-sdf.json and checks it on a built translator.
Recipe 390 runs after recipe 260 (B93-10-bundle-awt-standins) and swaps the stand-ins jar 260 embeds (P1-preview,
sha256 2DEB14B3...) for FRZ1's jar (same classes except STBTruetype, whose stbtt_GetGlyphSDF is the fast stb-exact port).
It also updates 260's console line to name the new sha256 and size.
Usage: python mk390.py [built js_translator.js to check, one or more]"""
import base64, hashlib, json, os, sys
HO = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
F = HO + r'\FRZ1-msdf-glyph-sdf'
old = open(HO + r'\P1-preview\webcraft-awt-standins.jar', 'rb').read()
new = open(F + r'\webcraft-awt-standins.jar', 'rb').read()
osha, nsha = hashlib.sha256(old).hexdigest().upper(), hashlib.sha256(new).hexdigest().upper()
assert osha.startswith('2DEB14B3'), osha
ob, nb = base64.b64encode(old).decode(), base64.b64encode(new).decode()
A1 = 'var s="' + ob + '"'
R1 = 'var s="' + nb + '"'
A2 = 'webcraft-awt-standins.jar, sha256 ' + osha[:16] + '..., ' + str(len(old)) + ' bytes)'
R2 = 'webcraft-awt-standins.jar, sha256 ' + nsha[:16] + '..., ' + str(len(new)) + ' bytes; FRZ1 fast stbtt_GetGlyphSDF)'
rec = [{"id": "FRZ1-standins-fast-sdf-jar", "target": "jvm:js_translator.js", "anchor": A1, "replacement": R1, "count": 1},
       {"id": "FRZ1-standins-fast-sdf-log", "target": "jvm:js_translator.js", "anchor": A2, "replacement": R2, "count": 1}]
os.makedirs(F + r'\recipes', exist_ok=True)
p = F + r'\recipes\390-FRZ1-standins-fast-sdf.json'
json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1)
print('wrote', p, os.path.getsize(p), 'old jar', osha[:16], len(old), '-> new jar', nsha[:16], len(new))
for t in sys.argv[1:]:
    s = open(t, encoding='utf-8', errors='replace').read()
    c = [s.count(e['anchor']) for e in rec]
    out = s
    for e in rec: out = out.replace(e['anchor'], e['replacement'])
    # the swapped base64 must decode to FRZ1's jar exactly
    i = out.index('var s="' + nb[:64]); j = out.index('"', i + 7)
    ok = base64.b64decode(out[i + 7:j]) == new
    print(t, 'anchors', c, 'after: new jar decodes exactly' if ok else 'after: MISMATCH', 'old b64 left', out.count(ob))
