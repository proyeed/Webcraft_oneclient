"""S18 (copy of S17 nocdp.py): cold start with NO DevTools client attached while the game runs (as a player's Chrome with DevTools closed).
1) Playwright seeds the 140 jars + stand-ins jar into a fresh profile on tools/seed.html (the game page is not opened), then closes.
2) chrome.exe is started directly (no --remote-debugging, no Playwright) on the build with --enable-logging, so Console lines go to
   <profile>/chrome_debug.log. After SECS seconds the Chrome tree this script started is ended (taskkill /T on its own pid).
3) Prints the [S15] long-task lines, the first PolyPlusLobbyScreen frame line and counts; copies the log to logs/TAG.chrome_debug.log.
usage: nocdp.py TAG HTML [SECS=240]   (headed window, same flags as the harness)"""
import sys, os, json, time, shutil, subprocess, re
from pathlib import Path
S = Path(__file__).resolve().parent.parent
tag, html = sys.argv[1], Path(sys.argv[2]).resolve(); secs = int(sys.argv[3]) if len(sys.argv) > 3 else 240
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
                      '--no-default-browser-check'] + ARGS + [html.as_uri()])
t0 = time.time(); print('started chrome pid', p.pid, 'at', time.strftime('%H:%M:%S'), flush=True)
time.sleep(secs)
subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True); time.sleep(3)
txt = logf.read_text(encoding='utf-8', errors='replace') if logf.exists() else ''
shutil.copy(logf, S / 'logs' / (tag + '.chrome_debug.log')) if logf.exists() else None
for l in txt.splitlines():
    if '[S15] long browser task' in l or '[S17]' in l or '[S18' in l or '[S19' in l or '[S20' in l or '[S21' in l or 'Reloading ResourceManager' in l or ('PolyPlusLobbyScreen' in l and 'frame' in l and 'screen=' in l):
        m = re.search(r'"(.*)", source', l); print((m.group(1) if m else l)[:330])
for k in ('Reloading ResourceManager', 'Resource reload failed, restoring', 'Compose scene for PolyPlusLobbyScreen failed', 'WebGPU failed'):
    print('%-45s %d' % (k, txt.count(k)))
print('log lines', len(txt.splitlines()))
shutil.rmtree(prof, ignore_errors=True); print('profile deleted', not prof.exists())



