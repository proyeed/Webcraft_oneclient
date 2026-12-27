r"""Scan Chrome profile Local Storage leveldb files (raw bytes, no leveldb library) for the resourcePacks line of
Webcraft's options.txt (stored under localStorage key 'mc:/options.txt'). Prints each distinct resourcePacks value with
the file it came from, and whether it lists any __mcweb_mod_ pack. usage: scan_ls.py <dir> [<dir> ...]"""
import sys, os, re
seen = {}
for root in sys.argv[1:]:
    for dp, _, fs in os.walk(root):
        if not dp.endswith('leveldb'): continue
        for f in fs:
            if not (f.endswith('.log') or f.endswith('.ldb')): continue
            b = open(os.path.join(dp, f), 'rb').read()
            for enc, pat in (('latin1', rb'resourcePacks:\[[^\]]{0,20000}\]'), ('utf16', 'resourcePacks:['.encode('utf-16-le'))):
                if enc == 'latin1':
                    for m in re.finditer(pat, b):
                        v = m.group(0).decode('latin1')
                        seen.setdefault(v, set()).add(os.path.join(dp, f))
                else:
                    i = 0
                    while True:
                        i = b.find(pat, i)
                        if i < 0: break
                        j = b.find(']'.encode('utf-16-le'), i)
                        v = b[i:j + 2].decode('utf-16-le', 'replace') if j > 0 else ''
                        seen.setdefault(v, set()).add(os.path.join(dp, f)); i += 2
for v, where in seen.items():
    mods = re.findall(r'__mcweb_mod_[\w.-]+', v)
    print('entries', v.count(',') + 1, 'mcweb packs', len(mods), sorted(set(mods))[:6])
    print('   in', sorted(where)[:3])
print(len(seen), 'distinct values')
