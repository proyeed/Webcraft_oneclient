import re
s = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-16-squish\x15L\jvm\js_translator.js', encoding='utf-8', errors='replace').read()
ns = re.findall(r'"name":"([^"]{0,400})"', s)
print('port names', len(ns))
for n in ns:
    if re.search(r'(?i)projection|perspective|aspect|viewport|\bfov\b|window size|framebuffer|resize|getWidth|getHeight', n):
        print(' -', n[:260])
