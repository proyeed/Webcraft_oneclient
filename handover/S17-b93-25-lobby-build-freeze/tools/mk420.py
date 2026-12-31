import json
a = 'if(!n._bgActiveFiber&&!n._bgSteppingFromMain&&!n._bgSteppingInSpin&&n.hasBackgroundWork()){var s=kc.nowMs()-t;n._bgSteppingInSpin=!0;'
r = ('var __s16n=kc.nowMs(),__s16s=__s16n-t;'
     # S16: a back-edge trip steps background threads only when this call's own loop has run 2 ms or more (long loops and spin waits: as before)
     # or when the main thread has gone 16 ms since the last trip that stepped them. Short loops called thousands of times in a row
     # (Lithium naiveInitializeData, 4096 back-edges per section) used to step 4 ms of background threads on every call.
     'if(!n._bgActiveFiber&&!n._bgSteppingFromMain&&!n._bgSteppingInSpin&&(2<=__s16s||16<=__s16n-(n.__s16last||0)||(n.__s16skip=(n.__s16skip||0)+1,1===n.__s16skip&&console.info("[S16] background threads are stepped from short main-thread loops at most once per 16 ms (a loop running 2 ms or more steps them as before)"),!1))&&n.hasBackgroundWork()){n.__s16last=__s16n;var s=__s16s;n._bgSteppingInSpin=!0;')
json.dump([{"id": "S16-420-trip-bg-step-pacing", "target": "jvm:js_translator.js", "anchor": a, "replacement": r}],
          open(r'recipes\420-S16-trip-bg-step-pacing.json', 'w', encoding='utf-8'), indent=1)
src = open(r'src\jvm_js_translator.js', encoding='utf-8').read()
assert src.count(a) == 1
out = src.replace(a, r)
open(r'src\patched-420.js', 'w', encoding='utf-8').write(out)
print('ok')
