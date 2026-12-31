"""Task D browser driver: seed mods, open a Webcraft build, run steps, report mod records and screens.
usage: kiro-D-run.py <html path> <--all | subset.json | --noseed> [--profile DIR] [--keep-profile] step step ...
steps: wait:<Screen>[:secs]  waitnot:<Screen>[:secs]  sleep:<secs>  shot:<tag>  click:<x>,<y>  key:<Key>  type:<text>
       records  saves  eval:<js>
Screens come from the '[26.3-web] frame N screen=X' console lines. Screenshots go to OUTDIR (env, default outputs)."""
import sys, os, json, time, shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
html = Path(sys.argv[1]).resolve(); spec = sys.argv[2]; args = sys.argv[3:]
prof = None; keep = False
if '--profile' in args: i = args.index('--profile'); prof = args[i + 1]; del args[i:i + 2]
if '--keep-profile' in args: args.remove('--keep-profile'); keep = True
steps = args
mods = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
if spec == '--all': jars = sorted(mods.glob('*.jar'))
elif spec == '--noseed': jars = None
else: jars = [mods / n for n in json.loads(Path(spec).read_text())]
outdir = Path(os.environ.get('OUTDIR', r'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'))
stem = os.environ.get('SHOT_PREFIX', html.stem)
seed = Path(os.environ.get('SEED_PAGE', str(Path(__file__).resolve().parent / 'test-seed.html')))
seed.write_text('<!doctype html><title>seed</title>', encoding='utf-8')
assert seed.parent == html.parent or True
T0 = time.time()
state = {'screens': [], 'assets_err': 0, 'errors': [], 'last': None}
CHROME_ARGS = ['--allow-file-access-from-files', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--disable-dev-shm-usage',
               '--disable-background-networking', '--disable-extensions']


def log(msg):
    t = msg.text
    if '[26.3-web] frame ' in t and ' screen=' in t:
        s = t.split(' screen=', 1)[1].split(' ', 1)[0]
        if s != state['last']: print('SCREEN', s, flush=True)
        state['last'] = s; state['screens'].append(s)
    if 'assets_index.json unavailable' in t: state['assets_err'] += 1
    if os.environ.get('VERBOSE') and ('[mods]' in t or msg.type == 'error'): print('CONSOLE', msg.type, t[:400], flush=True)
    elif os.environ.get('ALLLOG') and '[26.3-web] frame ' not in t: print('C %.1f' % (time.time() - T0), msg.type, t[:600], flush=True)
    if msg.type == 'error' and len(state['errors']) < 400: state['errors'].append(t[:300])
    if state.get('after') is not None and len(state['after']) < 400 and msg.type != 'debug' and '[mod:blur]' not in t: state['after'].append(msg.type + ' ' + t[:500])


