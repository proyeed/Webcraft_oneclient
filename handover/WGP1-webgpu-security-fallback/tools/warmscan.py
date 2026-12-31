"""WGP1: in every test console log of the last 2 days, list each page load (navigated/load line) with its boot kind
(warm-boot hit / cold) and graphics line, to see if any warm boot ever started on WebGPU."""
import glob, os, time, re
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
for f in glob.glob(H + r'\*\logs\*.console.log'):
    if time.time() - os.path.getmtime(f) > 2 * 86400: continue
    loads = []; cur = None
    with open(f, encoding='utf-8', errors='replace') as fh:
        for ln in fh:
            if ' navigated ' in ln and '.html' in ln and 'seed.html' not in ln:
                cur = {'url': ln.split(' navigated ', 1)[1].strip()[-60:], 'boot': '?', 'gfx': '?', 'cf': ''}; loads.append(cur)
            elif cur is None: continue
            elif 'warm-boot hit' in ln: cur['boot'] = 'warm'
            elif 'graphics: ' in ln and cur['gfx'] == '?': cur['gfx'] = ln.split('graphics: ', 1)[1].strip()[:90]
            elif 'construction failed' in ln and not cur['cf']: cur['cf'] = ln.strip()[-160:]
    if any(l['boot'] == 'warm' for l in loads):
        print(f.replace(H, ''))
        for l in loads: print('   ', l['boot'], '|', l['gfx'], '|', l['cf'], '|', l['url'])
