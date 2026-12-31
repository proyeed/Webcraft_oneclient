r"""E7: real 26.3 port of PolyCompose's GlDeviceAccessor and its one caller RenderTargetFbo.

26.3 moved the OpenGL backend from com/mojang/blaze3d/opengl to com/mojang/renderpearl/backend/opengl. The classes
PolyCompose names there (GlDevice, DirectStateAccess, FrameBufferCache, FrameBufferAttachment, GlTexture) keep the
members it uses (directStateAccess(), frameBufferCache(), getFbo(DSA, List, FBA), glId()), checked with javap on the
26.3 engine classes. Only these two PolyCompose classes are changed, by renaming those five class names in their
constant pools (slash and dotted forms), so no other mod's references move (the conductor's 02:38 ruling: no global
relocation). GlDeviceAccessor matters because mixins.polycompose.json is required: its prepare failure
("@Mixin target com.mojang.blaze3d.opengl.GlDevice was not found") stops Mixin preparing the other 12 plugin mixins.
Writes ET\ports-extra\E7-GlDeviceAccessor.json and E7-RenderTargetFbo.json in the source-port format
({original, ported, length, name}).
"""
import base64, json, struct, sys
from pathlib import Path

PC = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A2\x\pc\org\polyfrost\compose\minecraft')
OUT = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\ports-extra')
NAMES = ['GlDevice', 'DirectStateAccess', 'FrameBufferCache', 'FrameBufferAttachment', 'GlTexture']
OLD, NEW = 'com/mojang/blaze3d/opengl/', 'com/mojang/renderpearl/backend/opengl/'


def rename(s):
    for n in NAMES:
        for sep in ('/', '.'):
            o, w = OLD.replace('/', sep) + n, NEW.replace('/', sep) + n
            # only whole class names: the next character must not continue an identifier
            i = 0
            while True:
                i = s.find(o, i)
                if i < 0: break
                j = i + len(o)
                if j < len(s) and (s[j].isalnum() or s[j] in '_$'):
                    i = j; continue
                s = s[:i] + w + s[j:]; i += len(w)
    return s


def port(data):
    assert data[:4] == b'\xca\xfe\xba\xbe'
    n = struct.unpack('>H', data[8:10])[0]
    out, p, i, changed = bytearray(data[:10]), 10, 1, 0
    while i < n:
        tag = data[p]
        if tag == 1:
            ln = struct.unpack('>H', data[p + 1:p + 3])[0]
            raw = data[p + 3:p + 3 + ln]
            # modified UTF-8 kept byte for byte: latin-1 maps each byte to one char, and the names replaced are ASCII
            s = raw.decode('latin-1')
            t = rename(s)
            if t != s: changed += 1
            b = t.encode('latin-1')
            out += bytes([1]) + struct.pack('>H', len(b)) + b
            p += 3 + ln
        else:
            size = {3: 4, 4: 4, 5: 8, 6: 8, 7: 2, 8: 2, 9: 4, 10: 4, 11: 4, 12: 4, 15: 3, 16: 2, 17: 4, 18: 4, 19: 2, 20: 2}[tag]
            out += data[p:p + 1 + size]
            p += 1 + size
            if tag in (5, 6): i += 1
        i += 1
    out += data[p:]
    return bytes(out), changed


ENTRIES = [
    ('mixin/blaze3d/GlDeviceAccessor.class', 'E7-GlDeviceAccessor.json',
     'PolyCompose: GlDeviceAccessor targets the 26.3 OpenGL backend com/mojang/renderpearl/backend/opengl/GlDevice and returns its DirectStateAccess/FrameBufferCache (26.2 com/mojang/blaze3d/opengl)'),
    ('render/RenderTargetFbo.class', 'E7-RenderTargetFbo.json',
     'PolyCompose: RenderTargetFbo uses the 26.3 OpenGL backend classes (DirectStateAccess, FrameBufferCache.getFbo, FrameBufferAttachment, GlTexture.glId) through the ported GlDeviceAccessor'),
]
OUT.mkdir(exist_ok=True)
for src, dst, name in ENTRIES:
    orig = (PC / src).read_bytes()
    new, changed = port(orig)
    left = [x for x in (OLD + n for n in NAMES) if x.encode() in new]
    print(src, 'utf8 entries changed', changed, 'old names left', left, 'bytes', len(orig), '->', len(new))
    if not changed or left: sys.exit('port did not apply: ' + src)
    (OUT / dst).write_text(json.dumps({'original': base64.b64encode(orig).decode(), 'ported': base64.b64encode(new).decode(),
                                       'length': len(orig), 'name': name}), encoding='utf-8')
