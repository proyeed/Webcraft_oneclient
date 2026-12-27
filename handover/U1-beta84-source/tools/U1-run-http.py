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
        ctx.route('http://**/*', lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1:8262/') else route.abort()); ctx.route('https://**/*', lambda route: route.abort())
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
                kk = [k.strip('\x01').rsplit('\x01', 1)[0] for k in keys]
                sv = sorted({k.split('/')[2] for k in kk if k.startswith('/saves/') and k.count('/') >= 3})
                print('IDB sample', json.dumps([k for k in kk if not k.startswith('/config/')][:15]), flush=True)
                print('IDB files', len(keys), 'mods', sum(1 for k in kk if k.startswith('/config/mods/')), 'worlds', json.dumps(sv), flush=True)
            elif kind == 'url':
                state['last'] = None; page.goto(arg, wait_until='domcontentloaded', timeout=180000)
                print('opened', arg, 'version', page.evaluate('()=>document.querySelector(\'meta[name="webcraft-version"]\')?.content'), flush=True)
            elif kind == 'goto':
                state['last'] = None; state['assets_err'] = 0
                page.goto(Path(arg.split('?')[0]).resolve().as_uri() + ('?' + arg.split('?', 1)[1] if '?' in arg else ''), wait_until='domcontentloaded', timeout=180000)
                print('opened', arg, 'version', page.evaluate('()=>document.querySelector(\'meta[name="webcraft-version"]\')?.content'), flush=True)
            elif kind == 'assets': print('ASSETS_INDEX_ERRORS', state['assets_err'], flush=True)
            elif kind == 'seed':
                allj = sorted(mods.glob('*.jar')); page.goto(seed.as_uri())
                page.evaluate('''async files=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const f of files){const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,'/config/mods/'+f.name);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close();localStorage.setItem('minecraft.webmods.hasJavaMods','1')}''', [{'name': f.name, 'url': f.resolve().as_uri()} for f in allj])
                print('seeded', len(allj), 'jars into the profile', flush=True)
            elif kind == 'mark': state['after'] = []
            elif kind == 'tail':
                for line in (state.get('after') or [])[-int(arg or 60):]: print('AFTER', line, flush=True)
            elif kind == 'eval': print('EVAL', page.evaluate(arg), flush=True)
            elif kind == 'chord':  # from task C's driver: hold the first key, press the second (F3+T resource reload)
                a, b = arg.split(','); page.keyboard.down(a); page.wait_for_timeout(120); page.keyboard.press(b); page.wait_for_timeout(120); page.keyboard.up(a); print('chord', arg, flush=True)
            elif kind == 'putfile':  # B4: write a local file into the game's file store, putfile:<game path>=<local path>
                key, local = arg.split('=', 1)
                page.evaluate('''async f=>{const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,f.key);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)});db.close()}''', {'key': key, 'url': Path(local).resolve().as_uri()})
                print('putfile', key, flush=True)
            elif kind == 'evalfile': print('EVAL', page.evaluate(Path(arg).read_text(encoding='utf-8')), flush=True)  # B4: JS too long for an argument
        print('RESULT last=%s assets_index_errors=%d console_errors=%d screens=%s' % (state['last'], state['assets_err'], len(state['errors']),
              json.dumps(list(dict.fromkeys(state['screens']))[-12:])), flush=True)
    finally:
        ctx.close()
        if not prof: browser.close()
        if prof and not keep: shutil.rmtree(prof, ignore_errors=True)





