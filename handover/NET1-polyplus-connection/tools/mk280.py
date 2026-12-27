r"""NET1: write recipes\280-NET1-browser-fetch.json, then check it statically:
 1. apply_recipe (B90-beta90\tools\reapply.py's own function) on the stock beta.93 translator and on the built
    b93-11 / b93-11-lithium translators (B93-11\x11, x11L): anchor count, how it matched;
 2. write each patched translator to work\ and run `node --check` on it (KiroCrew.exe as node);
 3. tools\t280.js: evaluates the inserted native with stand-ins for Y/W/U/ia and a fake fetch.
"""
import json, os, subprocess, sys
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
N = os.path.join(H, 'NET1-polyplus-connection')
sys.path.insert(0, os.path.join(H, 'B90-beta90', 'tools'))
import reapply  # noqa: E402

ANCHOR = ('function ia(e,t){e=e&&(e._raw||e._str||e._uri||e._url)||"";if(iu(e))throw gh("network",e,t),'
          'W(lc+"SecurityException","Access to protected auth domain blocked: "+lu(e))}')
native = open(os.path.join(N, 'src', 'browser-fetch-native.js'), encoding='utf-8').read().strip()
recipe = [{
    "id": "NET1-280-browser-fetch-native",
    "why": ("NET1: native class webcraft/net/BrowserFetch (browser fetch() with method, URL, headers, body), called by the "
            "NET1 port of PolyPlus's Ktor CIOEngine.execute. Inserted right after Webcraft's own auth-domain guard ia(), "
            "in the same scope as the URLConnection/HttpClient natives, and every request runs ia() first."),
    "target": "jvm:js_translator.js",
    "anchor": ANCHOR,
    "replacement": ANCHOR + native,
    "binds": {"Y": 'Y("java/net/URLConnection",{methods:{"<init>(Ljava/net/URL;)V"(e){ia(e,"URLConnection.<init>")',
              "U": 'if(n){t=U._openResourceStream(n,!0);if(t)return t;'},
}]
os.makedirs(os.path.join(N, 'recipes'), exist_ok=True)
rp = os.path.join(N, 'recipes', '280-NET1-browser-fetch.json')
json.dump(recipe, open(rp, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote', rp, os.path.getsize(rp), 'bytes')

NODE = r'C:\Program Files\KiroCrew\KiroCrew.exe'
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
targets = {'stock-b93': os.path.join(H, 'B8-b93', 'x93', 'jvm', 'js_translator.js'),
           'built-b93-11': os.path.join(H, 'B93-11', 'x11', 'jvm', 'js_translator.js'),
           'built-b93-11-lithium': os.path.join(H, 'B93-11', 'x11L', 'jvm', 'js_translator.js')}
ok = True
for tag, path in targets.items():
    if not os.path.exists(path):
        print(tag, 'MISSING', path); ok = False; continue
    src = open(path, encoding='utf-8').read()
    try:
        out, how = reapply.apply_recipe(src, recipe[0], {})
    except Exception as e:
        print(tag, 'FAIL', e); ok = False; continue
    added = len(out) - len(src)
    op = os.path.join(N, 'work', 'patched-' + tag + '.js')
    open(op, 'w', encoding='utf-8').write(out)
    r = subprocess.run([NODE, '--check', op], env=env, capture_output=True, text=True)
    print(tag, how, '+%d chars' % added, 'BrowserFetch x%d' % out.count('Y("webcraft/net/BrowserFetch"'),
          'node --check', 'ok' if r.returncode == 0 else 'FAIL ' + r.stderr[:400])
    ok = ok and r.returncode == 0
    os.remove(op)
r = subprocess.run([NODE, os.path.join(N, 'tools', 't280.js'), rp], env=env, capture_output=True, text=True)
print(r.stdout.strip()); print(r.stderr.strip()[:800])
ok = ok and r.returncode == 0
print('ALL OK' if ok else 'SOME CHECK FAILED')
sys.exit(0 if ok else 1)
