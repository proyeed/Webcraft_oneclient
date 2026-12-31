"""S21 diag 598 (measurement only, never fold in): counts resolveClassName calls / cache misses / cache clears,
hooked-method wrapper calls, and the background interpreter's invokestatic/invokespecial, logged every 5 s as [S21diag]."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S21-b93-startup-profile'
tr = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S20-b93-lookup-paths\src\s19L\jvm_js_translator.js', encoding='utf-8').read()
INIT = ('var S21=globalThis.__S21c||(globalThis.__S21c={n:0,miss:0,clr:0,r:0,bs:0,bsp:0,bv:0,ex:[]},'
        'setInterval(function(){var c=globalThis.__S21c;console.info("[S21diag] "+JSON.stringify({t:Math.round(performance.now()),n:c.n,miss:c.miss,clr:c.clr,r:c.r,bs:c.bs,bsp:c.bsp,bv:c.bv,ex:c.ex}))},5000),globalThis.__S21c);')
a1 = 'var a=i.get(t);if(void 0!==a)return a;32768<=i.size&&i.clear();'
r1 = (INIT + 'S21.n++;var a=i.get(t);if(void 0!==a)return a;S21.miss++;'
      '32768<=i.size&&(S21.clr++,S21.ex.length<12&&S21.ex.push(Math.round(performance.now())+":"+String(t).slice(0,60)),i.clear());')
a2 = '(t,e,...a){h&&d._restoredInit&&2!==d.initState&&t._ensureInitialized(d),null!==C&&C.set(f,C.get(f)+1),'
r2 = '(t,e,...a){globalThis.__S21c&&globalThis.__S21c.r++,h&&d._restoredInit&&2!==d.initState&&t._ensureInitialized(d),null!==C&&C.set(f,C.get(f)+1),'
a3 = 'else if(S){var C=l.loadClass(L.owner),w=l.resolveMemberAlias(L.owner,L.name);'
r3 = 'else if(S){globalThis.__S21c&&globalThis.__S21c.bs++;var C=l.loadClass(L.owner),w=l.resolveMemberAlias(L.owner,L.name);'
a4 = 'else if(183===u){let e=l._resolveClassNoInit(L.owner),t,a=l.resolveMemberAlias(L.owner,L.name);'
r4 = 'else if(183===u){globalThis.__S21c&&globalThis.__S21c.bsp++;let e=l._resolveClassNoInit(L.owner),t,a=l.resolveMemberAlias(L.owner,L.name);'
a5 = 'if(!i){var Ra,M,E,__q=L.__s1v,'
r5 = 'if(!i){globalThis.__S21c&&globalThis.__S21c.bv++;var Ra,M,E,__q=L.__s1v,'
R = []
for a, r, nm in [(a1, r1, 'S21-598a-rcn-count'), (a2, r2, 'S21-598b-hook-count'), (a3, r3, 'S21-598c-bg-static'),
                 (a4, r4, 'S21-598d-bg-special'), (a5, r5, 'S21-598e-bg-virtual')]:
    assert tr.count(a) == 1, (nm, tr.count(a))
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
os.makedirs(os.path.join(S, 'diag'), exist_ok=True)
json.dump(R, open(os.path.join(S, 'diag', '598-S21-diag.json'), 'w', encoding='utf-8'), indent=1)
print('ok x1', [x['id'] for x in R])
