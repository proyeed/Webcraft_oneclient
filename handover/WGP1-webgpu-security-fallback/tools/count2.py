"""WGP1: per page load of a run's console log: page, graphics line, 'is not for mods' count, [WGP1] lines,
B93-19 gpu lines (backend + submitted frames), last B93-12 view line (frames that drew to the canvas)."""
import sys, re
loads = []; cur = None
for ln in open(sys.argv[1], encoding='utf-8', errors='replace'):
    if ' navigated ' in ln and '.html' in ln and 'seed.html' not in ln:
        cur = dict(t=ln.split()[0], page=ln.rsplit('/', 1)[-1].strip(), gfx=[], nfm=0, wgp1=[], gpu_frames=0, gpu_backend=set(), view=''); loads.append(cur); continue
    if cur is None: continue
    if 'graphics: ' in ln: cur['gfx'].append(ln.split('graphics: ', 1)[1].strip()[:110])
    if 'is not for mods' in ln: cur['nfm'] += 1
    if '[WGP1]' in ln: cur['wgp1'].append(ln.split('[WGP1]', 1)[1].strip()[:90])
    m = re.search(r'\[B93-19\] gpu [\d.]+ s: backend (\w+).*frames \(submits\) (\d+)', ln)
    if m: cur['gpu_backend'].add(m.group(1)); cur['gpu_frames'] += int(m.group(2))
    if '[B93-12] view:' in ln: cur['view'] = ln.split('last ', 1)[-1].strip()[:120]
for i, l in enumerate(loads):
    print('load %d at %ss %s' % (i + 1, l['t'], l['page']))
    for g in l['gfx']: print('   graphics:', g)
    print('   "is not for mods" lines:', l['nfm'])
    for w in l['wgp1']: print('   [WGP1]', w)
    print('   B93-19 backend %s, frames submitted %d' % (sorted(l['gpu_backend']), l['gpu_frames']))
    print('   last view line:', l['view'])
