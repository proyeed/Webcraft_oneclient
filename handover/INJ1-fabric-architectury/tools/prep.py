"""INJ1: one zip with the mod files the harness needs, nested jars flattened, first path wins (Webcraft's own
Fabric API first, as the loader picks the newer module), every b93-32 port entry applied to the bytes it matches
(the page does the same in webcraftSourcePort). Extra port dirs (INJ1's own) go first when given.
usage: prep.py OUT.zip [EXTRA_PORT_DIR ...]"""
import zipfile, io, os, sys, base64
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from reapply import load_ports
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
dirs = list(sys.argv[2:])
dirs += [os.path.join(H, 'MIX2-polydium-oneconfig', 'ports')]
dirs += sorted(os.path.join(H, 'B93-3', 'ports', d) for d in os.listdir(os.path.join(H, 'B93-3', 'ports')))
dirs += sorted(os.path.join(H, 'B90-beta90', 'p1', 'ports', d) for d in os.listdir(os.path.join(H, 'B90-beta90', 'p1', 'ports')))
dirs += [os.path.join(H, 'P1-pruned-injectors', 'ports'), os.path.join(H, 'NET1-polyplus-connection', 'ports'), os.path.join(H, 'P90-4-b90-start', 'ports', 'P90-4')]
ports = {base64.b64decode(e['original']): (base64.b64decode(e['ported']), e['name']) for e in reversed(load_ports(dirs))}
out = {}; applied = []
def walk(z):
    for n in z.namelist():
        if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n)))); continue
        if n in out or n.endswith('/'): continue
        b = z.read(n)
        if b in ports: applied.append((n, ports[b][1][:90])); b = ports[b][0]
        out[n] = b
walk(zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\engine\fabric-api.jar'))
for j in ['polyplus-2.4.1+26.2.jar', 'collective-26.2.0-8.67.jar', 'architectury-fabric-21.2.14.jar', 'betterscreens-4.0.4+26.2-fabric.jar', 'fabric-api-0.161.0+26.2.jar']:
    walk(zipfile.ZipFile(os.path.join(M, j)))
with zipfile.ZipFile(sys.argv[1], 'w') as z:
    for n, b in out.items(): z.writestr(n, b)
print(len(out), 'files,', len(ports), 'port entries,', len(applied), 'applied')
for a in applied:
    if any(k in a[0] for k in ('OnlineServer', 'ServerPlayerGameMode', 'polyplus/mixin/client/MixinOnline', 'modprotocol')): print('  applied', a)
