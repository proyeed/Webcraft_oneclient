"""S18: seconds from Chrome start (the 'started chrome pid N at HH:MM:SS' stdout line) to the first
'[B93-7] screen -> ...PolyPlusLobbyScreen' Console line in TAG.chrome_debug.log, plus the [S15] lobby-build task line and counts.
usage: lobbytime.py TAG [TAG...]"""
import sys, re
from pathlib import Path
L = Path(__file__).resolve().parent.parent / 'logs'
def secs(h, m, s): return int(h) * 3600 + int(m) * 60 + float(s)
for tag in sys.argv[1:]:
    raw = (L / (tag + '.stdout')).read_bytes(); out = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8', 'replace')
    m = re.search(r'started chrome pid \d+ at (\d\d):(\d\d):(\d\d)', out); t0 = secs(*m.groups())
    txt = (L / (tag + '.chrome_debug.log')).read_text(encoding='utf-8', errors='replace'); lobby = None; task = None
    for l in txt.splitlines():
        if lobby is None and '[B93-7] screen -> ' in l and 'PolyPlusLobbyScreen' in l:
            m = re.match(r'\[\d+:\d+:\d{4}/(\d\d)(\d\d)(\d\d\.\d+)', l); t = secs(*m.groups())
            lobby = t - t0 + (86400 if t < t0 else 0)
        if '[S15] long browser task' in l and 'naiveInitializeData' in l: task = re.search(r'at least ([\d.]+ s from [\d.]+ s)', l).group(1)
    print('%-8s lobby screen %.1f s after chrome start | lobby-build task %s | reloads %d | reload failed %d | compose failed %d | WebGPU failed %d'
          % (tag, lobby or -1, task, txt.count('Reloading ResourceManager'), txt.count('Resource reload failed'),
             txt.count('Compose scene for PolyPlusLobbyScreen failed'), txt.count('WebGPU failed')))

