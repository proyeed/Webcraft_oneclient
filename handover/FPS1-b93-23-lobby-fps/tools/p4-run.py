"""M1 browser driver (based on task D/E's kiro-D-run.py): seed mods, open a Webcraft build, run steps, log
start-up time, memory, FPS, screens and errors; soak in a multiplayer world with scripted input.
usage: m1-run.py <html> <--all | subset.json | --noseed> TAG step step ...
steps: wait:<Screen>[:secs]  waitany:<A|B|C>[:secs]  sleep:<secs>  shot:<tag>  click:<x>,<y>  key:<Key>  type:<text>
       clickif:<Screen>:<x>,<y>  records  eval:<js>  mem  soak:<secs>  relay  tail:<n>  mark  goto:<html>
Env: M1_RELAY=ws://127.0.0.1:8765/socket/  -> set Webcraft's own relay settings (Relays list, selected relay,
     WebSocket carrier) in localStorage before the page loads, the same keys its Relays screen writes.
Logs: logs/TAG.console.log (every console line), logs/TAG.mem.tsv (minute samples), shots/TAG-*.png."""
import sys, os, json, time, shutil, threading, re
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1\pylib')  # P90-4 copy of M1's m1-run.py (10:54 PM)
import psutil
from playwright.sync_api import sync_playwright

html = Path(sys.argv[1]).resolve(); spec = sys.argv[2]; TAG = sys.argv[3]; steps = sys.argv[4:]
mods = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
extra = [Path(p) for p in os.environ.get('EXTRA_JARS', '').split(';') if p]
if spec == '--all': jars = sorted(mods.glob('*.jar')) + extra
elif spec == '--noseed': jars = None
else: jars = [mods / n for n in json.loads(Path(spec).read_text())] + extra
LOGS = HERE / 'logs'; SHOTS = HERE / 'shots'
slot = os.environ.get('E_SLOT', '1')
prof = Path(os.environ.get('PROFILE', str(HERE / ('prof-s' + slot))))
fresh = os.environ.get('KEEP_PROFILE') != '1'
if fresh: shutil.rmtree(prof, ignore_errors=True)
seed = HERE / 'tools' / 'seed.html'; seed.write_text('<!doctype html><title>seed</title>', encoding='utf-8')
CLOG = open(LOGS / (TAG + '.console.log'), 'a', encoding='utf-8')
MLOG = open(LOGS / (TAG + '.mem.tsv'), 'a', encoding='utf-8')
T0 = time.time()
state = {'screens': [], 'last': None, 'errors': 0, 'pruned': 0, 'leftout': 0, 'first': {}, 'frames': 0, 'after': None,
         'loadT': None, 'disc': []}
PAT_PRUNED = re.compile(r'Pruned|pruned', re.I)
PAT_LEFT = re.compile(r'left out|leaving out|Left out', re.I)


def out(*a):
    s = ' '.join(str(x) for x in a); print('%7.1f %s' % (time.time() - T0, s), flush=True)


def clog(kind, text):
    CLOG.write('%7.1f %s %s\n' % (time.time() - T0, kind, str(text)[:20000])); CLOG.flush()


def onlog(msg):
    t = msg.text
    # the full Console goes to the per-run log, nothing filtered; blur's lines are only kept out of the screen tracking
    CLOG.write('%7.1f %s %s\n' % (time.time() - T0, msg.type, t[:20000])); CLOG.flush()
    if '[mod:blur]' in t: return
    if '[26.3-web] frame ' in t and ' screen=' in t:
        s = t.split(' screen=', 1)[1].split(' ', 1)[0]
        if s != state['last']:
            out('SCREEN', s)
            if s not in state['first'] and state['loadT']: state['first'][s] = time.time() - state['loadT']
        state['last'] = s; state['screens'].append(s)
    if msg.type == 'error': state['errors'] += 1
    if PAT_PRUNED.search(t): state['pruned'] += 1
    if PAT_LEFT.search(t): state['leftout'] += 1
    low = t.lower()
    if ('disconnect' in low or 'lost connection' in low or 'connection closed' in low or 'relay' in low) and len(state['disc']) < 300:
        state['disc'].append('%.1f %s' % (time.time() - T0, t[:300]))
    if state['after'] is not None and len(state['after']) < 5000: state['after'].append(msg.type + ' ' + t[:500])


