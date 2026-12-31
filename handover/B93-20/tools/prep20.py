"""B93-20 prep: (1) recipe 322 hardening B93-19's 320 in place; (2) S15's 320 copied as 321 (ids unchanged otherwise);
(3) build93_11.py learns B93_FIRST_PORTS (dirs placed before B93-3\\ports\\*), for MIX2."""
import json, os, re
HO = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
R = HO + r'\B93-20\recipes'
os.makedirs(R, exist_ok=True)
fix = [
    # writeBuffer: all diagnostic work inside try, so a bad view or offset can never stop the real write
    {"id": "B93-20-320-writebuffer-guard", "target": "jvm:js_translator.js",
     "anchor": 'wrap(Q,"writeBuffer",function(o,t,a){S.backend="WebGPU";',
     "replacement": 'wrap(Q,"writeBuffer",function(o,t,a){try{S.backend="WebGPU";', "count": 1},
    {"id": "B93-20-320-writebuffer-guard-end", "target": "jvm:js_translator.js",
     "anchor": 'v&&proj(v,0)}return o.apply(t,a)});wrap(Q,"submit"',
     "replacement": 'v&&proj(v,0)}}catch(e){}return o.apply(t,a)});wrap(Q,"submit"', "count": 1},
    # bufferSubData: same
    {"id": "B93-20-320-buffersubdata-guard", "target": "jvm:js_translator.js",
     "anchor": 'wrap(GP,"bufferSubData",function(o,t,a){if(S.backend==="?")',
     "replacement": 'wrap(GP,"bufferSubData",function(o,t,a){try{if(S.backend==="?")', "count": 1},
    {"id": "B93-20-320-buffersubdata-guard-end", "target": "jvm:js_translator.js",
     "anchor": 'v&&proj(v,0)}}return o.apply(t,a)});(function loop(){S.frames++;g.requestAnimationFrame(loop)})();',
     # also drop 320's own forever-rAF loop: during start-up it went through the loader's rAF shim (a 20 ms timer race per
     # call, S1/S7), which is extra main-thread work on a cold start; frames are counted from submits instead
     "replacement": 'v&&proj(v,0)}}}catch(e){}return o.apply(t,a)});', "count": 1},
    {"id": "B93-20-320-frames-from-submits", "target": "jvm:js_translator.js",
     "anchor": '| browser frames "+S.frames+',
     "replacement": '| frames (submits) "+S.sub+', "count": 1},
]
json.dump(fix, open(R + r'\322-B93-20-harden-320.json', 'w', encoding='utf-8'), indent=1)
s15 = json.load(open(HO + r'\S15-71s-stall\recipes\320-S15-long-task-culprit.json', encoding='utf-8'))
json.dump(s15, open(R + r'\321-S15-long-task-culprit.json', 'w', encoding='utf-8'), indent=1)
print('S15 entries', [r['id'] for r in s15])
b = HO + r'\B93-11\tools\build93_11.py'
t = open(b, encoding='utf-8').read()
if 'B93_FIRST_PORTS' not in t:
    t = t.replace("for d in sorted(p for p in (B6 / 'ports').iterdir()",
                  "for d in [x for x in os.environ.get('B93_FIRST_PORTS', '').split(';') if x]: cmd += ['--ports', d]\nfor d in sorted(p for p in (B6 / 'ports').iterdir()", 1)
    open(b, 'w', encoding='utf-8').write(t)
print('build93_11 first-ports:', 'B93_FIRST_PORTS' in open(b, encoding='utf-8').read())
x = open(HO + r'\B93-19-gpudiag\recipes\320-B93-19-gpu-line.json', encoding='utf-8').read()
for r in fix: print(r['id'], 'anchor in 320 x%d' % json.loads(x)[0]['replacement'].count(r['anchor']))
