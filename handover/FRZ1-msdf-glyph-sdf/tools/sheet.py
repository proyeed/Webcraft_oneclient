"""Draws SdfDump files side by side as SDF grey images for a few glyphs (font 0 = sfpro_display.otf).
Usage: python sheet.py out.png label=file.bin ..."""
import struct, sys
from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('\\', 1)[0])

def read(p):
    d = open(p, 'rb').read(); o, g = 0, {}
    while o < len(d):
        f, cp, w, h, x, y = struct.unpack_from('>6i', d, o); o += 24
        g[(f, cp)] = (w, h, d[o:o + w * h]); o += w * h
    return g

out, sets = sys.argv[1], [a.split('=', 1) for a in sys.argv[2:]]
cps = [ord(c) for c in 'HOag8@S']
rows = [(lab, read(p)) for lab, p in sets]
cw, ch = 170, 190
img = Image.new('L', (cw * len(cps) + 90, ch * len(rows)), 40)
dr = ImageDraw.Draw(img)
for r, (lab, g) in enumerate(rows):
    dr.text((4, r * ch + 4), lab, fill=255)
    for c, cp in enumerate(cps):
        w, h, px = g[(0, cp)]
        if w: img.paste(Image.frombytes('L', (w, h), px), (90 + c * cw, r * ch))
img.save(out); print('wrote', out, img.size)
