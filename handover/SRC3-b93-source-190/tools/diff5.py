src = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py').read().split("JS = (")[0]
g = {}; exec(src, g); Html = g['Html']
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = Html(H + r'\B8-b93\build\stock-b93-ota.html'); b = Html(H + r'\SRC3-b93-source-190\build\src-b93-190-offline-sound.html')
for cid in ('p-engine', 'p-engine-classes', 'p-engine-table', 'p-engine-wasm', 'p-limg'):
    print(cid, s.raw(cid)[:12], b.raw(cid)[:12])
print('p-engine', s.raw('p-engine'), b.raw('p-engine'))
