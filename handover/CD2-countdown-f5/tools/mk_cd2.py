# CD2: writes recipe 781 (exact edits to boot:4, on top of S10-215, S11-290 and CD1-780) and a patched slot4 for t_cd2.js.
# usage: python mk_cd2.py <b93-37 slot4.bin> <out recipe.json> <out patched slot4.bin>
import json, sys
E = [
    ('CD2-781a-wheel-from-now',
     'V=R&&null!=R.shown?R.shown:60*+m[2]+ +m[3]',
     # S11's paint took S10's last shown value as "now". After a main-thread block S7 repaints the box (its note changes on
     # the Console lines logged during the block) before S10's next 1 s tick, so the wheel was set back up to the value from
     # before the block and then counted down from there through the next block (T36: 1:32 at 64.7 s with 74 s left; T37P:
     # 1:24 at 39 s with 59 s left). Take off the time since that tick; an up-to-date wheel is then left alone.
     'V=R&&null!=R.shown?Math.max(0,R.shown-(R.lastT&&!R.done?(now-R.lastT)/1e3:0)):60*+m[2]+ +m[3]'),
    ('CD2-781b-warm-boot-line',
     'if(S.step===0&&0===e.indexOf("[mods] client mixin timing:"))',
     # an F5 reuses the mod engine and Mixin cache; "warm-boot mod engine hit" comes about 1 s in, the mixin line only ~20 s
     # in. Take the warm/cold kind from the first line, so the warm step shape is used from the start (781d).
     'if(S.step===0&&0<=e.indexOf("warm-boot mod engine hit"))S.cold=!1;else if(S.step===0&&0===e.indexOf("[mods] client mixin timing:"))'),
    ('CD2-781b2-expect-warm-for-this-build',
     'S.src=mine?"this build"',
     # this build already has a record here, so its Mixin cache is stored: expect a warm start until the Console says otherwise
     'S.cold=!mine;S.src=mine?"this build"'),
    ('CD2-781c-reload-retry-is-not-pass2',
     'else if(0<=e.indexOf("Reloading ResourceManager:")){S.pass++;',
     # b93-37 (T37, every start): "Resource reload failed, restoring default packs" and then a second "Reloading
     # ResourceManager". S10 read that retry as b90's resource pass 2 (+72 s pass 2 and +33 s finish from b90 numbers, and it
     # dropped the menu step). It is the same pass run again: restart the pass timer, keep the time lost in S.rf.
     'else if(0<=e.indexOf("Resource reload failed")){S.rfl=1}else if(0<=e.indexOf("Reloading ResourceManager:")){if(S.rfl&&S.pass){var tr=performance.now();S.rfl=0;S.rf=(S.rf||0)+tr-S.stepT;S.stepT=tr;S.stepL=0;S.sm=[];return}S.pass++;'),
    ('CD2-781d-record-lost-reload-time',
     'r={ms:S.ms,ln:S.ln,cv:S.cv,p2:S.p2,om:S.om,cold:S.cold}',
     'r={ms:S.ms,ln:S.ln,cv:S.cv,p2:S.p2,om:S.om,cold:S.cold,rf:S.rf||0}'),
    ('CD2-781e-history-in-this-kind',
     'B[s]=h&&h.ms&&h.ms[s]>0?h.ms[s]:R[s]*(hs>0?hs/rs:1)}',
     # history from a cold start used as is for a warm F5 (and the other way round): rescale each step by the b93 step shape
     # (780a, warm/cold). X = reload time lost last start (781c), expected again until this start's pass 1 ends.
     'B[s]=h&&h.ms&&h.ms[s]>0?h.ms[s]*(null==h.cold||h.cold===S.cold?1:R[s]/__s10REF[h.cold?"cold":"warm"][s]):R[s]*(hs>0?hs/rs:1)}var X=h&&h.rf>0&&!S.rf?h.rf:0;'),
    ('CD2-781f-expect-lost-reload',
     'var el=t-S.stepT,E=B[cur]*k,rc=Math.max(0,E-el),kf=el>E?Math.min(6,(a+el)/(b+B[cur])):k,L=h&&h.ln&&h.ln[cur]||0;\nif(L>50&&S.stepL>0&&el>3e3){',
     'var Xc="pass1"===cur?X:0,el=t-S.stepT,E=(B[cur]+Xc)*k,rc=Math.max(0,E-el),kf=el>E?Math.min(6,(a+el)/(b+B[cur]+Xc)):k,L=h&&h.ln&&h.ln[cur]||0;\nif(L>50&&S.stepL>0&&el>3e3&&!Xc){'),
    ('CD2-781g-expect-lost-reload-later',
     'for(i=S.step+1;i<st.length;i++)rc+=B[st[i]]*kf;',
     'for(i=S.step+1;i<st.length;i++)rc+=(B[st[i]]+("pass1"===st[i]?X:0))*kf;'),
    ('CD2-781h-done-box-css-hide',
     'S.line="Start-up took "+__s10fmt(t/1e3);__s10show();',
     # the 8 s setTimeout that clears "Start-up took" waits for the main thread, which the lobby build blocks for 14-20 s
     # right then (T37P: box 24 s). A CSS opacity animation runs on the compositor during the block; it ends at 8 s.
     'S.line="Start-up took "+__s10fmt(t/1e3);__s10show();try{var d=__s7s.el;if(d){if(!S.ks){S.ks=1;var y=document.createElement("style");y.textContent="@keyframes s10gone{to{opacity:0}}";(document.head||document.documentElement).appendChild(y)}S.hb=S.base||"";d.style.animation="s10gone .3s linear 8s forwards"}}catch(x){}'),
    ('CD2-781i-box-back-for-new-text',
     'S.base=t;var l=S.line;',
     # a later, different S7 note (a resource pass in the menu or in a world) shows again
     'S.hb!=null&&t&&t!==S.hb&&(S.hb=null,__s7s.el&&(__s7s.el.style.animation=""));S.base=t;var l=S.line;'),
]
E += [
    ('CD2-781j-speed-with-compile',
     'S.ms[s]>0&&("compile"!==s||!h||h.cold===S.cold)&&(a+=S.ms[s],b+=B[s])',
     # 780c left a cold/warm-mismatched compile out of the speed factor; 781e now rescales it, so this start's own compile
     # time counts (T37P F5: compile 14.9 s for 21.6 s expected, the whole F5 ran ~28% faster than its cold start)
     'S.ms[s]>0&&(a+=S.ms[s],b+=B[s])'),
    ('CD2-781l-speed-prior',
     'var k=b>0?a/b:1;h&&b<5e3&&(k=1);',
     # with history, shrink the speed factor toward 1 by 1.5 expected compile steps, so one step alone cannot swing it
     # (T36L2 F5 compile was 8% fast but its menu step was not faster at all); scales with the device's own speed
     'var k=b>0?h?(a+1.5*B[st[0]])/(b+1.5*B[st[0]]):a/b:1;h&&b<5e3&&(k=1);'),
    ('CD2-781k-faster-down-with-history',
     'v=T<v?v-(v-T)*.35:v+Math.min(3,(T-v)*.35)',
     # F5 pages get few free 1 s ticks (T37P F5: 2 between 18.5 s and 38 s); with history, close 60% of a downward gap per
     # tick instead of 35%. First starts (no history) keep 35%. Upward moves keep the +3 s cap.
     'v=T<v?v-(v-T)*(S.hist?.6:.35):v+Math.min(3,(T-v)*.35)'),
]
s = open(sys.argv[1], 'rb').read().decode('utf-8')
rec = []
for i, a, r in E:
    n = s.count(a)
    assert n == 1, (i, n)
    s = s.replace(a, r)
    rec.append({'id': i, 'target': 'boot:4', 'anchor': a, 'replacement': r})
for i, a, r in E:
    assert s.count(r) == 1, ('replacement not once', i)
json.dump(rec, open(sys.argv[2], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
open(sys.argv[3], 'wb').write(s.encode('utf-8'))
print('ok', len(rec), 'entries')
