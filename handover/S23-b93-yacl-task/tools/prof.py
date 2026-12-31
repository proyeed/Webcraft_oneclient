"""S20: cold start like nocdp.py, but with a remote-debugging port; only the Profiler domain is used (no Runtime/Debugger
enable), from T0 to T1 seconds after Chrome start, sampling every INTERVAL us. Saves logs/TAG.cpuprofile.
usage: prof.py TAG HTML [T0=45] [T1=115] [INTERVAL=200] [SECS=130]"""
import sys, os, json, time, shutil, subprocess, re, asyncio, urllib.request
from pathlib import Path
S = Path(__file__).resolve().parent.parent
tag, html = sys.argv[1], Path(sys.argv[2]).resolve()
T0 = float(sys.argv[3]) if len(sys.argv) > 3 else 45; T1 = float(sys.argv[4]) if len(sys.argv) > 4 else 115
IV = int(sys.argv[5]) if len(sys.argv) > 5 else 200; secs = int(sys.argv[6]) if len(sys.argv) > 6 else 130
PORT = 9391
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
p = subprocess.Popen([CHROME, '--user-data-dir=' + str(prof), '--enable-logging', '--v=0', '--log-level=0', '--no-first-run',
                      '--no-default-browser-check', '--remote-debugging-port=%d' % PORT, '--remote-allow-origins=*'] + ARGS + [html.as_uri()])
t0 = time.time(); print('started chrome pid', p.pid, 'at', time.strftime('%H:%M:%S'), flush=True)
import websockets


async def prof_run():
    ws_url = None
    while time.time() - t0 < 30 and not ws_url:
        try:
            for t in json.load(urllib.request.urlopen('http://127.0.0.1:%d/json' % PORT, timeout=2)):
                if t.get('type') == 'page' and 'webcraft' in t.get('url', ''): ws_url = t['webSocketDebuggerUrl']
        except Exception: pass
        await asyncio.sleep(0.5)
    print('target', ws_url, flush=True)
    await asyncio.sleep(max(0, T0 - (time.time() - t0)))
    async with websockets.connect(ws_url, max_size=2**31) as ws:
        n = [0]
        async def call(method, params=None):
            n[0] += 1; i = n[0]; await ws.send(json.dumps({'id': i, 'method': method, 'params': params or {}}))
            while True:
                m = json.loads(await ws.recv())
                if m.get('id') == i: return m
        await call('Profiler.enable'); await call('Profiler.setSamplingInterval', {'interval': IV}); await call('Profiler.start')
        print('profiler started at %.1f s' % (time.time() - t0), flush=True)
        await asyncio.sleep(max(0, T1 - (time.time() - t0)))
        r = await call('Profiler.stop'); print('profiler stopped at %.1f s' % (time.time() - t0), flush=True)
        json.dump(r['result']['profile'], open(S / 'logs' / (tag + '.cpuprofile'), 'w'))
        await call('Profiler.disable')
asyncio.run(prof_run())
time.sleep(max(0, secs - (time.time() - t0)))
subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True); time.sleep(3)
txt = logf.read_text(encoding='utf-8', errors='replace') if logf.exists() else ''
shutil.copy(logf, S / 'logs' / (tag + '.chrome_debug.log')) if logf.exists() else None
for l in txt.splitlines():
    if '[S15] long browser task' in l or '[S2' in l and '[S2-' not in l or 'Reloading ResourceManager' in l or ('PolyPlusLobbyScreen' in l and 'frame' in l and 'screen=' in l):
        m = re.search(r'"(.*)", source', l); print((m.group(1) if m else l)[:330])
for k in ('Reloading ResourceManager', 'Resource reload failed, restoring', 'Compose scene for PolyPlusLobbyScreen failed', 'WebGPU failed'):
    print('%-45s %d' % (k, txt.count(k)))
shutil.rmtree(prof, ignore_errors=True); print('profile deleted', not prof.exists())
