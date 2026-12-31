"""WGP1: jar names JJ's tab loaded (from his saved Console log) vs the 141 jars the test seeds."""
import re, glob, os
J = r'C:\Users\JJ\.kiro\crew\uploads\e8f6e958ca634657921ebbdfc7fdd2a3_webcraft-console-webcraft-v31-preview-b93-36s-lithium-20261228-1436-now.log'
pat = re.compile(r'\(([^()]+?\.jar)\)')
jj = set(pat.findall(open(J, encoding='utf-8', errors='replace').read()))
ours = {os.path.basename(p) for p in glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar')} | {'webcraft-awt-standins.jar'}
r1 = set(pat.findall(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\WGP1-webgpu-security-fallback\logs\r1.console.log', encoding='utf-8', errors='replace').read()))
print('jars named in JJ log', len(jj), '| named in r1 log', len(r1), '| seeded', len(ours))
print('in JJ log, not seeded:', sorted(jj - ours))
print('in JJ log, not in r1 log:', sorted(jj - r1))