# --- memory sampling (OS level, safe from a thread) ---
mem = {'peak_tree': 0, 'peak_renderer': 0, 'now_tree': 0, 'now_renderer': 0}


def chrome_procs():
    marker = str(prof).lower()
    roots = [p for p in psutil.process_iter(['name', 'cmdline']) if (p.info['name'] or '').lower() == 'chrome.exe'
             and any(marker in (c or '').lower() for c in (p.info['cmdline'] or [])) and not any('--type=' in (c or '') for c in (p.info['cmdline'] or []))]
    allp = []
    for r in roots:
        try: allp += [r] + r.children(recursive=True)
        except psutil.Error: pass
    return allp


def sample():
    tree = 0; rend = 0
    for p in chrome_procs():
        try:
            mi = p.memory_info(); priv = getattr(mi, 'private', mi.rss); tree += priv
            if any('--type=renderer' in c for c in p.cmdline()): rend = max(rend, priv)
        except psutil.Error: pass
    mem['now_tree'] = tree; mem['now_renderer'] = rend
    mem['peak_tree'] = max(mem['peak_tree'], tree); mem['peak_renderer'] = max(mem['peak_renderer'], rend)


stop_sampler = False


def sampler():
    while not stop_sampler:
        try: sample()
        except Exception: pass
        time.sleep(2)


threading.Thread(target=sampler, daemon=True).start()
GB = 2 ** 30
RAF_JS = "(()=>{let n=0;const r=self.requestAnimationFrame.bind(self);const f=()=>{n++;r(f)};r(f);Object.defineProperty(self,'__m1raf',{get:()=>n})})()"


def page_mem(page):
    try:
        return page.evaluate('()=>({heap:performance.memory?performance.memory.usedJSHeapSize:0,total:performance.memory?performance.memory.totalJSHeapSize:0,raf:self.__m1raf||0,lt:globalThis.__minecraftRelayLastTransport||null})')
    except Exception as e:
        return {'heap': 0, 'total': 0, 'raf': 0, 'err': str(e)[:80]}


def memline(page, label=''):
    pm = page_mem(page)
    line = '%s\t%.0f\t%s\theapMB=%.0f\ttotalHeapMB=%.0f\trendererMB=%.0f\ttreeMB=%.0f\traf=%d\tscreen=%s\terrors=%d\tpruned=%d\tleftout=%d\t%s' % (
        time.strftime('%H:%M:%S'), time.time() - T0, label, pm.get('heap', 0) / 2**20, pm.get('total', 0) / 2**20,
        mem['now_renderer'] / 2**20, mem['now_tree'] / 2**20, pm.get('raf', 0), state['last'], state['errors'], state['pruned'], state['leftout'], pm.get('err', ''))
    MLOG.write(line + '\n'); MLOG.flush(); out('MEM', line); return pm


def shot(page, name):
    p = SHOTS / ('%s-%s.png' % (TAG, name))
    try: page.screenshot(path=str(p), timeout=20000)
    except Exception:
        try:
            import base64
            cdp = page.context.new_cdp_session(page); d = cdp.send('Page.captureScreenshot', {'format': 'png'}); cdp.detach()
            open(p, 'wb').write(base64.b64decode(d['data']))
        except Exception as e: out('SHOT-FAIL', str(e)[:120]); return
    out('SHOT', p)


def click(page, x, y):
    page.mouse.move(x, y); page.wait_for_timeout(400); page.mouse.down(); page.wait_for_timeout(250); page.mouse.up()  # P90-4: slower press, the 140-jar lobby draws at about 10 FPS


BAD_SCREENS = ('DisconnectedScreen', 'TitleScreen', 'JoinMultiplayerScreen', 'ConnectScreen', 'GenericMessageScreen', 'PolyPlusLobbyScreen')


