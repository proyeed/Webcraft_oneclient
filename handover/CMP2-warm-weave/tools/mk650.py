"""CMP2: build recipe 650 from the effective (ported/remapped) plugin bytes.
- extracts Polydium's mixin-name tests from postApply (aload_3; ldc S; String.endsWith|startsWith|equals) and
  FAR_SKY_MIXINS from <clinit>, in both accepted byte variants, and asserts they are equal;
- extracts ModernFix's equals test;
- writes tools/cmp2rule.js (the rule factory, readable), recipes/650-CMP2-inert-plugin-callbacks.json,
  scratch/old.js / new.js (b93-32 translator without/with 650) and a mutant rule (one Polydium test dropped)."""
import re, json, os, hashlib, glob
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave'
C1 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile'
def tests(text, header):
    i = text.index(header); j = text.find('\n\n', i); b = text[i:j]
    ins = re.findall(r'\n[ \t]+(\d+): (\w+)[ \t]*([^\n]*)', b); out = []; flagged = []
    for k in range(2, len(ins)):
        m = re.search(r'Method java/lang/String\.(endsWith|startsWith|equals|contains):', ins[k][2])
        if m and ins[k - 2][1] == 'aload_3' and ins[k - 1][1] in ('ldc', 'ldc_w') and '// String ' in ins[k - 1][2]:
            s = ins[k - 1][2].split('// String ', 1)[1]
            gated = k >= 4 and ins[k - 4][1] == 'getstatic' and 'SODIUM_PREFIXED_WRITER' in ins[k - 4][2]
            (flagged if gated else out).append([m.group(1), s])
    return out, flagged
def far(text):
    i = text.index('static {};'); b = text[i:]
    j = b.index('Field FAR_SKY_MIXINS:'); seg = b[:j]; seg = seg[seg.rfind('anewarray'):]
    return re.findall(r'// String (\S+)', seg)
H = 'public void postApply(java.lang.String, org.objectweb.asm.tree.ClassNode, java.lang.String, org.spongepowered.asm.mixin.extensibility.IMixinInfo);'
pv = {}
for v in ('org_polyfrost_polydium_mixin_PolydiumMixinPlugin.u8.txt', 'org_polyfrost_polydium_mixin_PolydiumMixinPlugin.ported.u8.txt'):
    t = open(os.path.join(D, 'scratch', 'eff', v), encoding='utf-8').read()
    pv[v] = (tests(t, H), far(t))
a, b = list(pv.values())
assert a == b, 'variants differ'
(ptests, pflag), pfar = a
assert all(m == 'endsWith' for m, _ in ptests) and len(pflag) == 1 and pflag[0][0] == 'startsWith', (ptests, pflag)
mf = open(glob.glob(os.path.join(D, 'scratch', 'plug', 'modernfix-common.mixins.json', '*.u8.txt'))[0], encoding='utf-8').read()
mtests, mflag = tests(mf, H); assert mflag == [] and [m for m, _ in mtests] == ['equals'], mtests
eff = {}
for l in open(os.path.join(D, 'logs', 'effbytes.txt'), encoding='utf-8-sig'):
    if l.startswith('{'):
        o = json.loads(l)
        if 'effective' in o: eff.setdefault(o['name'], set()).add(o['effective'])
        if 'portedOnly' in o: eff.setdefault(o['name'], set()).add(o['portedOnly'])
