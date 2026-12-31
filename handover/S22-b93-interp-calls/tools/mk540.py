"""S21 recipe 540: the hooked-method wrapper (translator, the function made for every engine-hooked game method;
about 90 million calls on a 140-mod cold start to the lobby) skips its per-call method-def lookup when the
method's own key cannot name an Immutable* parameter.

Old, on every call:  M1m = "<clinit>()V"===m ? d._engInit : d.methodDefs[m];  M1x = M1m._m1ImmArgs (memo of the
params of M1m.descriptor that are one of 4 Guava Immutable* types, or null); if M1x, copy such args with copyOf.
M1x can be non-null only when M1m.descriptor contains "Lcom/google/common/collect/Immutable". Method defs are stored
under key name+descriptor, so m (the key) then contains that text too. New: once per wrapper (at hook install)
S21k = m.indexOf("Lcom/google/common/collect/Immutable") >= 0; when false, M1m is left undefined, which makes the
block do nothing, the same as old's M1x === null. When true, the old lookup runs as before.
Writes S21\\recipes\\540-S21-hook-m1-key-test.json; anchors checked x1 against the b93-27 dump (S20\\src\\s19L)."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S21-b93-startup-profile'
tr = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S20-b93-lookup-paths\src\s19L\jvm_js_translator.js', encoding='utf-8').read()
IMM = '"Lcom/google/common/collect/Immutable"'
LOG = ('globalThis.__s21hk||(globalThis.__s21hk=1,console.info("[S21] hooked-method wrapper: the per-call method-def lookup '
       'for Immutable* args runs only for methods whose key names an Immutable* type"))')
a1 = 'f=s+"."+m,g=null,r=(null!==C&&C.set(f,0),function(t,e,...a){'
r1 = 'f=s+"."+m,S21k=(' + LOG + ',0<=m.indexOf(' + IMM + ')),g=null,r=(null!==C&&C.set(f,0),function(t,e,...a){'
a2 = '{var M1m="<clinit>()V"===m?d._engInit:d.methodDefs[m],M1x=M1m?M1m._m1ImmArgs:null;'
r2 = '{var M1m=S21k?"<clinit>()V"===m?d._engInit:d.methodDefs[m]:void 0,M1x=M1m?M1m._m1ImmArgs:null;'
assert tr.count('S21k') == 0
R = []
for a, r, nm in [(a1, r1, 'S21-540a-hook-key-flag'), (a2, r2, 'S21-540b-hook-m1-skip')]:
    assert tr.count(a) == 1, (nm, tr.count(a))
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
json.dump(R, open(os.path.join(S, 'recipes', '540-S21-hook-m1-key-test.json'), 'w', encoding='utf-8'), indent=1)
print('ok x1', [x['id'] for x in R])
