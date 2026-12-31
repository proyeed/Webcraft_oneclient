r"""T39 an39.py TAG [lobby_from lobby_to]...: countdown accuracy, 'Start-up took' box time, and [LAG1] FPS with the OS
window state ([FPS2win], FPS2 section 5) from logs\TAG.console.log + logs\TAG.stdout. Run-relative seconds throughout."""
import re, sys
from pathlib import Path
import os
L = Path(os.environ['AN_LOGS']) if os.environ.get('AN_LOGS') else Path(__file__).resolve().parent.parent / 'logs'
tag = sys.argv[1]; ranges = [(float(a), float(b)) for a, b in zip(sys.argv[2::2], sys.argv[3::2])]
co = (L / (tag + '.console.log')).read_text(encoding='utf-8', errors='replace').splitlines()
so = (L / (tag + '.stdout')).read_text(encoding='utf-8', errors='replace').splitlines()
ts = lambda l: float(re.match(r'\s*([\d.]+)', l).group(1)) if re.match(r'\s*[\d.]+ ', l) else None
ready = [ts(l) for l in so if re.match(r'\s*[\d.]+ UNTIL \{"ready": true', l) and 'LobbyScreen' in l]
loads = [0.0] + [ts(l) for l in so if re.match(r'\s*[\d.]+ REPL reload$', l.strip()) or re.match(r'\s*[\d.]+ REPL reload\s*$', l)]
print('== %s  ready at %s  loads at %s' % (tag, ready, loads))
# countdown: each [T36cd] 'about M:SS left' against the next ready time
for i, r in enumerate(ready):
    lo = loads[i] if i < len(loads) else 0
    errs = []
    for l in co:
        t = ts(l)
        if t is None or not (lo <= t <= r) or '[T36cd]' not in l: continue
        m = re.search(r'about (\d+):(\d\d) left', l)
        if m:
            shown = int(m.group(1)) * 60 + int(m.group(2)); real = r - t; errs.append((t, shown, real, shown - real))
    comp = [l for l in co if lo <= (ts(l) or -1) <= r and 'Compiling mods' in l and '[T36cd]' in l]
    tcomp = ts(comp[-1]) if comp else lo
    after = [e for e in errs if e[0] > tcomp]
    print(' start %d (load %.1f, ready %.1f, last "Compiling mods" cd line %.1f): %d countdown lines, %d after compiling' % (i, lo, r, tcomp, len(errs), len(after)))
    if after:
        w = max(after, key=lambda e: abs(e[3]))
        print('   after compiling: max |shown-real| %.0f s at t=%.1f (shown %d s, real %.0f s); first %s; last %s' % (abs(w[3]), w[0], w[1], w[2],
              '%.1f:%d/%.0f' % after[0][:3], '%.1f:%d/%.0f' % after[-1][:3]))
        ups = [(a, b) for a, b in zip(after, after[1:]) if b[1] > a[1] + 2]
        print('   jumps back up (shown rises > 2 s between lines): %d %s' % (len(ups), ['%.1f %d->%d' % (b[0], a[1], b[1]) for a, b in ups][:6]))
    took = [l for l in co if lo <= (ts(l) or -1) <= r + 60 and '[T36cd]' in l and 'Start-up took' in l]
    if took:
        t1 = ts(took[0]); nxt = [l for l in co if (ts(l) or -1) > t1 and '[T36cd]' in l and 'Start-up took' not in l]
        print('   "Start-up took" first %.1f: %s; next cd line %s' % (t1, re.search(r'Start-up took [\d:]+', took[0]).group(0),
              (('%.1f (%.1f s later): ' % (ts(nxt[0]), ts(nxt[0]) - t1)) + nxt[0].split('text=')[-1][:60]) if nxt else 'none'))
# FPS per range with window state
ws = [(ts(l), re.search(r'windowState=(\S+) visibility=(\S+)', l).groups()) for l in co if '[FPS2win]' in l and 'windowState=' in l]
def state(t):
    s = [w for w in ws if w[0] <= t]; return s[-1][1] if s else ('?', '?')
for a, b in ranges:
    rows = []
    for l in co:
        t = ts(l)
        if t is None or not (a <= t <= b) or '[LAG1] 10s' not in l: continue
        m = re.search(r'browser frames (\d+) \(([\d.]+)/s\), canvas updates (\d+) \(([\d.]+)/s\)', l)
        if m: rows.append((t, float(m.group(2)), float(m.group(4)), state(t)))
    norm = [r for r in rows if r[3][0] == 'normal' and r[3][1] == 'visible']; mini = [r for r in rows if r[3][0] != 'normal']
    f = lambda rs, k: ('%.1f-%.1f avg %.1f' % (min(r[k] for r in rs), max(r[k] for r in rs), sum(r[k] for r in rs) / len(rs))) if rs else '-'
    print(' range %.0f-%.0f: %d LAG1 windows, %d normal+visible, %d not normal (%s)' % (a, b, len(rows), len(norm), len(mini), sorted(set(r[3] for r in mini))))
    print('   normal: browser frames/s %s | canvas updates/s %s' % (f(norm, 1), f(norm, 2)))
    low = [r for r in norm if r[2] < 10]
    if low: print('   normal windows under 10 canvas/s: %s' % ['%.1f:%.1f' % (r[0], r[2]) for r in low][:12])