with sync_playwright() as pw:
    if prof:
        ctx = pw.chromium.launch_persistent_context(prof, executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe', headless=True,
                                                    args=CHROME_ARGS, viewport={'width': 1000, 'height': 680})
    else:
        browser = pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe', headless=True, args=CHROME_ARGS)
        ctx = browser.new_context(viewport={'width': 1000, 'height': 680})
    try:
        ctx.route('http://**/*', lambda route: route.abort()); ctx.route('https://**/*', lambda route: route.abort())
        page = ctx.new_page()
        if jars is not None:
            page.goto(seed.as_uri())
            payload = [{'name': f.name, 'url': f.resolve().as_uri()} for f in jars]
            page.evaluate('''async files=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const f of files){const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,'/config/mods/'+f.name);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close();localStorage.setItem('minecraft.webmods.hasJavaMods','1')}''', payload)
            print('seeded', len(jars), 'jars', flush=True)
        page.on('console', log)
        page.on('crash', lambda p: print('RENDERER CRASH', flush=True))
        page.on('pageerror', lambda e: print('PAGEERROR', str(e)[:300], flush=True))
        t0 = time.time()
        if sys.argv[1] != '-': page.goto(html.as_uri(), wait_until='domcontentloaded', timeout=180000)
        if sys.argv[1] != '-': print('opened', html.name, 'version', page.evaluate('()=>document.querySelector(\'meta[name="webcraft-version"]\')?.content'), flush=True)
        for st in steps:
            kind, _, arg = st.partition(':')
            if kind in ('wait', 'waitnot'):
                name, _, secs = arg.partition(':'); secs = int(secs or 300); end = time.time() + secs
                while time.time() < end:
                    page.wait_for_timeout(1000)
                    if (state['last'] == name) == (kind == 'wait'): break
                print('%s %s -> last=%s after %.0fs (total %.0fs)' % (kind, name, state['last'], secs - (end - time.time()), time.time() - t0), flush=True)
            elif kind == 'sleep': page.wait_for_timeout(int(float(arg) * 1000))
            elif kind == 'shot':
                p = outdir / ('%s-%s.png' % (stem, arg)); page.screenshot(path=str(p), timeout=20000); print('SHOT', p, flush=True)
            elif kind == 'click':
                x, y = [float(v) for v in arg.split(',')]; page.mouse.move(x, y); page.wait_for_timeout(150); page.mouse.down(); page.wait_for_timeout(80); page.mouse.up(); print('clicked', x, y, flush=True)
            elif kind == 'key': page.keyboard.press(arg); print('key', arg, flush=True)
            elif kind == 'type': page.keyboard.type(arg, delay=60)
            elif kind == 'records':
                recs = page.evaluate('''()=>globalThis.__minecraftEngineSite?.engine?.records?.map(r=>({id:r.id,filename:r.filename,status:r.runtimeStatus,errors:(r.errors||[]).length,first:(r.errors||[])[0]}))||[]''')
                counts = {}
                for r in recs: counts[r['status']] = counts.get(r['status'], 0) + 1
                print('RECORDS', len(recs), json.dumps(counts), flush=True)
                errs = sorted({r['filename'] for r in recs if r['status'] == 'error' or r['errors']})
                print('MODS WITH ERRORS', len(errs), json.dumps(errs), flush=True)
                for r in recs:
                    if r['status'] == 'error': print('  ERROR', r['id'], r['filename'], str(r['first'])[:200], flush=True)
                if os.environ.get('RECORDS_JSON'): Path(os.environ['RECORDS_JSON']).write_text(json.dumps(recs, indent=0))
            elif kind == 'saves':
                keys = page.evaluate('''async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});if(!db.objectStoreNames.contains('files')){db.close();return []}const ks=await new Promise((ok,bad)=>{const q=db.transaction('files').objectStore('files').getAllKeys();q.onsuccess=()=>ok(q.result);q.onerror=()=>bad(q.error)});db.close();return ks.map(String)}''')
                sv = sorted({k.split('/')[2] for k in keys if k.startswith('/saves/') and k.count('/') >= 3})
                print('IDB sample', json.dumps([k for k in keys if not k.startswith('/config/mods/')][:25]), flush=True)
                print('IDB files', len(keys), 'mods', sum(1 for k in keys if k.startswith('/config/mods/')), 'worlds', json.dumps(sv), flush=True)
            elif kind == 'goto':
                state['last'] = None; state['assets_err'] = 0
                page.goto(Path(arg.split('?')[0]).resolve().as_uri() + ('?' + arg.split('?', 1)[1] if '?' in arg else ''), wait_until='domcontentloaded', timeout=180000)
                print('opened', arg, 'version', page.evaluate('()=>document.querySelector(\'meta[name="webcraft-version"]\')?.content'), flush=True)
            elif kind == 'assets': print('ASSETS_INDEX_ERRORS', state['assets_err'], flush=True)
            elif kind == 'mark': state['after'] = []
            elif kind == 'tail':
                for line in (state.get('after') or [])[-int(arg or 60):]: print('AFTER', line, flush=True)
            elif kind == 'eval': print('EVAL', page.evaluate(arg), flush=True)
            elif kind == 'dumpsave':
                # task W: copy every /saves/... file from IndexedDB into the local folder <arg> (region files, level.dat)
                files = page.evaluate('''async()=>{const db=await new Promise((ok,bad)=>{const r=indexedDB.open('minecraft_web263');r.onsuccess=()=>ok(r.result);r.onerror=()=>bad(r.error)});const st=db.transaction('files').objectStore('files');const ks=await new Promise((ok,bad)=>{const q=st.getAllKeys();q.onsuccess=()=>ok(q.result);q.onerror=()=>bad(q.error)});const out={};for(const k of ks.map(String)){if(!k.startsWith('/saves/'))continue;const v=await new Promise((ok,bad)=>{const q=db.transaction('files').objectStore('files').get(k);q.onsuccess=()=>ok(q.result);q.onerror=()=>bad(q.error)});if(!v||!v.byteLength)continue;let s='';const u=new Uint8Array(v.buffer?v.buffer:v,v.byteOffset||0,v.byteLength);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));out[k]=btoa(s)}db.close();return out}''')
                import base64
                d = Path(arg); d.mkdir(parents=True, exist_ok=True)
                for k, v in files.items():
                    p = d / k.lstrip('/').replace('/', os.sep); p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(base64.b64decode(v))
                print('DUMPSAVE', len(files), 'files ->', d, json.dumps(sorted(files)[:40]), flush=True)
            elif kind == 'timing':
                print('TIMING', page.evaluate('()=>JSON.stringify(globalThis.__w_timing||null)'), flush=True)
        print('RESULT last=%s assets_index_errors=%d console_errors=%d screens=%s' % (state['last'], state['assets_err'], len(state['errors']),
              json.dumps(list(dict.fromkeys(state['screens']))[-12:])), flush=True)
    finally:
        ctx.close()
        if not prof: browser.close()
        if prof and not keep: shutil.rmtree(prof, ignore_errors=True)




