"""All asset paths (svg/png) PolyPlus source names, and whether the jar has them."""
import os, re, zipfile
SRC = r'C:\Users\JJ\Desktop\OneClient_Decompile\decompiled_src\polyplus-2.4.1+26.2\src'
JAR = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar'
names = set(zipfile.ZipFile(JAR).namelist())
refs = {}
for root, _, fs in os.walk(SRC):
    for f in fs:
        if not f.endswith('.java'): continue
        t = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
        for m in re.findall(r'"((?:assets/)?[a-z0-9_]+/[a-z0-9_/\-\.]+\.(?:svg|png))"', t):
            refs.setdefault(m, set()).add(f)
miss = [r for r in refs if r not in names and ('assets/' + r) not in names]
print('refs', len(refs), 'missing in jar', len(miss))
for r in sorted(miss): print('  MISSING', r, sorted(refs[r])[:3])
import collections
print([r for r in sorted(refs) if 'mainmenu' in r][:80])
