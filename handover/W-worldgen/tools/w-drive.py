"""Task W interactive browser driver (built from D-tools/kiro-D-run.py, which is copied as w-run.py).
usage: w-drive.py <html> <--all | subset.json | --noseed> <cmdfile> <outfile>
Opens the build (fresh headless Chrome profile, network blocked, mods seeded into IndexedDB), then executes the step
commands appended to <cmdfile> one per line (same step syntax as w-run.py: wait:/waitnot:/sleep:/shot:/click:/key:/
type:/records/saves/eval:/dumpsave:/mark/tail), writing results to <outfile>. 'quit' closes Chrome and exits.
Console lines are appended to <outfile>.console with seconds since page open."""
import sys, os, json, time, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
html = Path(sys.argv[1]).resolve(); spec = sys.argv[2]; cmdfile = Path(sys.argv[3]); outfile = Path(sys.argv[4])
mods = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
jars = None if spec == '--noseed' else sorted(mods.glob('*.jar')) if spec == '--all' else [mods / n for n in json.loads(Path(spec).read_text())]
outdir = Path(os.environ.get('OUTDIR', r'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'))
stem = os.environ.get('SHOT_PREFIX', html.stem)
seed = Path(__file__).resolve().parent / 'test-seed.html'; seed.write_text('<!doctype html><title>seed</title>', encoding='utf-8')
out = open(outfile, 'a', encoding='utf-8'); con = open(str(outfile) + '.console', 'a', encoding='utf-8')
def say(*a):
    out.write(' '.join(str(x) for x in a) + '\n'); out.flush()
state = {'last': None, 'screens': [], 'logs': [], 'nlog': 0}
T0 = time.time()
def log(msg):
    t = msg.text
    if '[26.3-web] frame ' in t and ' screen=' in t:
        s = t.split(' screen=', 1)[1].split(' ', 1)[0]
        if s != state['last']: say('SCREEN %.1f' % (time.time() - T0), s); con.write('%.1f SCREEN %s\n' % (time.time() - T0, s))
        state['last'] = s; state['screens'].append(s)
        return
    con.write('%.1f %s %s\n' % (time.time() - T0, msg.type, t[:1500])); con.flush()
    state['logs'].append(t[:300]); state['nlog'] += 1
