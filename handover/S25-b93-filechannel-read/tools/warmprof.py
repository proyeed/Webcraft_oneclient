"""S24: cold start, then a warm start on the SAME profile (browser storage kept), DevTools closed in both.
Based on S23 nocdp.py. Phase 1: seed 140 jars + stand-ins jar, start chrome.exe on HTML for COLD s, end the Chrome tree this
script started (taskkill /T /F on its own pid), copy chrome_debug.log to logs/TAG-cold.chrome_debug.log.
Phase 2: start chrome.exe again on the same --user-data-dir for WARM s, same end, logs/TAG-warm.chrome_debug.log.
Prints, per phase, every SmartSearch / OneConfig Search / S2-moddata line with seconds after that phase's Chrome start,
the lobby time, and the reload / Compose / WebGPU failure counts. Profile deleted at the end.
usage: warmprof.py TAG HTML [COLD=330] [WARM=220]   (warm phase: --remote-debugging-port 9424, Profiler domain only, 55-205 s, 250 us; logs/TAG-warm.cpuprofile)"""
import sys, time, shutil, subprocess, re
from pathlib import Path
S = Path(__file__).resolve().parent.parent
tag, html = sys.argv[1], Path(sys.argv[2]).resolve()
cold = int(sys.argv[3]) if len(sys.argv) > 3 else 330; warm = int(sys.argv[4]) if len(sys.argv) > 4 else 220
prof = S / ('prof-' + tag); shutil.rmtree(prof, ignore_errors=True)
CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
ARGS = ['--allow-file-access-from-files', '--disable-dev-shm-usage', '--disable-background-networking', '--disable-extensions',
        '--disable-renderer-backgrounding', '--disable-background-timer-throttling', '--window-size=1016,780',
        '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost']
mods = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
jars = sorted(mods.glob('*.jar')) + [Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar')]
seed = S / 'tools' / 'seed.html'; seed.write_text('<!doctype html><title>seed</title>', encoding='utf-8')
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    ctx = pw.chromium.launch_persistent_context(str(prof), executable_path=CHROME, headless=False, args=ARGS)
    page = ctx.pages[0] if ctx.pages else ctx.new_page(); page.goto(seed.as_uri())
    page.evaluate('''async files=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const f of files){const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,'/config/mods/'+f.name);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close();localStorage.setItem('minecraft.webmods.hasJavaMods','1')}''',
                  [{'name': f.name, 'url': f.resolve().as_uri()} for f in jars])
    print('seeded', len(jars), 'jars', flush=True); ctx.close()
time.sleep(3)
logf = prof / 'chrome_debug.log'
import asyncio, json, urllib.request
async def profrun(t1, T0=55, T1=205, IV=250):
    import websockets
    ws_url = None
    while time.time() - t1 < 30 and not ws_url:
        try:
            for t in json.load(urllib.request.urlopen('http://127.0.0.1:9424/json', timeout=2)):
                if t.get('type') == 'page' and 'html' in t.get('url', ''): ws_url = t['webSocketDebuggerUrl']
        except Exception: pass
        await asyncio.sleep(0.5)
    print('target', ws_url, flush=True)
    await asyncio.sleep(max(0, T0 - (time.time() - t1)))
    async with websockets.connect(ws_url, max_size=2**31) as ws:
        n = [0]
        async def call(method, params=None):
            n[0] += 1; i = n[0]; await ws.send(json.dumps({'id': i, 'method': method, 'params': params or {}}))
            while True:
                m = json.loads(await ws.recv())
                if m.get('id') == i: return m
        await call('Profiler.enable'); await call('Profiler.setSamplingInterval', {'interval': IV}); await call('Profiler.start')
        print('profiler started at %.1f s' % (time.time() - t1), flush=True)
        await asyncio.sleep(max(0, T1 - (time.time() - t1)))
        r = await call('Profiler.stop'); print('profiler stopped at %.1f s' % (time.time() - t1), flush=True)
        json.dump(r['result']['profile'], open(S / 'logs' / (tag + '-warm.cpuprofile'), 'w'))
        await call('Profiler.disable')
PAT = re.compile(r'SmartSearch|OneConfig/Search|S2-moddata|Keeping the search|smartsearch-db|Reloading ResourceManager')
def hms(l):
    m = re.match(r'\[\d+:\d+:\d{4}/(\d\d)(\d\d)(\d\d\.\d+)', l)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else None
def phase(name, secs, dbg=False):
    p = subprocess.Popen([CHROME, '--user-data-dir=' + str(prof), '--enable-logging', '--v=0', '--log-level=0', '--no-first-run',
                          '--no-default-browser-check'] + (['--remote-debugging-port=9424', '--remote-allow-origins=*'] if dbg else []) + ARGS + [html.as_uri()])
    lt = time.localtime(); t0 = lt.tm_hour * 3600 + lt.tm_min * 60 + lt.tm_sec + (time.time() % 1)
    print('[%s] started chrome pid %d at %s' % (name, p.pid, time.strftime('%H:%M:%S')), flush=True)
    t1 = time.time()
    if dbg: asyncio.run(profrun(t1))
    time.sleep(max(0, secs - (time.time() - t1)))
    subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True); time.sleep(4)
    txt = logf.read_text(encoding='utf-8', errors='replace') if logf.exists() else ''
    (S / 'logs' / ('%s-%s.chrome_debug.log' % (tag, name))).write_text(txt, encoding='utf-8')
    lobby = None
    for l in txt.splitlines():
        t = hms(l)
        rel = (t - t0 + (86400 if t is not None and t < t0 - 60 else 0)) if t is not None else -1
        if lobby is None and '[B93-7] screen -> ' in l and 'PolyPlusLobbyScreen' in l: lobby = rel
        if PAT.search(l) and 'Applied source' not in l:
            m = re.search(r'"(.*)", source', l); print('[%s] %7.1f %s' % (name, rel, (m.group(1) if m else l)[:260]))
    print('[%s] lobby screen %s s after chrome start' % (name, '%.1f' % lobby if lobby is not None else 'none'))
    for k in ('Reloading ResourceManager', 'Resource reload failed, restoring', 'Compose scene for PolyPlusLobbyScreen failed', 'WebGPU failed'):
        print('[%s] %-45s %d' % (name, k, txt.count(k)))
    print('[%s] log lines %d' % (name, len(txt.splitlines())), flush=True)
    logf.unlink(missing_ok=True)
phase('cold', cold)
phase('warm', warm, True)
shutil.rmtree(prof, ignore_errors=True); print('profile deleted', not prof.exists())
