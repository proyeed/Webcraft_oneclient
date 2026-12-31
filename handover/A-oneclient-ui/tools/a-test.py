"""Task A lobby test. Usage: python a-test.py <html (name in con\\outputs, or full path)> <subset.json | --all> <tag>
Env: EXTRA_JARS=a.jar;b.jar   RELOADS=1 (page reloads after the first boot)   INTERACT=1 (mouse/keys on the menu)
     SEED_JSON={"/config/x": "localfile"}   WAIT=150 (seconds per boot)   SETTLE=25 (seconds after the screen is known)
Writes a full console log to logs\\<tag>.log and screenshots to shots\\<tag>-*.png.
Takes the shared browser lock (webcraft-goal\\locks\\browser.lock) for the whole run."""
import os, sys, json, time
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parent
outputs = root.parent.parent / 'outputs'
mods = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
LOCK = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock'
html, subset, tag = sys.argv[1], sys.argv[2], sys.argv[3]
file = Path(html) if os.path.isabs(html) else outputs / html
jars = sorted(mods.glob('*.jar')) if subset == '--all' else [mods / n for n in json.loads(Path(subset).read_text())]
jars += [Path(p) for p in os.environ.get('EXTRA_JARS', '').split(';') if p]
(root / 'logs').mkdir(exist_ok=True); (root / 'shots').mkdir(exist_ok=True)
logf = open(root / 'logs' / (tag + '.log'), 'w', encoding='utf-8')
def out(*a):
    s = ' '.join(str(x) for x in a)
    print(s, flush=True); logf.write(s + '\n'); logf.flush()

sys.path.insert(0, str(root))
import a_lock

def take_lock():
    a_lock.take('test ' + tag, out)

KEYS = ('PolyCompose', 'PolyPlus', 'polyplus', 'polycompose', 'Compose', 'compose', 'AWT', 'awt', 'NoClassDefFound', 'Lobby', 'lobby',
        'disabled', 'Refusing', 'screen=', 'OneConfig', 'Exception', 'Error', 'MILESTONE')
seed = root / 'test-seed.html'; seed.write_text('<!doctype html><title>seed</title>', encoding='utf-8')
import subprocess
def headless_pids():
    cmd = "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { $_.CommandLine -match 'headless' -and $_.CommandLine -match 'playwright' } | ForEach-Object { $_.ProcessId }"
    o = subprocess.run(['powershell', '-NoProfile', '-Command', cmd], capture_output=True, text=True).stdout
    return {int(x) for x in o.split() if x.strip().isdigit()}
