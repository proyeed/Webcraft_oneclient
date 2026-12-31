import json, os, re, subprocess, sys, tempfile

OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A15-reload-loop\196-A15-restart-chain-ends.json'
CW = 'typeof console!=="undefined"&&console.warn&&console.warn('
CI = 'typeof console!=="undefined"&&console.info&&console.info('

recipe = [
    {
        "id": "A15-196-isolation-keeps-start-count",
        "target": "jvm:js_translator.js",
        "anchor": 'if(Ps(n,{set:j,originFiles:_,failedMods:f,recoverTries:1+v,open:r.open||""}))return Rs(0),{action:"reload",isolated:!0',
        "replacement": 'if(Ps(n,{set:j,originFiles:_,failedMods:f,recoverTries:1+v,open:r.open||""}))return(' + CW + '"[mods] A15: restart "+(1+v)+" of 2 without "+c.name+"; modded starts in a row without a menu: "+Rs())),{action:"reload",isolated:!0',
        "count": 1,
        "note": "A15: an automatic 'restart without <mod>' no longer resets Webcraft's own 'did not start 3 times in a row' count (minecraft.webmods.engineTries). Before, every isolation reset it to 0, so when the restart note was lost the page could isolate and reload forever. The count is still reset by a menu (engineTitle), by the final 'start without mods' step and by the safe start itself. No mod is skipped beyond what the isolation already skips.",
    },
    {
        "id": "A15-196-restart-note-age",
        "target": "jvm:js_translator.js",
        "anchor": 'void 0===i._ts||Number.isFinite(i._ts)&&!(6e4<=Date.now()-i._ts))',
        "replacement": 'void 0===i._ts||Number.isFinite(i._ts)&&!(3e5<=Date.now()-i._ts)||(' + CW + '"[mods] A15: restart note dropped, written "+Math.round((Date.now()-i._ts)/1e3)+" s ago (limit 300 s)"),!1))',
        "count": 1,
        "note": "A15: the one-use restart note (sessionStorage minecraft.webmods.session, which carries recoverTries and the mod to skip) is kept for 300 s instead of 60 s, so a slow reload of the 134 MB page no longer throws it away and restarts the isolation count at 0. A dropped note now prints a Console line.",
    },
    {
        "id": "A15-196-restart-note-read-line",
        "target": "jvm:js_translator.js",
        "anchor": 'if(!t)try{e.localStorage.removeItem(Is+".fb")}catch(e){}return i}',
        "replacement": 'if(!t)try{e.localStorage.removeItem(Is+".fb")}catch(e){}' + CI + '"[mods] A15: restart note read, "+(0|i.recoverTries)+" automatic restart(s) so far"+("string"==typeof i.held?", starting without mods once":"")+" ("+Math.round((Date.now()-(i._ts||Date.now()))/1e3)+" s old)");return i}',
        "count": 1,
        "note": "A15: Console tell only. Says when the restart note reached the next start.",
    },
]

with open(OUT, 'w', encoding='utf-8') as fh:
    json.dump(recipe, fh, indent=1, ensure_ascii=False)
    fh.write('\n')

NODE = r'C:\Program Files\KiroCrew\KiroCrew.exe'
targets = {
    'stock beta.90 (tools\\x90)': r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\x90\jvm\js_translator.js',
    'b90-1 (p1\\x-out)': r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\p1\x-out\jvm\js_translator.js',
    'b88-3 (p4\\x-out)': r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\p4\x-out\jvm\js_translator.js',
}
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
for name, path in targets.items():
    s = open(path, encoding='utf-8').read()
    counts = [s.count(e['anchor']) for e in recipe]
    for e in recipe:
        s = s.replace(e['anchor'], e['replacement'], 1)
    tmp = os.path.join(tempfile.gettempdir(), 'a15-check.js')
    open(tmp, 'w', encoding='utf-8').write(s)
    r = subprocess.run([NODE, '--check', tmp], env=env, capture_output=True, text=True)
    print(name, 'anchors', counts, 'node --check rc', r.returncode, (r.stderr or '')[:300])
