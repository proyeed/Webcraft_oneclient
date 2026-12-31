"""S22 diag 551 (measurement only, do NOT fold in): applied after 550 (anchors are 550's own text).
On the first hit and every 64th hit of each cached call site it also runs the OLD resolution (the code 550 skips)
and compares class, alias and resolved method object with the cached ones. Counts per realm, logged every 15 s:
  [S22check] {"hitS":..,"cmpS":..,"difS":..,"objS":..,"misS":..,"stS":..,"hitP":..,"cmpP":..,"difP":..,"objP":..,"misP":..,"stP":..,"ex":[..]}
difS/difP = class, alias or method differs (objS/objP = only the method record object differs while fn and owner
are the same; counted apart, also reported). misS/misP = calls that ran the old code, stS/stP = site caches stored.
Writes S22\\diag\\551-S22-diag.json."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S22-b93-interp-calls'
R550 = json.load(open(os.path.join(S, 'recipes', '550-S22-interp-call-site-cache.json'), encoding='utf-8'))
t = open(os.path.join(S, 'scratch', 'translator-550.js'), encoding='utf-8').read()
FN = ('function __s22c(){var c=globalThis.__s22C;if(!c){c=globalThis.__s22C={hitS:0,cmpS:0,difS:0,objS:0,misS:0,stS:0,hitP:0,cmpP:0,difP:0,objP:0,misP:0,stP:0,ex:[]};'
      'var side="undefined"==typeof document?"worker":"page";setInterval(function(){console.info("[S22check] "+side+" "+JSON.stringify(c))},15e3)}return c}'
      'function __s22d(c,k,z,o,x){var same=o===z.n||o&&z.n&&o.fn===z.n.fn&&o.owner===z.n.owner;if(x||!same){c["dif"+k]++;c.ex.length<12&&c.ex.push(k+" "+x+" "+(z.n&&z.n.owner&&z.n.owner.name)+" vs "+(o&&o.owner&&o.owner.name))}else o!==z.n&&c["obj"+k]++}'
      'function __s22cmpS(l,L,z){var c=__s22c();c.hitS++;z.h=(0|z.h)+1;if(1!==z.h&&0!=z.h%64)return;c.cmpS++;'
      'var C=l.loadClass(L.owner),w=l.resolveMemberAlias(L.owner,L.name),n;'
      'n=(n=l._lookupMethodHierarchy(C,w,L.descriptor,!1)||(w!==L.name?l._lookupMethodHierarchy(C,L.name,L.descriptor,!1):null))||!C.isNative||C.isStub?n:l._shadowStaticMethod(C,w,L.descriptor);'
      '__s22d(c,"S",z,n,C!==z.C?"cls":w!==z.w?"alias":"")}'
      'function __s22cmpP(l,L,z,t){var c=__s22c();c.hitP++;z.h=(0|z.h)+1;if(1!==z.h&&0!=z.h%64)return;c.cmpP++;'
      'var e=l._resolveClassNoInit(L.owner),a=l.resolveMemberAlias(L.owner,L.name),e0=e,n=null;'
      'if("<init>"===a)return void __s22d(c,"P",z,null,"init");'
      'e&&!e.isInterface&&t&&t.parsed&&0!=(32&t.parsed.accessFlags)&&t.superName&&e.name!==t.name&&l._isAssignableFrom(t.superName,e.name)&&(e=l._resolveClassNoInit(t.superName));'
      'n=l._lookupMethodHierarchy(e,a,L.descriptor,!0,null,null,!0)||(a!==L.name?l._lookupMethodHierarchy(e,L.name,L.descriptor,!0,null,null,!0):null);'
      '__s22d(c,"P",z,n,e!==z.E?"cls":a!==z.a?"alias":"")}')
E = [
    ('S22-551a-diag-fns', 'function __s22ok(', FN + 'function __s22ok('),
    ('S22-551b-static-hit', 'C=__z.C,w=__z.w,n=__z.n/*S22H1*/;', '(C=__z.C,w=__z.w,n=__z.n,__s22cmpS(l,L,__z))/*S22H1*/;'),
    ('S22-551c-static-miss', 'else{C=l.loadClass(L.owner),w=', 'else{__s22c().misS++,C=l.loadClass(L.owner),w='),
    ('S22-551d-static-store', ',L.__s22s={e:__ze,C:C,w:w,n:n,sc:C._scache})/*S22M1*/', ',__s22c().stS++,L.__s22s={e:__ze,C:C,w:w,n:n,sc:C._scache})/*S22M1*/'),
    # ('S22-551e-special-hit', 'e=__z.E,a=__z.a,n=__z.n/*S22H2*/;', '(e=__z.E,a=__z.a,n=__z.n,__s22cmpP(l,L,__z,s.cls))/*S22H2*/;'),
    # ('S22-551f-special-miss', 'else if(e=l._resolveClassNoInit(L.owner),a=', 'else if(__s22c().misP++,e=l._resolveClassNoInit(L.owner),a='),
    # ('S22-551g-special-store', '&&(L.__s22p={e:__ze,', '&&(__s22c().stP++,L.__s22p={e:__ze,'),
]
R = []
for nm, a, r in E:
    assert t.count(a) == 1, (nm, t.count(a))
    t = t.replace(a, r, 1)
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
os.makedirs(os.path.join(S, 'diag'), exist_ok=True)
json.dump(R, open(os.path.join(S, 'diag', '551-S22-diag.json'), 'w', encoding='utf-8'), indent=1)
open(os.path.join(S, 'scratch', 'translator-551.js'), 'w', encoding='utf-8').write(t)
print('ok x1', [x['id'] for x in R])