def soak(page, secs):
    """Walk and look around with scripted input; one memory line per minute; stop early on a disconnect screen."""
    end = time.time() + secs; nextm = time.time(); k = 0; raf0 = page_mem(page).get('raf', 0); t_raf = time.time()
    pattern = [('w', 4000), ('a', 1500), ('w', 3000), ('d', 1500), ('s', 1500), (' ', 400), ('w', 2500)]
    while time.time() < end:
        if time.time() >= nextm:
            pm = memline(page, 'soak'); now = time.time()
            fps = (pm.get('raf', 0) - raf0) / max(1e-3, now - t_raf); raf0 = pm.get('raf', 0); t_raf = now
            MLOG.write('%s\tFPS\t%.1f\n' % (time.strftime('%H:%M:%S'), fps)); MLOG.flush(); out('FPS %.1f' % fps)
            nextm += 60
        if state['last'] in BAD_SCREENS or state['last'] == 'Screen':
            out('SOAK-STOP screen', state['last']); shot(page, 'soak-stop'); return False
        if mem['now_renderer'] == 0 and time.time() - T0 > 60:
            # m1b3 lesson: when the renderer dies, the next input call never returns; check the process first
            out('PAGE GONE: no renderer process'); MLOG.write('%s\tPAGE GONE\n' % time.strftime('%H:%M:%S')); MLOG.flush(); return False
        if state['last'] == 'DeathScreen':
            # press vanilla DeathScreen's Respawn (centre, height/4+72 at GUI scale 2 -> about y=324 at 1000x680)
            state['deaths'] = state.get('deaths', 0) + 1
            out('DEATH #%d: pressing Respawn' % state['deaths']); shot(page, 'death-%d' % state['deaths'])
            for y in (324, 310, 340):
                click(page, 500, y); page.wait_for_timeout(2500)
                if state['last'] != 'DeathScreen': break
            out('after Respawn screen', state['last']); continue
        key, ms = pattern[k % len(pattern)]; k += 1
        try:
            page.keyboard.down(key); 
            for _ in range(max(1, ms // 250)):
                page.mouse.move(500 + (60 if k % 3 else -60), 340 + (10 if k % 2 else -10), steps=4); page.wait_for_timeout(250)
            page.keyboard.up(key)
            if k % 25 == 0: shot(page, 'soak-%04d' % round(time.time() - T0))
        except Exception as e:
            out('INPUT-ERR', str(e)[:200]); page.wait_for_timeout(1000)
    return True


CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
ARGS = ['--allow-file-access-from-files', '--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--disable-dev-shm-usage',
        '--disable-background-networking', '--disable-extensions', '--disable-renderer-backgrounding', '--disable-background-timer-throttling',
        # s1 lesson: a Playwright route_web_socket handler that closes a socket deadlocked the sync driver (s1 hung at 7.9 s).
        # Public hosts (Webcraft's built-in relays such as pengu.cyou, probed by the Relays screen) are refused at DNS instead.
        '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost']
RELAY = os.environ.get('M1_RELAY', '')
HEADED = os.environ.get('T21_HEADED') == '1'
if HEADED: ARGS = [a for a in ARGS if 'swiftshader' not in a] + ['--window-size=1016,780']


def ondl(d):
    try:
        p = LOGS / (TAG + '-' + d.suggested_filename); d.save_as(str(p)); out('DOWNLOAD saved', p)
    except Exception as e: out('DOWNLOAD-FAIL', str(e)[:200])
with sync_playwright() as pw:
    ctx = pw.chromium.launch_persistent_context(str(prof), executable_path=CHROME, headless=not HEADED, args=ARGS, accept_downloads=True, viewport={'width': 1000, 'height': 680})
    rc = 0
    try:
        def route(r):
            u = r.request.url
            if u.startswith('http://127.0.0.1:8765/') or u.startswith('http://localhost:8765/'): r.continue_()
            else: r.abort()
        ctx.route('http://**/*', route); ctx.route('https://**/*', lambda r: r.abort())
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.add_init_script(RAF_JS)
        if os.environ.get('FPS1_CAUSE') == '1': page.add_init_script("""(()=>{let n=0;globalThis.__fps1T=function(k,a,rt){try{if(n>400)return;var nm=String(a&&a._name||'?');var tg=a&&a._target&&a._target.__cls||a&&a.__cls||'?';if(!/kotlinx|DefaultExecutor|Coroutine|Compose|OneConfig|Search|Polyfrost|polyfrost|Worker/i.test(nm+' '+tg))return;n++;var de=0,L=rt&&rt._bgThreads||[];for(var i=0;i<L.length;i++){var f=L[i];if(f&&!f.done&&f.threadObj&&/DefaultExecutor/.test(String(f.threadObj._name)))de++}console.info('[FPS1T] '+k+' "'+nm+'" target='+tg+' id='+(a&&a._id)+' caller='+(rt&&rt._bgActiveFiber?rt._bgActiveFiber.id:0)+' liveDefaultExecutorFibers='+de)}catch(e){}}})()""")
        if os.environ.get('FPS1_CAUSE') == '1': page.add_init_script("""(()=>{const C=new Map();let first=0,T0=Date.now();globalThis.__fps1Log=function(r,from,ex){try{const k=from+' '+(r&&r.__cls||typeof r)+' via '+(ex&&ex.__cls||'?');C.set(k,(C.get(k)||0)+1);if(first<25){first++;console.info('[FPS1] executor drain runs inline: '+k)}}catch(e){}};setInterval(()=>{if(C.size)console.info('[FPS1] drain totals '+(((Date.now()-T0)/1000)|0)+'s: '+[...C].sort((a,b)=>b[1]-a[1]).slice(0,12).map(([k,v])=>v+'x '+k).join(' | '))},30000)})()""")
        if os.environ.get('FPS1_CAUSE') == '1': page.add_init_script("""(()=>{let n=0;globalThis.__fps1T=function(k,a,rt){try{if(n>400)return;var nm=String(a&&a._name||'?');var tg=a&&a._target&&a._target.__cls||a&&a.__cls||'?';if(!/kotlinx|DefaultExecutor|Coroutine|Compose|OneConfig|Search|Polyfrost|polyfrost|Worker/i.test(nm+' '+tg))return;n++;var de=0,L=rt&&rt._bgThreads||[];for(var i=0;i<L.length;i++){var f=L[i];if(f&&!f.done&&f.threadObj&&/DefaultExecutor/.test(String(f.threadObj._name)))de++}console.info('[FPS1T] '+k+' "'+nm+'" target='+tg+' id='+(a&&a._id)+' caller='+(rt&&rt._bgActiveFiber?rt._bgActiveFiber.id:0)+' liveDefaultExecutorFibers='+de)}catch(e){}}})()""")
        if os.environ.get('FPS1_CAUSE') == '1': page.add_init_script("""(()=>{let n=0;globalThis.__fps1Cause=function(a){try{var L=Array.isArray(a)?a:(a&&Array.isArray(a.data)?a.data:[]);var x=L[L.length-1];if(!x||typeof x!=='object'||!x.__cls)return '';if(!/kotlinx|Compose|androidx/.test(String(x.__cls)+String(x.detailMessage||''))&&n>3)return '';if(++n>40)return '';if(!/kotlinx|Compose|androidx|Deque/.test(String(x.__cls)+String(x.detailMessage||'')))return '';var s=' {FPS1';var seen=new Set(),d=0;while(x&&typeof x==='object'&&d<10&&!seen.has(x)){seen.add(x);s+=' #'+d+' '+x.__cls+': '+String(x.detailMessage||x._message||'').slice(0,300)+' keys='+Object.keys(x).join(',');for(const k of Object.keys(x)){if(k==='_bgFrames'){s+=' _bgFrames='+(x[k]?('YES '+String(JSON.stringify(x[k])).slice(0,1500)):'null');continue}if(/stack|trace/i.test(k)&&Array.isArray(x[k])&&x[k][0]&&typeof x[k][0]==='object'){s+=' '+k+'='+x[k].slice(0,70).map(f=>{var o={};for(var q of Object.keys(f))if(q!=='__cls'&&q!=='__class'&&q!=='$class')o[q]=f[q];return Object.values(o).filter(v=>v!=null&&typeof v!=='object').join('|')}).join(' / ');continue}if(/stack|trace/i.test(k)){let v=x[k];try{v=typeof v==='string'?v:JSON.stringify(v,(kk,vv)=>typeof vv==='object'&&vv&&vv.__cls&&kk?String(vv.__cls)+':'+(vv.declaringClass||vv._declaringClass||'')+'.'+(vv.methodName||vv._methodName||''):vv)}catch(e){v=String(v)}s+=' '+k+'='+String(v).slice(0,2500)}}x=x.cause||x._cause||null;d++}if(L.length>1)s+=' args='+L.length;try{var R=globalThis.__fps1Rt;s+=' AT faDepth='+(globalThis.__fps1Fa|0)+' faFrom='+globalThis.__fps1FaFrom+' activeFiber='+(R&&R._bgActiveFiber?R._bgActiveFiber.id:0)+' spin='+!!(R&&R._bgSteppingInSpin)+' fromMain='+!!(R&&R._bgSteppingFromMain)+' nativeDepth='+(R?R._bgNativeDepth:'?')}catch(e){}return s+'}'}catch(e){return ' {FPS1 err '+e+'}'}}})()""")
        page.add_init_script("addEventListener('keydown',e=>console.info('[P4-key] down code='+e.code+' key='+e.key+' loc='+e.location+' target='+(e.target&&e.target.tagName)),true)")
        if RELAY:
            page.add_init_script("""(u=>{try{if(location.protocol!=='file:')return;const L=localStorage;const c=(L.getItem('minecraft_web:relays.custom')||'').split('\\n').filter(Boolean);
if(c.indexOf(u)<0){c.push(u);L.setItem('minecraft_web:relays.custom',c.join('\\n'))}L.setItem('minecraft_web:relay.selected',u);L.setItem('minecraft_web:relay.transport','websocket')}catch(e){}})(%s)""" % json.dumps(RELAY))
        if jars is not None:
            page.goto(seed.as_uri())
            payload = [{'name': f.name, 'url': f.resolve().as_uri()} for f in jars]
            page.evaluate('''async files=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const f of files){const res=await fetch(f.url);const bytes=new Uint8Array(await res.arrayBuffer());await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(bytes,'/config/mods/'+f.name);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close();localStorage.setItem('minecraft.webmods.hasJavaMods','1')}''', payload)
            out('seeded', len(jars), 'jars')
        page.on('console', onlog); page.on('download', ondl)
        page.on('crash', lambda p: (out('RENDERER CRASH peak_renderer_MB=%.0f peak_tree_MB=%.0f now_renderer_MB=%.0f' % (mem['peak_renderer']/2**20, mem['peak_tree']/2**20, mem['now_renderer']/2**20)), clog('crash', 'RENDERER CRASH peak_renderer_MB=%.0f peak_tree_MB=%.0f' % (mem['peak_renderer']/2**20, mem['peak_tree']/2**20))))
        page.on('pageerror', lambda e: (out('PAGEERROR', str(e)[:300]), clog('pageerror', str(e))))
        page.on('framenavigated', lambda fr: fr == page.main_frame and clog('navigated', fr.url[:300]))
        page.on('load', lambda p: clog('load', p.url[:300]))
        try:
            # browser-side Console entries (network/security/violation) that page.on('console') does not deliver
            _cdp = page.context.new_cdp_session(page); _cdp.send('Log.enable')
            _cdp.on('Log.entryAdded', lambda ev: clog('log-' + ev['entry'].get('level', '?'),
                    '[%s] %s %s' % (ev['entry'].get('source', ''), ev['entry'].get('text', ''), ev['entry'].get('url', ''))))
        except Exception as e: out('CDP Log.enable failed', str(e)[:200])
        page.on('websocket', lambda ws: (out('WEBSOCKET open', ws.url[:160]), ws.on('close', lambda w: out('WEBSOCKET closed', w.url[:120]))))
        mem['peak_tree'] = mem['peak_renderer'] = 0
        state['loadT'] = time.time()
        page.goto(html.as_uri(), wait_until='domcontentloaded', timeout=180000)
        out('opened', html.name, page.evaluate('()=>document.querySelector(\'meta[name="webcraft-version"]\')?.content'))
        startup_done = False

        def stay(secs, label):
            """T21: stay secs; memory line every 30 s; stop early if the renderer is gone."""
            end = time.time() + secs; raf0 = page_mem(page).get('raf', 0); t_raf = time.time()
            while time.time() < end:
                page.wait_for_timeout(int(min(30, max(1, end - time.time())) * 1000)) if mem['now_renderer'] else time.sleep(5)
                if mem['now_renderer'] == 0:
                    out('PAGE GONE: no renderer process'); MLOG.write('%s\tPAGE GONE\n' % time.strftime('%H:%M:%S')); MLOG.flush(); return False
                pm = memline(page, label); now = time.time()
                fps = (pm.get('raf', 0) - raf0) / max(1e-3, now - t_raf); raf0 = pm.get('raf', 0); t_raf = now
                MLOG.write('%s\tRAF-FPS\t%.1f\n' % (time.strftime('%H:%M:%S'), fps)); MLOG.flush(); out('RAF-FPS %.1f screen %s' % (fps, state['last']))
                if 'err' in pm: out('PAGE EVAL FAILED', pm['err'])
            return True

        def expand(steps):
            """T21: 'repl:<file>' reads steps one per line from file as they are appended, until a line 'end'."""
            for st in steps:
                if st.startswith('repl:'):
                    fn = st[5:]; pos = 0
                    while True:
                        try: lines = open(fn, encoding='utf-8').read().splitlines()
                        except OSError: lines = []
                        if pos < len(lines):
                            ln = lines[pos].strip(); pos += 1
                            if ln == 'end': break
                            if ln: out('REPL', ln); yield ln
                        else:
                            try: page.wait_for_timeout(2000)
                            except Exception: time.sleep(2)
                            if time.time() - state.get('idle_mem', 0) >= 30:
                                state['idle_mem'] = time.time()
                                if mem['now_renderer'] == 0: out('PAGE GONE: no renderer process (idle)')
                                else: memline(page, 'idle')
                else: yield st

        for st in expand(steps):
            kind, _, arg = st.partition(':')
            if kind in ('wait', 'waitany', 'waitnot'):
                name, _, secs = arg.partition(':'); names = name.split('|'); secs = int(secs or 300); end = time.time() + secs
                while time.time() < end:
                    page.wait_for_timeout(1000)
                    hit = state['last'] in names
                    if hit == (kind != 'waitnot'): break
                out('%s %s -> last=%s after %.0fs' % (kind, name, state['last'], secs - (end - time.time())))
            elif kind == 'until':
                # until:<js file>:<secs>: poll the probe every 3 s until it returns {ready:true} (A2's probe-ready.js)
                fpath, _, secs = arg.rpartition(':'); src = open(fpath, encoding='utf-8').read(); end = time.time() + int(secs or 600); r = None
                while time.time() < end:
                    try: r = page.evaluate(src)
                    except Exception as e: r = {'err': str(e)[:120]}
                    if isinstance(r, dict) and r.get('ready'): break
                    page.wait_for_timeout(3000)
                out('UNTIL', json.dumps(r)[:300])
            elif kind == 'probe':
                try: out('PROBE', json.dumps(page.evaluate(open(arg, encoding='utf-8').read()))[:400])
                except Exception as e: out('PROBE-ERR', str(e)[:200])
            elif kind == 'startup':
                # startup: record first-start timing line (page load -> first title / lobby screen) and peak memory so far
                s = {k: round(v, 1) for k, v in state['first'].items()}
                line = 'STARTUP %s first-screens(s)=%s peak_tree_MB=%.0f peak_renderer_MB=%.0f' % (arg or '', json.dumps(s), mem['peak_tree'] / 2**20, mem['peak_renderer'] / 2**20)
                out(line); MLOG.write(line + '\n'); MLOG.flush()
            elif kind == 'sleep': page.wait_for_timeout(int(float(arg) * 1000))
            elif kind == 'shot': shot(page, arg)
            elif kind == 'click': x, y = [float(v) for v in arg.split(',')]; click(page, x, y); out('clicked', x, y)
            elif kind == 'clickif':
                name, _, xy = arg.partition(':'); x, y = [float(v) for v in xy.split(',')]
                if state['last'] in name.split('|'): click(page, x, y); out('clicked(if)', x, y)
                else: out('clickif skipped, screen', state['last'])
            elif kind == 'key': page.keyboard.press(arg); out('key', arg)
            elif kind == 'type': page.keyboard.type(arg, delay=60); out('typed', arg)
            elif kind == 'mem': memline(page, arg)
            elif kind == 'soak':
                # m1a lesson: the soak ran 30 min on the lobby; it now runs only when the client has a level and a connection
                try: pr = page.evaluate(open(str(HERE / 'tools' / 'probe-screen.js'), encoding='utf-8').read())
                except Exception as e: pr = {'err': str(e)[:100]}
                inworld = (pr.get('level') and pr.get('connection')) if 'err' not in pr else state['last'] == '-'
                if not inworld:
                    out('SOAK SKIPPED: not in a server world', json.dumps(pr)[:300]); rc = 6; continue
                ok = soak(page, int(arg)); out('SOAK', 'completed' if ok else 'STOPPED', 'screen', state['last']); rc = 0 if ok else 5
            elif kind == 'records':
                recs = page.evaluate('''()=>globalThis.__minecraftEngineSite?.engine?.records?.map(r=>({id:r.id,filename:r.filename,status:r.runtimeStatus,errors:(r.errors||[]).length}))||[]''')
                counts = {}
                for r in recs: counts[r['status']] = counts.get(r['status'], 0) + 1
                out('RECORDS', len(recs), json.dumps(counts))
            elif kind == 'relay': out('RELAY', json.dumps(page_mem(page).get('lt')))
            elif kind == 'mark': state['after'] = []
            elif kind == 'tail':
                for line in (state['after'] or [])[-int(arg or 60):]: out('AFTER', line)
            elif kind == 'eval':
                try: out('EVAL', json.dumps(page.evaluate(arg))[:2000])
                except Exception as e: out('EVAL-ERR', str(e)[:300])
            elif kind == 'cpuprof':
                secs, _, name = arg.partition(':')
                try:
                    cdp = page.context.new_cdp_session(page); cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 1000}); cdp.send('Profiler.start')
                    page.wait_for_timeout(int(float(secs) * 1000)); prof_ = cdp.send('Profiler.stop')['profile']
                    pf = LOGS / (TAG + '-' + (name or 'prof') + '.cpuprofile'); pf.write_text(json.dumps(prof_), encoding='utf-8'); out('CPUPROF', pf)
                except Exception as e: out('CPUPROF-ERR', str(e)[:300])
            elif kind == 'stay':
                secs, _, label = arg.partition(':'); ok = stay(int(secs), label or 'stay'); out('STAY', 'completed' if ok else 'STOPPED', 'screen', state['last'])
            elif kind == 'goto':
                state['first'] = {}; state['last'] = None; state['loadT'] = time.time()
                page.goto(arg if '://' in arg else html.as_uri() + arg, wait_until='domcontentloaded', timeout=180000); out('goto', arg)
            elif kind == 'newpage':
                # T21: after a renderer crash the old page object is dead; open a fresh tab in the same profile
                page = ctx.new_page(); page.on('console', onlog); page.on('download', ondl)
                page.on('crash', lambda p: (out('RENDERER CRASH (page 2)'), clog('crash', 'RENDERER CRASH page 2')))
                state['loadT'] = time.time(); page.goto(html.as_uri() + arg, wait_until='domcontentloaded', timeout=180000); out('newpage', arg)
            elif kind == 'shotq': shot(page, arg)
            elif kind == 'reload':
                state['first'] = {}; state['last'] = None; mem['peak_tree'] = mem['peak_renderer'] = 0; state['loadT'] = time.time()
                page.reload(wait_until='domcontentloaded', timeout=180000); out('reloaded')
        out('RESULT last=%s errors=%d pruned=%d leftout=%d screens=%s' % (state['last'], state['errors'], state['pruned'], state['leftout'],
            json.dumps(list(dict.fromkeys(state['screens']))[-15:])))
        for d in state['disc'][-40:]: out('NETLINE', d)
    finally:
        stop_sampler = True
        ctx.close()
        if os.environ.get('KEEP_PROFILE') != '1': shutil.rmtree(prof, ignore_errors=True)
    sys.exit(rc)
