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
# W3 diagnostic: dump the translator's Java threads (fibers in runtime._bgThreads) of the realm it runs in.
DUMP_JS = r'''()=>{const T=globalThis.EaglerJvmTranslator;const out={hasT:!!T};if(!T)return JSON.stringify(out);
const fr=f=>{try{const m=f.method||f.m||{};const c=f.cls||f.c||{};return (c.name||'?')+'.'+(m.name||'?')+(m.descriptor||m.desc||'')+'@'+(f.idx!=null?f.idx:f.pc)+(f.insns&&f.insns[f.idx]&&f.insns[f.idx].pc!=null?'/pc'+f.insns[f.idx].pc:'')}catch(e){return '?'+e}};
const cl=o=>o==null?null:(o.__cls||(o.constructor&&o.constructor.name)||typeof o);
const sm=(o,d)=>{if(o==null)return null;if(typeof o!=='object')return String(o).slice(0,40);if(Array.isArray(o)||ArrayBuffer.isView(o))return {arr:o.length,v:Array.prototype.slice.call(o,0,70).map(x=>x&&typeof x==='object'?(d>0?sm(x,d-1):(x.__cls||'obj')):String(x))};const r={cls:o.__cls};const ks=Object.keys(o);if(d>0){for(const k of ks.slice(0,40)){if(k==='__cls'||k==='__class'||k==='$class')continue;r[k]=sm(o[k],d-1)}if(o.__fields)for(const k of Object.keys(o.__fields).slice(0,20))r['F:'+k]=sm(o.__fields[k],d-1)}else r.keys=ks.length;return r};
const W3TOP=new RegExp(globalThis.__w3TopRe||'c2me|Storage');
const one=r=>{if(!r)return null;return {active:r._bgActiveFiber&&r._bgActiveFiber.id,pendingExecs:r._bgPendingExecs?r._bgPendingExecs.size:null,mod:r.currentModId,
 threads:(r._bgThreads||[]).map(f=>({id:f.id,name:f.threadObj&&String(f.threadObj._name),state:f.state,done:f.done,pool:!!f._isPoolWorker,mod:f.modId,wake:f.wakeAtMs,
 wait:cl(f.waitObj),waitQ:cl(f.waitQueue),cond:cl(f._conditionWait),exec:cl(f._execObj),frames:(f.frames||[]).map(fr).reverse(),top:(W3TOP.test(String(f.threadObj&&f.threadObj._name))&&f.frames&&f.frames.length)?(()=>{try{return sm(f.frames[f.frames.length-1].locals[0],3)}catch(e){return 'ERR '+e}})():undefined}))}};
try{out.shared=one(T.getSharedRuntime())}catch(e){out.sharedErr=String(e)}
try{const s=T.getServerRuntime();out.serverSame=false;try{out.serverSame=s===T.getSharedRuntime()}catch(e){};if(!out.serverSame)out.server=one(s)}catch(e){out.serverErr=String(e)}
try{out.culprit=globalThis.__minecraftLastModCulprit||null;out.lastErr=globalThis.__minecraftLastModError?String(globalThis.__minecraftLastModError).slice(0,2000):null}catch(e){}
return JSON.stringify(out)}'''

PROBE_FN = r'''function(){const x=this;if(!x||typeof x!=='object'||!x.__cls)return null;
const re=new RegExp(%s,'i');if(!re.test(x.__cls))return null;
const show=v=>v===null?'null':v===undefined?'undef':typeof v==='object'?(v.__cls||'obj'):String(v).slice(0,40);
const r={__cls:x.__cls,__e:x.__e!==undefined,keys:0,f:{}};const ks=Object.keys(x);r.keys=ks.length;
for(const k of ks){if(/c2me|light|pool|sched|consolid|mutex|atomic|future/i.test(k))r.f[k]=show(x[k])}
if(x.__fields)for(const k of Object.keys(x.__fields)){if(/c2me|light|pool|sched|consolid|mutex|atomic|future/i.test(k))r.f['F:'+k]=show(x.__fields[k])}
for(const k of ['chunkMap','distanceManager','level']){const v=x[k]||(x.__fields&&x.__fields[k]);if(v&&typeof v==='object'){const s={__cls:v.__cls,f:{}};for(const q of Object.keys(v))if(/c2me|light|pool|sched|consolid/i.test(q))s.f[q]=show(v[q]);if(v.__fields)for(const q of Object.keys(v.__fields))if(/c2me|light|pool|sched|consolid/i.test(q))s.f['F:'+q]=show(v.__fields[q]);r[k]=s}}
return JSON.stringify(r)}'''
PROBE_METHODS = os.environ.get('PROBE_METHODS', 'ServerChunkCache.getChunk,MinecraftServer.createLevels').split(',')
PROBE_CLASSES = os.environ.get('PROBE_CLASSES', 'ServerChunkCache|ChunkMap|MinecraftServer|ServerLevel')

