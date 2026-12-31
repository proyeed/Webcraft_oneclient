"""S32 recipe 620: the hooked-method wrapper (translator; one closure per engine-hooked game method, ~45 M calls in
resource reload pass 1) stops doing two Map lookups per call for its before/after listener lists.

Old, on every call:  l = 0<tn.size ? tn.get(f) : void 0 ;  s = 0<an.size ? an.get(f) : void 0   (f = "cls.key", fixed per wrapper)
tn / an are `let` Maps in one translator scope. tools\\refs.js (scope-exact, eslint-scope) shows their only writes are
  preWatch:  r=tn.get(n); r||(r=[],tn.set(n,r)); r.push(a)      nn:  r=an.get(n); r||(r=[],an.set(n,r)); r.push(a)
No delete, no clear, no reassignment, no escape. So a key, once present, keeps the SAME array forever (later
watchers are pushed into it), and an absent key can only become present through those two .set calls.
New: a counter per map (S32tg / S32ag) is bumped right after each .set. Each wrapper keeps the value it got and the
counter it saw. Present value -> reused (same array object as tn.get(f) would return). Absent and counter unchanged
-> still absent (void 0, as old). Counter changed -> looks up again, exactly as old.
Writes S32\\recipes\\620-S32-hook-listener-gen.json; checks every anchor x1 and the new names x0 in both b93-32 dumps."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S32-resource-pass1'
B = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src'
LOG = ('globalThis.__s32hl||(globalThis.__s32hl=1,console.info("[S32] hooked-method wrapper: before/after listener lists '
       'are looked up again only after a new listener key is added"))')
E = [
    ('S32-620a-gen-vars', 'let tn=new Map,an=new Map;', 'let tn=new Map,an=new Map,S32tg=0,S32ag=0;'),
    ('S32-620b-after-set', 'function nn(e,t,a){let n=e+"."+t,r=an.get(n);r||(r=[],an.set(n,r)),r.push(a);',
     'function nn(e,t,a){let n=e+"."+t,r=an.get(n);r||(r=[],an.set(n,r),S32ag++),r.push(a);'),
    ('S32-620c-before-set', 'preWatch:function(e,t,a){let n=e+"."+t,r=tn.get(n);r||(r=[],tn.set(n,r)),r.push(a);',
     'preWatch:function(e,t,a){let n=e+"."+t,r=tn.get(n);r||(r=[],tn.set(n,r),S32tg++),r.push(a);'),
    ('S32-620d-wrapper-slots', 'g=null,r=(null!==C&&C.set(f,0),function(t,e,...a){',
     'g=null,S32l=(' + LOG + ',void 0),S32lv=-1,S32s=void 0,S32sv=-1,r=(null!==C&&C.set(f,0),function(t,e,...a){'),
    ('S32-620e-wrapper-lookup', 'var n,r,i,l=0<tn.size?tn.get(f):void 0,s=0<an.size?an.get(f):void 0;',
     'var n,r,i,l=void 0!==S32l?S32l:S32lv===S32tg?void 0:(S32lv=S32tg,S32l=tn.get(f)),'
     's=void 0!==S32s?S32s:S32sv===S32ag?void 0:(S32sv=S32ag,S32s=an.get(f));'),
]
for d in ('b32L', 'b32P'):
    tr = open(os.path.join(B, d, 'jvm_js_translator.js'), encoding='utf-8').read()
    for nm in ('S32tg', 'S32ag', 'S32l', 'S32s', '__s32hl'):
        assert tr.count(nm) == 0, (d, nm)
    for i, a, r in E:
        assert tr.count(a) == 1, (d, i, tr.count(a))
    print(d, 'anchors x1, new names x0')
R = [dict(id=i, target='jvm:js_translator.js', anchor=a, replacement=r) for i, a, r in E]
os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
json.dump(R, open(os.path.join(S, 'recipes', '620-S32-hook-listener-gen.json'), 'w', encoding='utf-8', newline='\n'), indent=1)
print('wrote', [x['id'] for x in R])
