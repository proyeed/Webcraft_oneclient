"""MIX2 chkbuild: open each scratch build, read its jvm:js_translator.js, and check (1) recipe 350's text,
(2) the webcraftSourcePorts table: for each MIX2 original, the FIRST entry (what webcraftSourcePort uses) is the MIX2 one."""
import sys, json, glob, re
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
M = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\MIX2-polydium-oneconfig'
mine = [json.load(open(f)) for f in sorted(glob.glob(M + r'\ports\*.json'))]
for b in ['mix2-b93-15L-scratch.html', 'mix2-b93-15-scratch.html']:
    h = Html(M + '\\build\\' + b); mem = h.jvm_members()
    key = [k for k in (mem.keys() if isinstance(mem, dict) else [m[0] for m in mem]) if 'js_translator' in str(k)][0]
    t = mem[key] if isinstance(mem, dict) else dict(mem)[key]
    t = t.decode('utf-8') if isinstance(t, (bytes, bytearray)) else t
    print('==', b, '| translator', len(t), 'chars')
    for s in ['provides:tc(a.json.provides)?a.json.provides.map(String):[]}', 'function webcraftRememberServerRoots(jars,loader,planned)', 'roots=webcraftRememberServerRoots(all,loader,loader.plan(all,{side:"server"}))', 'webcraftRememberServerRoots(a,n,n.plan(a,{side:"server"}));', '[MIX2] server plan also transfers', 'if("crashpatch"===String(a.json.id||"").toLowerCase())return i(!0),0;']:
        print('  x%d' % t.count(s), s[:80])
    i = t.index('const webcraftSourcePorts='); j = t.index(';const webcraftSourcePortsByLength', i)
    ports = json.loads(t[i + len('const webcraftSourcePorts='):j])
    print('  port table entries', len(ports))
    for e in mine:
        same = [p for p in ports if p['original'] == e['original']]
        first = same[0] if same else None
        print('  %-5s %s (entries for this original: %d, first is MIX2: %s)' % ('OK' if first and first['ported'] == e['ported'] else 'BAD', e['name'][:60], len(same), bool(first and first['ported'] == e['ported'])))