ARGS = ['--allow-file-access-from-files', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--disable-dev-shm-usage', '--disable-background-networking', '--disable-extensions']
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe', headless=True, args=ARGS)
    ctx = browser.new_context(viewport={'width': 1000, 'height': 680})
    try:
        ctx.route('http://**/*', lambda r: r.abort()); ctx.route('https://**/*', lambda r: r.abort())
        page = ctx.new_page()
        if jars is not None:
            page.goto(seed.as_uri())
            payload = [{'name': f.name, 'url': f.resolve().as_uri()} for f in jars]
            page.evaluate('''async files=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const f of files){const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,'/config/mods/'+f.name);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close();localStorage.setItem('minecraft.webmods.hasJavaMods','1')}''', payload)
            say('seeded', len(jars), 'jars')
        if os.environ.get('SEED_SAVE'):
            # re-seed a dumped world WITHOUT its chunk data (level.dat, world_gen_settings, player): same seed and spawn,
            # every chunk is generated again by the build under test
            parts = json.loads(Path(os.environ['SEED_SAVE']).read_text(encoding='utf-8'))
            keep = {k: v for k, v in parts.items() if '/region/' not in k and '/poi/' not in k and '/entities/' not in k and 'session.lock' not in k}
            if os.environ.get('SEED_WORLDMODS'):
                # Webcraft's per-world mod list (written by CreateWorldScreen's "Mods: N"); without it an existing world
                # opens with its server-side mods held back ("Reload to start this mod")
                keep['\x01/config/world-mods/New%0020World.json\x010'] = base64.b64encode(Path(os.environ['SEED_WORLDMODS']).read_bytes()).decode()
            if jars is None: page.goto(seed.as_uri())
            page.evaluate('''async parts=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const [k,b64] of Object.entries(parts)){const s=atob(b64);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(u.buffer,k);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close()}''', keep)
            say('seeded save parts', len(keep), json.dumps(sorted(keep)))
        page.on('console', log)
        page.on('crash', lambda p: say('RENDERER CRASH'))
        page.on('pageerror', lambda e: say('PAGEERROR', str(e)[:300]))
        T0 = time.time()
        page.goto(html.as_uri(), wait_until='domcontentloaded', timeout=180000)
        say('opened', html.name)
        done = 0
        while True:
            lines = cmdfile.read_text(encoding='utf-8').splitlines() if cmdfile.exists() else []
            if done >= len(lines):
                page.wait_for_timeout(500); continue
            st = lines[done].strip(); done += 1
            if not st: continue
            if st == 'quit': say('quit'); break
            kind, _, arg = st.partition(':')
            try:
                if kind in ('wait', 'waitnot'):
                    name, _, secs = arg.partition(':'); secs = int(secs or 300); end = time.time() + secs
                    while time.time() < end:
                        page.wait_for_timeout(500)
                        if (state['last'] == name) == (kind == 'wait'): break
                    say('%s %s -> last=%s at %.1fs' % (kind, name, state['last'], time.time() - T0))
                elif kind == 'waitlog':
                    # waitlog:<text>:<secs>  wait until a console line containing <text> arrives after this step starts
                    text, _, secs = arg.rpartition(':'); n0 = state['nlog']; end = time.time() + int(secs or 300); hit = None
                    while time.time() < end and hit is None:
                        page.wait_for_timeout(500)
                        for line in state['logs'][n0:]:
                            if text in line: hit = line; break
                    say('waitlog %r -> %s at %.1fs' % (text, 'hit' if hit else 'TIMEOUT', time.time() - T0))
                elif kind == 'sleep': page.wait_for_timeout(int(float(arg) * 1000)); say('slept', arg)
                elif kind == 'shot':
                    p = outdir / ('%s-%s.png' % (stem, arg)); page.screenshot(path=str(p), timeout=30000); say('SHOT', p)
                elif kind == 'click':
                    x, y = [float(v) for v in arg.split(',')]; page.mouse.move(x, y); page.wait_for_timeout(150); page.mouse.down(); page.wait_for_timeout(80); page.mouse.up(); say('clicked', x, y)
                elif kind == 'key': page.keyboard.press(arg); say('key', arg)
                elif kind == 'type': page.keyboard.type(arg, delay=80); say('typed', arg)
                elif kind == 'records':
                    recs = page.evaluate('''()=>globalThis.__minecraftEngineSite?.engine?.records?.map(r=>({id:r.id,filename:r.filename,status:r.runtimeStatus,errors:(r.errors||[]).length,first:(r.errors||[])[0]}))||[]''')
                    c = {}
                    for r in recs: c[r['status']] = c.get(r['status'], 0) + 1
                    say('RECORDS', len(recs), json.dumps(c))
                    for r in recs:
                        if r['status'] != 'active': say('  REC', r['id'], r['status'], r['errors'], str(r['first'])[:300])
                elif kind == 'eval': say('EVAL', str(page.evaluate(arg))[:3000])
                elif kind == 'dumpsave':
                    # Webcraft stores save files as 256 KiB parts under keys "\x01<path>\x01<part>" (ArrayBuffer values).
                    # Writes <dir>/parts.json (key -> base64, for re-seeding) and <dir>/files/<path> (parts joined).
                    files = page.evaluate('''async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const ks=await new Promise((ok,bad)=>{const q=db.transaction('files').objectStore('files').getAllKeys();q.onsuccess=()=>ok(q.result);q.onerror=()=>bad(q.error)});const out={};for(const k0 of ks){const k=String(k0);if(!k.includes('/saves/'))continue;const v=await new Promise((ok,bad)=>{const q=db.transaction('files').objectStore('files').get(k0);q.onsuccess=()=>ok(q.result);q.onerror=()=>bad(q.error)});if(!v)continue;const u=v instanceof Uint8Array?v:new Uint8Array(v.buffer?v.buffer:v);let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));out[k]=btoa(s)}db.close();return out}''')
                    d = Path(arg); d.mkdir(parents=True, exist_ok=True)
                    (d / 'parts.json').write_text(json.dumps(files), encoding='utf-8')
                    joined = {}
                    for k, v in files.items():
                        parts = k.split('\x01')
                        path, idx = (parts[1], int(parts[2])) if len(parts) >= 3 else (k, 0)
                        joined.setdefault(path, {})[idx] = base64.b64decode(v)
                    for path, ps in joined.items():
                        p = d / 'files' / path.lstrip('/').replace('/', os.sep); p.parent.mkdir(parents=True, exist_ok=True)
                        p.write_bytes(b''.join(ps[i] for i in sorted(ps)))
                    say('DUMPSAVE', len(files), 'parts', len(joined), 'files ->', d)
                elif kind == 'keys':
                    keys = page.evaluate('''async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const ks=await new Promise((ok,bad)=>{const q=db.transaction('files').objectStore('files').getAllKeys();q.onsuccess=()=>ok(q.result);q.onerror=()=>bad(q.error)});db.close();return ks.map(String).filter(k=>!k.startsWith('/config/mods/'))}''')
                    say('KEYS', len(keys), json.dumps(keys[:200]))
                else: say('unknown step', st)
            except Exception as e:
                say('STEP ERROR', st, str(e)[:500])
    finally:
        ctx.close(); browser.close()
        say('closed')
