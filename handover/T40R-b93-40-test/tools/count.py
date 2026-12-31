r"""T25 count.py TAG [TAG...]: the numbers VERDICT.md needs, from logs\TAG.stdout and logs\TAG.console.log."""
import re, sys, json
from pathlib import Path
import os
L = Path(os.environ.get('T25_LOGS') or Path(__file__).resolve().parent.parent / 'logs')
PAT = ['Compose scene for PolyPlusLobbyScreen failed', 'without a good frame in between; closing it', 'The UI hit a rendering error',
       'minecraft - Resource reload failed', 'JVM loop time budget exceeded', 'Failed to authenticate with Mojang',
       'Reconnecting to PolyPlus WebSocket', 'was started on the render thread', 'Mojang rejected this session', 'Ticking entity',
       'lost connection', 'WebGPU failed', 'device lost', 'RENDERER CRASH', 'construction failed', 'Repeated startup', 'CoroutinesInternalError', '[S19] x_fsKind', '[S19] engine answered', '[T27snap]', '[S20] path chain', '[S21] hooked-method wrapper', 'Immutable', 'copyOf', 'ClassCastException',
       'Deque is too big', 'Critical', 'Compose scene', 'Offline sandbox', '[S3-leaf] SUSPEND', 'Polytone: 50x', '[sync XHR]', 'NET3', 'NET4',
       'Resource reload failed', '[T36card]', '[S32] hooked-method wrapper', '[S33] String.replace', '[PX1]', 'polyplus', 'Tesselating block in world', 'FRAME LOOP STOPPED', 'is not for mods', 'did not load', "lobby can't run", 'graphics backend', 'WebGL2 context lost', 'Failed to prepare the custom main menu panorama', 'frame attempt', '[WGP1]', '[FRZ2]', 'graphics: ', 'Disconnected', 'disconnect', 'Symbol(javaException)', 'reloading with WebGL2', 'getTextureManager', 'Boolean.booleanValue', '[mods] SCN1', 'windowState=minimized', 'WebGL2 forced', 'Soft-stub', 'scn-net', '[B93-9] tab hidden', '[mods] LATCH1: CountDownLatch runs as', 'CountDownLatch.await', 'Custom main menu panorama loaded', 'gave up after 30', '[S11] stall']
for tag in sys.argv[1:]:
    co = (L / (tag + '.console.log')).read_text(encoding='utf-8', errors='replace').splitlines()
    for l in co:  # T36: countdown, 790 card, compile-cache reuse, CMP2 Polydium value, Start-up took
        if any(k in l for k in ('[T36cd]', '[T36card]', '[S14] compile cache', 'SODIUM_PREFIXED_WRITER', 'Start-up took', '[T36fr]', 't36bg', 'is not for mods', 'FRAME LOOP STOPPED')): print('  T36 ' + l.strip()[:260])
for tag in sys.argv[1:]:
    so = (L / (tag + '.stdout')).read_text(encoding='utf-8', errors='replace').splitlines()
    co = (L / (tag + '.console.log')).read_text(encoding='utf-8', errors='replace').splitlines()
    print('==', tag, 'console lines', len(co))
    t_reload = None
    for l in so:
        if re.match(r'\s*[\d.]+ (UNTIL|STARTUP|CLICKTO|NEED|SOAK|STAY|WATCHER|RESULT|WEBSOCKET)', l) or 'WATCHER' in l or 'reloaded' in l:
            print('  ' + l.strip()[:230])
        m = re.match(r'\s*([\d.]+) REPL reload', l)
        if m and t_reload is None: t_reload = float(m.group(1))
    def ts(l):
        m = re.match(r'\s*([\d.]+) ', l); return float(m.group(1)) if m else None
    pre = [l for l in co if t_reload is None or (ts(l) or 0) < t_reload]
    print('  reload step at', t_reload)
    print('  before F5: Reloading ResourceManager', sum('Reloading ResourceManager' in l for l in pre), '| navigated', sum(' navigated ' in l for l in pre))
    print('  whole run: Reloading ResourceManager', sum('Reloading ResourceManager' in l for l in co), '| navigated', sum(' navigated ' in l for l in co))
    for p in PAT: print('  %-48s %d' % (p, sum(p in l for l in co)))
    for l in co:
        if '[T27snap]' in l or '[STJ1]' in l or '[FRZ1] stbtt_GetGlyphSDF: 282' in l or 'A11/S8' in l: print('  ' + l.strip()[:220])
    # FPS and renderer memory per phase (MEM lines carry the phase label)
    ph = {}
    last = None
    for l in so:
        m = re.search(r'MEM \S+\t\d+\t(\w+)\t.*rendererMB=(\d+)', l)
        if m: last = m.group(1); ph.setdefault(last, {'mb': [], 'fps': []})['mb'].append(int(m.group(2))); continue
        m = re.search(r'(?:RAF-FPS|^\s*[\d.]+ FPS) ([\d.]+)', l)
        if m and last: ph[last]['fps'].append(float(m.group(1)))
    for k, v in ph.items():
        f, mb = v['fps'], v['mb']
        print('  phase %-6s n=%d FPS %s renderer MB %s' % (k, len(mb), ('%.1f-%.1f' % (min(f), max(f))) if f else '-', ('%d-%d' % (min(mb), max(mb))) if mb else '-'))
    for l in so:
        if 'live' in l and 'PROBE' in l: print('  ' + re.sub(r'"err:[^,]*,\s*', '', l.strip())[:200])
        if '"screen": "' in l and ('OneConfigUIScreen' in l or 'OptionsScreen' in l): print('  ' + l.strip()[:150])
