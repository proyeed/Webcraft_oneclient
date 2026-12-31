"""S21 diag 599 (measurement only, never fold in): recipe 540 plus a check. On the first call and every 64th call of
each wrapper whose key has no Immutable* text (the calls 540 lets skip the lookup), it also does the old lookup
(d.methodDefs[m] / d._engInit) and works out the old M1x from that def's descriptor; counts 'bad' when old M1x would
be non-null (old would have copied an arg) and 'keyMis' when the def's name+descriptor differs from the key m.
Logs [S21check] every 10 s with the counts, wrapper counts and the listener-map sizes."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S21-b93-startup-profile'
R = json.load(open(os.path.join(S, 'recipes', '540-S21-hook-m1-key-test.json'), encoding='utf-8'))
a1, r1 = R[0]['anchor'], R[0]['replacement']
a2, r2 = R[1]['anchor'], R[1]['replacement']
Q = ('(globalThis.__S21q||(globalThis.__S21q={calls:0,cmp:0,bad:0,keyMis:0,noDef:0,clinitCmp:0,staticCmp:0,wr:0,wrImm:0,wrClinit:0},'
     'setInterval(function(){var q=globalThis.__S21q;console.info("[S21check] "+JSON.stringify(q)+" tn "+tn.size+" an "+an.size+" differs "+q.bad)},10000),globalThis.__S21q))')
# install: count wrappers (and Immutable-key ones, <clinit> ones)
r1d = r1.replace('g=null,r=(', 'S21n=0,S21Q=' + Q + ',S21W=(S21Q.wr++,S21k&&S21Q.wrImm++,"<clinit>()V"===m&&S21Q.wrClinit++),g=null,r=(', 1)
CHK = ('S21Q.calls++;if(!S21k&&0==(63&S21n++)){S21Q.cmp++;"<clinit>()V"===m&&S21Q.clinitCmp++;h&&S21Q.staticCmp++;'
       'var S21om="<clinit>()V"===m?d._engInit:d.methodDefs[m];'
       'if(!S21om)S21Q.noDef++;else{var S21ox=S21om._m1ImmArgs;'
       'if(void 0===S21ox){var S21p=ih(S21om.descriptor).params;S21ox=null;for(var S21i=0;S21i<S21p.length;S21i++)'
       '"Lcom/google/common/collect/ImmutableList;"!==S21p[S21i]&&"Lcom/google/common/collect/ImmutableCollection;"!==S21p[S21i]&&'
       '"Lcom/google/common/collect/ImmutableSet;"!==S21p[S21i]&&"Lcom/google/common/collect/ImmutableMap;"!==S21p[S21i]||(S21ox=1)}'
       'S21ox&&(S21Q.bad++,S21Q.bad<=10&&console.warn("[S21check] differs: "+f+" "+S21om.descriptor));'
       '"<clinit>()V"!==m&&S21om.name+S21om.descriptor!==m&&(S21Q.keyMis++,S21Q.keyMis<=10&&console.warn("[S21check] key mismatch: "+f+" def "+S21om.name+S21om.descriptor))}}')
r2d = CHK + r2
assert r2.startswith('{var M1m=')
os.makedirs(os.path.join(S, 'diag'), exist_ok=True)
json.dump([dict(id='S21-599a-hook-key-flag-diag', target='jvm:js_translator.js', anchor=a1, replacement=r1d),
           dict(id='S21-599b-hook-m1-skip-check', target='jvm:js_translator.js', anchor=a2, replacement=r2d)],
          open(os.path.join(S, 'diag', '599-S21-diag.json'), 'w', encoding='utf-8'), indent=1)
print('ok')
