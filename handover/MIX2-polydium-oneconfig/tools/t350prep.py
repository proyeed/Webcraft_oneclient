"""MIX2 t350 prep: (1) applies recipe 350's 4 entries to B93-15's extracted Lithium translator (x15L) and extracts the patched
webcraftRememberServerRoots; (2) writes the 140 jars' top-level fabric.mod.json data for the Node test."""
import json, re, zipfile, glob, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
t = open(H + r'\B93-15\x15L\jvm\js_translator.js', encoding='utf-8').read()
for e in json.load(open(H + r'\MIX2-polydium-oneconfig\recipes\350-MIX2-server-sends-client-deps.json')):
    n = t.count(e['anchor']); assert n == e['count'], (e['id'], n); t = t.replace(e['anchor'], e['replacement']); print('applied', e['id'], 'x%d' % n)
i = t.index('function webcraftRememberServerRoots('); j = t.index('return roots}', i) + len('return roots}')
fn = t[i:j]
k = t.index('function webcraftServerJars('); k2 = t.index('return selected}', k) + len('return selected}')
open('test350/fn.js', 'w', encoding='utf-8').write('const webcraftServerRoots=new WeakMap;\n' + fn + '\n' + t[k:k2] + '\nmodule.exports={webcraftRememberServerRoots,webcraftServerJars,webcraftServerRoots};\n')
print('plan record:', 'provides:tc(a.json.provides)?a.json.provides.map(String):[]})' in t)
mods = []
for f in sorted(glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar')):
    z = zipfile.ZipFile(f)
    try: fm = json.loads(z.read('fabric.mod.json').decode('utf-8', 'replace'), strict=False)
    except Exception: continue
    mods.append({'filename': os.path.basename(f), 'id': fm.get('id'), 'environment': fm.get('environment', '*'),
                 'provides': fm.get('provides', []), 'depends': fm.get('depends', {}) or {}})
json.dump(mods, open('test350/mods140.json', 'w'), indent=0)
print(len(mods), 'top-level fabric mods')