before_pids = headless_pids()
take_lock()
try:
    out('test jars', [j.name for j in jars]); out('html', file)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe', headless=True,
            args=['--allow-file-access-from-files', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--disable-dev-shm-usage',
                  '--disable-background-networking', '--disable-extensions'])
        ctx = browser.new_context(viewport={'width': 1000, 'height': 680})
        ctx.route('http://**/*', lambda r: r.abort()); ctx.route('https://**/*', lambda r: r.abort())
        page = ctx.new_page()
        page.goto(seed.as_uri())
        payload = [{'name': f.name, 'url': f.resolve().as_uri()} for f in jars]
        page.evaluate('''async files=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const f of files){const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,'/config/mods/'+f.name);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close();localStorage.setItem('minecraft.webmods.hasJavaMods','1')}''', payload)
        for vp, lf in json.loads(os.environ.get('SEED_JSON', '{}')).items():
            page.evaluate('''async ([vp,text])=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(new TextEncoder().encode(text),vp);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close()}''', [vp, Path(lf).read_text()])
            out('seeded', vp)
        st = {'screens': [], 'boot': 0, 'crash': False, 'disabled': 0, 'ncdfe': set(), 'title': False}
        def log(msg):
            t = msg.text
            logf.write(f'[b{st["boot"]}] {msg.type} {t}\n')
            if '[26.3-web] frame ' in t and ' screen=' in t:
                st['screens'].append(t.split(' screen=', 1)[1].split(' ', 1)[0])
            if 'the UI has been disabled' in t: st['disabled'] += 1
            if '[kiro-trace] MixinGui.polyplus$replaceScreen' in t or '[kiro-trace] MainMenuReplacement.create ->' in t:
                out(f'[b{st["boot"]}] SCREEN-TRACE', t.split('[kiro-trace] ', 1)[1][:200])
            if 'NoClassDefFoundError' in t:
                import re
                for m in re.findall(r'NoClassDefFoundError:?\s*([\w/.$]+)', t): st['ncdfe'].add(m)
            if any(k in t for k in KEYS) and 'net::ERR' not in t:
                print(f'[b{st["boot"]}] {msg.type} {t[:600]}', flush=True)
        page.on('console', log)
        page.on('crash', lambda p: (st.__setitem__('crash', True), out('RENDERER CRASH')))
        page.on('pageerror', lambda e: out('PAGEERROR', str(e)[:800]))

        def shot(name):
            p = root / 'shots' / f'{tag}-{name}.png'
            try: page.screenshot(path=str(p), timeout=15000); out('SHOT', p)
            except Exception as e: out('SHOT ERR', name, str(e)[:200])

        def wait_boot(label):
            st['screens'].clear(); known = None
            for i in range(int(os.environ.get('WAIT', '150'))):
                page.wait_for_timeout(1000)
                if st['crash']: return
                if st['screens'] and known is None:
                    known = i
                if os.environ.get('DISMISS') and st['screens'] and st['screens'][-1] == 'WebModErrorsScreen' and not st.get('dismissed_' + label):
                    page.wait_for_timeout(3000); shot(f'{label}-errors')
                    page.mouse.click(740, 641); st['dismissed_' + label] = True; out('clicked Done on WebModErrorsScreen'); known = i
                if known is not None and i - known >= int(os.environ.get('SETTLE', '25')): break
                if i in (60, 120): shot(f'{label}-t{i}')
            out('BOOT', label, 'screens seen', st['screens'][-8:])
            if os.environ.get('DUMP_MIXINS'):
                try:
                    mx = page.evaluate('''(f)=>{const m=globalThis.__minecraftEngineSite?.engine?.runtime?._engine?.mixins;if(!m)return null;const re=new RegExp(f);const out={keys:Object.keys(m)};
                      const s=x=>{try{return typeof x==='string'?x:JSON.stringify(x,(k,v)=>v instanceof Uint8Array?'<bytes>':v).slice(0,400)}catch(e){return String(x).slice(0,400)}};
                      for(const k of Object.keys(m)){const v=m[k];let items=[];
                        if(v instanceof Map)items=[...v.entries()].map(([a,b])=>s(a)+' => '+s(b));else if(v instanceof Set)items=[...v].map(s);else if(Array.isArray(v))items=v.map(s);else if(v&&typeof v==='object')items=Object.entries(v).map(([a,b])=>a+' => '+s(b));else items=[s(v)];
                        out[k]={n:items.length,type:Object.prototype.toString.call(v),sample:items.slice(0,2).map(x=>x.slice(0,300)),match:items.filter(x=>re.test(x)).slice(0,40)}}
                      return out}''', os.environ.get('MIXIN_FILTER', 'GuiRenderState|polycompose'))
                    out('MIXINS', json.dumps(mx)[:20000])
                except Exception as e: out('MIXINS ERR', str(e)[:300])
            try:
                recs = page.evaluate('''()=>globalThis.__minecraftEngineSite?.engine?.records?.map(r=>({id:r.id,file:r.filename,status:r.runtimeStatus,setAside:r.setAside,reason:r.runtimeReason,summary:r.summary,errors:(r.errors||[]).map(e=>String(e).slice(0,400))}))||[]''')
                bad = [r for r in recs if r['errors'] or r['status'] not in ('active',)]
                out('RECORDS', len(recs), 'total;', json.dumps(bad)[:6000])
            except Exception as e: out('RECORDS ERR', str(e)[:200])
            shot(label)

        def run_steps(spec):
            for s in json.loads(Path(spec).read_text() if os.path.exists(spec) else spec):
                if s[0] == 'move': page.mouse.move(s[1], s[2], steps=6)
                elif s[0] == 'click': page.mouse.move(s[1], s[2], steps=4); page.mouse.down(); page.wait_for_timeout(80); page.mouse.up()
                elif s[0] == 'type': page.keyboard.type(s[1], delay=80)
                elif s[0] == 'key': page.keyboard.press(s[1])
                elif s[0] == 'wait': page.wait_for_timeout(s[1])
                elif s[0] == 'shot': shot(s[1])
                out('STEP', s, 'screens', st['screens'][-3:])

        page.goto(file.as_uri(), wait_until='domcontentloaded', timeout=180000)
        wait_boot('boot0')
        if os.environ.get('STEPS0') and not st['crash']: run_steps(os.environ['STEPS0'])
        for r in range(int(os.environ.get('RELOADS', '0'))):
            if st['crash']: break
            st['boot'] += 1
            page.reload(wait_until='domcontentloaded', timeout=180000)
            wait_boot(f'reload{r + 1}')
        steps = os.environ.get('STEPS')
        if steps and not st['crash']:
            # STEPS (after the last boot) / STEPS0 (after boot0): JSON list (or file) of
            # ["move",x,y] ["click",x,y] ["type",text] ["key",name] ["wait",ms] ["shot",name]
            run_steps(steps)
        if os.environ.get('INTERACT') and not st['crash']:
            pts = [(500, 340), (120, 120), (880, 120), (500, 600), (300, 400), (700, 400)]
            for k, (x, y) in enumerate(pts):
                page.mouse.move(x, y, steps=5); page.wait_for_timeout(1500)
                if k in (0, 3): shot(f'hover{k}')
            page.mouse.click(500, 340); page.wait_for_timeout(3000); shot('click-center')
            page.keyboard.type('hello webcraft', delay=60); page.wait_for_timeout(2000); shot('typed')
            page.keyboard.press('Escape'); page.wait_for_timeout(3000); shot('escape')
            out('AFTER INTERACT screens', st['screens'][-8:])
        out('RESULT', json.dumps({'crash': st['crash'], 'disabledLines': st['disabled'], 'ncdfe': sorted(st['ncdfe']), 'lastScreens': st['screens'][-8:]}))
        browser.close()
finally:
    time.sleep(3)
    left = headless_pids() - before_pids
    for pid in left:
        subprocess.run(['taskkill', '/PID', str(pid), '/T', '/F'], capture_output=True)
    out('leftover headless chrome killed:', sorted(left))
    logf.close()
    a_lock.release()  # removes our lock (pid-matched), then leaves it free 2 minutes