def frame_probe(call, sid, cf, jsjava):
    out = []
    for i, nm in enumerate(jsjava[:len(cf)]):
        if not nm or not any(nm.endswith(m) or ('.' + m.split('.')[-1]) in nm and m.split('.')[0] in nm for m in PROBE_METHODS): continue
        ent = {'frame': i, 'java': nm, 'objs': []}
        for sc in cf[i].get('scopeChain', [])[:2]:
            oid = sc.get('object', {}).get('objectId')
            if not oid: continue
            props = call(sid, 'Runtime.getProperties', {'objectId': oid, 'ownProperties': True}).get('result', {}).get('result', [])
            for p in props[:60]:
                v = p.get('value') or {}
                if v.get('type') != 'object' or not v.get('objectId'): continue
                r = call(sid, 'Runtime.callFunctionOn', {'objectId': v['objectId'], 'functionDeclaration': PROBE_FN % json.dumps(PROBE_CLASSES), 'returnByValue': True}, 10)
                val = r.get('result', {}).get('result', {}).get('value')
                if val: ent['objs'].append({'var': p.get('name'), 'v': json.loads(val)})
        this = cf[i].get('this', {}).get('objectId')
        if this:
            r = call(sid, 'Runtime.callFunctionOn', {'objectId': this, 'functionDeclaration': PROBE_FN % json.dumps(PROBE_CLASSES), 'returnByValue': True}, 10)
            val = r.get('result', {}).get('result', {}).get('value')
            if val: ent['objs'].append({'var': 'this', 'v': json.loads(val)})
        out.append(ent)
        if len(out) >= 4: break
    return out

