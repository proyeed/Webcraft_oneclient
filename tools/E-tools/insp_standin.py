import zipfile, collections
W = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\'
z = zipfile.ZipFile(W + 'webcraft-A\\standins\\webcraft-awt-standins.jar')
ns = z.namelist(); print(len(ns))
c = collections.Counter('/'.join(n.split('/')[:3]) for n in ns); print(c.most_common(40))
print([n for n in ns if not n.endswith('.class')])
for n in ns:
    if n.endswith('.json'): print(n, z.read(n)[:800])
s = open(W + 'webcraft-A2\\a2-cycle.py', encoding='utf-8').read()
for k in ['standin', 'awt-standins']:
    i = s.find(k)
    if i >= 0: print('---', k); print(s[max(0, i - 1200):i + 1200])