def S(n): return sorted(eff[n])
REAL = {  # pluginClassNames.py mangled '_' in names; map to the real internal names
 'com/ishland/c2me/opts/allocs/MixinPlugin': 'com/ishland/c2me/opts/allocs/MixinPlugin',
}
rules = {
 'org/polyfrost/polydium/mixin/PolydiumMixinPlugin': {'cls': {'org/polyfrost/polydium/mixin/PolydiumMixinPlugin': S('org/polyfrost/polydium/mixin/PolydiumMixinPlugin')},
    'absent': [], 'flag': ['org/polyfrost/polydium/mixin/PolydiumMixinPlugin', 'SODIUM_PREFIXED_WRITER', pflag[0][1]],
    'ends': [s for _, s in ptests] + pfar, 'eq': []},
 'org/embeddedt/modernfix/core/ModernFixMixinPlugin': {'cls': {n: S(n) for n in ('org/embeddedt/modernfix/core/ModernFixMixinPlugin', 'org/embeddedt/modernfix/platform/ModernFixPlatformHooks',
    'org/embeddedt/modernfix/platform/PlatformHookLoader', 'org/embeddedt/modernfix/platform/fabric/ModernFixPlatformHooksImpl')},
    'absent': ['org/embeddedt/modernfix/platform/neoforge/ModernFixPlatformHooksImpl'], 'flag': None, 'ends': [], 'eq': [s for _, s in mtests]},
 'me/lucko/spark/fabric/plugin/FabricSparkMixinPlugin': {'cls': {'me/lucko/spark/fabric/plugin/FabricSparkMixinPlugin': S('me/lucko/spark/fabric/plugin/FabricSparkMixinPlugin')}, 'absent': [], 'flag': None, 'ends': [], 'eq': []},
 'org/polyfrost/crashpatch/plugin/MixinPlugin': {'cls': {'org/polyfrost/crashpatch/plugin/MixinPlugin': S('org/polyfrost/crashpatch/plugin/MixinPlugin')}, 'absent': [], 'flag': None, 'ends': [], 'eq': []},
 'com/ishland/c2me/opts/allocs/MixinPlugin': {'cls': {'com/ishland/c2me/opts/allocs/MixinPlugin': S('com/ishland/c2me/opts/allocs/MixinPlugin'),
    'com/ishland/c2me/base/common/ModuleMixinPlugin': S('com/ishland/c2me/base/common/ModuleMixinPlugin')}, 'absent': [], 'flag': None, 'ends': [], 'eq': []},
}
json.dump(rules, open(os.path.join(D, 'logs', 'rules.json'), 'w'), indent=1)
RULE_JS = open(os.path.join(D, 'tools', 'cmp2rule.src.js'), encoding='utf-8').read().strip()
def factory(rules):
    js = RULE_JS.replace('__RULES__', json.dumps(rules, separators=(',', ':')))
    return js
F = factory(rules)
open(os.path.join(D, 'scratch', 'factory.js'), 'w', encoding='utf-8', newline='').write(F)
tr = {k: open(p, encoding='utf-8').read() for k, p in (('lithium', os.path.join(C1, 'src', 'b32L', 'jvm_js_translator.js')),
      ('plain', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src\b32P\jvm_js_translator.js'))}
A1 = 'for(i of l.interfaces)if(e(i,a))return!0;return!1}catch(e){return!0}}(L,new Set);for(v of e(q.invokeInterface(a,s+"IMixinConfig","getTargets","()Ljava/util/Set;",xc))){'
R1 = 'for(i of l.interfaces)if(e(i,a))return!0;return!1}catch(e){return!0}}(L,new Set),CMP2r=S&&j&&!b&&!d.has(_)&&L?(globalThis.__cmp2R||(globalThis.__cmp2R=' + F + '))(q,L):null;for(v of e(q.invokeInterface(a,s+"IMixinConfig","getTargets","()Ljava/util/Set;",xc))){'
A2 = 'var O=q.invokeInterface(I,s+"IMixinInfo","getClassName",Kc,xc).replace(/\\./g,"/");S&&(c.add(y),'
R2 = 'var O=q.invokeInterface(I,s+"IMixinInfo","getClassName",Kc,xc).replace(/\\./g,"/");S&&!(CMP2r&&CMP2r(O.replace(/\\//g,".")))&&(c.add(y),'
for k, t in tr.items():
    assert t.count(A1) == 1 and t.count(A2) == 1, (k, t.count(A1), t.count(A2))
    assert 'CMP2r' not in t and '__cmp2R' not in t
recipe = [{"id": "CMP2-650a-inert-plugin-rule", "target": "jvm:js_translator.js", "anchor": A1, "replacement": R1},
          {"id": "CMP2-650b-inert-plugin-use", "target": "jvm:js_translator.js", "anchor": A2, "replacement": R2}]
os.makedirs(os.path.join(D, 'recipes'), exist_ok=True)
p = os.path.join(D, 'recipes', '650-CMP2-inert-plugin-callbacks.json')
json.dump(recipe, open(p, 'w', encoding='utf-8', newline='\n'), indent=1, ensure_ascii=False); open(p, 'a', newline='\n').write('\n')
# mutant: Polydium rule without one of its tests (the 3rd) -> must be caught by the cross-check
mr = json.loads(json.dumps(rules)); dropped = mr['org/polyfrost/polydium/mixin/PolydiumMixinPlugin']['ends'].pop(2)
open(os.path.join(D, 'scratch', 'factory-mut.js'), 'w', encoding='utf-8', newline='').write(factory(mr))
print('polydium ends', len(rules['org/polyfrost/polydium/mixin/PolydiumMixinPlugin']['ends']), 'flagged', pflag, 'modernfix eq', mtests, 'mutant dropped', dropped)
print('recipe', p, os.path.getsize(p))