def cdp_stacks(browser, outpath):
    """Attach (non-flat) to each worker target, pause it, record the JS stack and the Java thread dump evaluated on the
    paused frame, then resume. Falls back to Runtime.evaluate when the worker does not pause within 20 s (idle)."""
    cdp = browser.new_browser_cdp_session()
    msgs = {}; events = []
    def on_msg(ev):
        try: m = json.loads(ev['message'])
        except Exception: return
        if 'id' in m: msgs[(ev['sessionId'], m['id'])] = m
        elif m.get('method') == 'Debugger.paused': events.append((ev['sessionId'], m['params']))
    cdp.on('Target.receivedMessageFromTarget', on_msg)
    nid = [100]
    def call(sid, method, params=None, wait=30):
        nid[0] += 1; i = nid[0]
        cdp.send('Target.sendMessageToTarget', {'sessionId': sid, 'message': json.dumps({'id': i, 'method': method, 'params': params or {}})})
        end = time.time() + wait
        while time.time() < end:
            if (sid, i) in msgs: return msgs.pop((sid, i))
            cdp.send('Target.getTargets'); time.sleep(0.05)   # any round trip lets queued events in
        return {'timeout': method}
    res = []
    for t in cdp.send('Target.getTargets')['targetInfos']:
        if t['type'] not in ('worker', 'shared_worker', 'service_worker'): continue
        ent = {'url': t['url'][:120], 'type': t['type']}
        try:
            sid = cdp.send('Target.attachToTarget', {'targetId': t['targetId'], 'flatten': False})['sessionId']
            call(sid, 'Debugger.enable', {}, 120)
            n0 = len(events); call(sid, 'Debugger.pause')
            end = time.time() + 20
            while time.time() < end and not any(e[0] == sid for e in events[n0:]):
                cdp.send('Target.getTargets'); time.sleep(0.1)
            got = [e[1] for e in events[n0:] if e[0] == sid]
            expr = '(' + DUMP_JS + ')()'
            if got:
                cf = got[0]['callFrames']; ent['paused'] = True
                ent['js'] = ['%s %s:%d:%d' % (f.get('functionName') or '<anon>', f['url'][-40:], f['location']['lineNumber'], f['location']['columnNumber']) for f in cf[:80]]
                names = json.dumps([f.get('functionName') or '' for f in cf[:80]])
                r = call(sid, 'Debugger.evaluateOnCallFrame', {'callFrameId': cf[0]['callFrameId'], 'expression': expr, 'returnByValue': True})
                ent['dump'] = r.get('result', {}).get('result', {}).get('value') or r
                r = call(sid, 'Debugger.evaluateOnCallFrame', {'callFrameId': cf[0]['callFrameId'], 'returnByValue': True,
                         'expression': '(n=>n.map(x=>{try{return globalThis.EaglerJvmTranslator.compiledMethodName(x)}catch(e){return null}}))(%s)' % names})
                ent['jsJava'] = r.get('result', {}).get('result', {}).get('value')
                # W3 probe: in the frames of the listed Java methods, summarise the local objects of the listed classes
                # (their c2me/light/pool/sched fields: null or set), to see whether mixin field initializers ran.
                try: ent['probe'] = frame_probe(call, sid, cf, ent['jsJava'] or [])
                except Exception as e: ent['probe'] = 'ERR ' + str(e)[:300]
                call(sid, 'Debugger.resume')
            else:
                ent['paused'] = False
                r = call(sid, 'Runtime.evaluate', {'expression': expr, 'returnByValue': True})
                ent['dump'] = r.get('result', {}).get('result', {}).get('value') or r
            call(sid, 'Debugger.disable')
            cdp.send('Target.detachFromTarget', {'sessionId': sid})
        except Exception as e:
            ent['err'] = str(e)[:400]
        try:
            if isinstance(ent.get('dump'), str): ent['dump'] = json.loads(ent['dump'])
        except Exception: pass
        res.append(ent)
    try: cdp.detach()
    except Exception: pass
    Path(outpath).write_text(json.dumps(res, indent=1), encoding='utf-8')
    return '%d workers -> %s' % (len(res), outpath)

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
        if os.environ.get('SEED_FILES'):
            # W3: extra files (test configs) seeded into Webcraft's file store, SEED_FILES="/config/x.toml=C:\local;..."
            # stored as one part under "\x01<path>\x010", the same key layout as the save parts
            # js_bridge's jvmfs keeps /config files in localStorage as "eagler.jvmfs.<path>" = "b64:<base64>" (files up
            # to 256 KiB); the server worker reads /config through the page (readVfsFile).
            extra = {}
            for item in os.environ['SEED_FILES'].split(';'):
                dbp, _, lp = item.partition('=')
                extra['eagler.jvmfs.' + dbp] = 'b64:' + base64.b64encode(Path(lp).read_bytes()).decode()
            if jars is None and not os.environ.get('SEED_SAVE'): page.goto(seed.as_uri())
            page.evaluate('''kv=>{for(const [k,v] of Object.entries(kv))localStorage.setItem(k,v)}''', extra)
            # W3 (run s3, 19:55): Webcraft keeps the mods' /config files in the IndexedDB 'files' store under
            # "\x01<path>\x010" (s3's key listing: "\x01/config/appleskin.json5\x010", ...); zconfig read 256 (its default)
            # in s2c because only localStorage was seeded. Seed that store too.
            idb = {'\x01' + k[len('eagler.jvmfs.'):] + '\x010': v[4:] for k, v in extra.items()}
            page.evaluate('''async parts=>{const db=await new Promise((ok,bad)=>{const req=indexedDB.open('minecraft_web263');req.onupgradeneeded=()=>req.result.createObjectStore('files');req.onsuccess=()=>ok(req.result);req.onerror=()=>bad(req.error)});for(const [k,b64] of Object.entries(parts)){const s=atob(b64);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);await new Promise((ok,bad)=>{const tx=db.transaction('files','readwrite');tx.objectStore('files').put(u.buffer,k);tx.oncomplete=ok;tx.onerror=()=>bad(tx.error)})}db.close()}''', idb)
            say('seeded files', json.dumps(sorted(extra)), 'and IndexedDB', json.dumps(sorted(idb)))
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
                elif kind == 'wdump':
                    # W3 diagnostic (test runs only): Java threads (translator fibers) of every JVM runtime in the page
                    # and in each dedicated worker (Webcraft's server runs in a worker). wdump:<file>
                    res = {'page': None, 'workers': []}
                    try: res['page'] = json.loads(page.evaluate(DUMP_JS))
                    except Exception as e: res['page'] = 'ERR ' + str(e)[:300]
                    for w in page.workers:
                        ent = {'url': w.url[:120]}
                        try: ent['dump'] = json.loads(w.evaluate(DUMP_JS))
                        except Exception as e: ent['dump'] = 'ERR ' + str(e)[:300]
                        res['workers'].append(ent)
                    Path(arg).write_text(json.dumps(res, indent=1), encoding='utf-8'); say('WDUMP', len(res['workers']), 'workers ->', arg)
                elif kind == 'cdpstack':
                    # W3 diagnostic: pause every worker target through CDP and record its JS call stack (works even when
                    # the worker's event loop is busy, where wdump would hang). cdpstack:<file>
                    say('CDPSTACK', cdp_stacks(browser, arg))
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
