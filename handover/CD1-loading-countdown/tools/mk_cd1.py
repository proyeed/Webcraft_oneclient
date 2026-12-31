# CD1: writes recipe 780 (three exact edits to S10-215's countdown in boot:4) and a patched slot4 for the offline harness.
# usage: python mk_cd1.py <built slot4.bin> <out recipe.json> <out patched slot4.bin>
import json, sys
E = [
    ('CD1-780a-b93-step-shape',
     'var __s10REF={cold:{compile:34e3,start:22e3,pass1:39e3,menu:97e3,pass2:72e3,finish:33e3},warm:{compile:26e3,start:17e3,pass1:37e3,menu:62e3,pass2:67e3,finish:21e3}};',
     # b93 shape: mean of T29-b93-29-test t29L+t29P (cold first start, F5; b93-29 is the newest build with full logs). pass2/finish keep b90's numbers; they are used only
     # if a pass 2 line really comes (b93 has none since S8).
     'var __s10REF={cold:{compile:23.1e3,start:17.5e3,pass1:32.6e3,menu:29.5e3,pass2:72e3,finish:33e3},warm:{compile:17.8e3,start:14.4e3,pass1:31.6e3,menu:24.6e3,pass2:67e3,finish:21e3}};'),
    ('CD1-780b-no-pass2-by-default',
     'S.p2=!S.om||!!(S.hist&&S.hist.om&&S.hist.p2);',
     # b93 (S8) runs one resource pass even with no options.txt (T25/T29 cold starts: 1 "Reloading ResourceManager" each),
     # so a missing options.txt no longer means pass 2. Expect it only when this device's last start really had one.
     'S.p2=!!(S.hist&&S.hist.om&&S.hist.p2);'),
    ('CD1-780c-speed-without-cold-warm-compile',
     'for(i=0;i<S.step;i++){s=st[i];S.ms[s]>0&&(a+=S.ms[s],b+=B[s])}',
     # a warm compile (reused Mixin cache) is ~25% shorter than the cold one in the history, but the later steps are not:
     # leave compile out of the speed factor when this start and the history differ in cold/warm.
     'for(i=0;i<S.step;i++){s=st[i];S.ms[s]>0&&("compile"!==s||!h||h.cold===S.cold)&&(a+=S.ms[s],b+=B[s])}'),
    ('CD1-780d-lobby-time-from-console',
     'function __s10h(e){var S=__s10;if(S.done||!S.steps||"string"!=typeof e)return;S.stepL++;',
     # the lobby build freezes the main thread for 14-20 s right after the first lobby frame (T29P: 14.1 s stall at 102.5 s),
     # so the 1 s tick saw the lobby late and "Start-up took" read up to 22 s long. Console lines keep coming during that
     # freeze, so take the lobby time on the first line after W() has set C.titleSeen (the hook runs before W).
     'function __s10h(e){var S=__s10;if(S.done||!S.steps||"string"!=typeof e)return;S.stepL++;if(C.titleSeen&&!S.titleT&&(S.titleT=performance.now(),!S.p2&&S.step<=3)){try{__s10go("menu");__s10end(S.titleT)}catch(x){}return}'),
]
s = open(sys.argv[1], 'rb').read().decode('utf-8')
rec = []
for i, a, r in E:
    n = s.count(a)
    assert n == 1, (i, n)
    s = s.replace(a, r)
    rec.append({'id': i, 'target': 'boot:4', 'anchor': a, 'replacement': r})
json.dump(rec, open(sys.argv[2], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
open(sys.argv[3], 'wb').write(s.encode('utf-8'))
print('ok', len(rec), 'entries')
