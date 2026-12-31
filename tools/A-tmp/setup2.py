import os, shutil, glob
W = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work'
A = W + r'\webcraft-A'; A2 = W + r'\webcraft-A2'
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70'
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A-oneclient-ui'
os.makedirs(A2, exist_ok=True)
for d in ('logs', 'shots', 'ports', 'recipes', 'tools', 'dump'):
    os.makedirs(os.path.join(A2, d), exist_ok=True)
for f in glob.glob(D + r'\tools\*.py') + glob.glob(D + r'\tools\*.cjs'):
    shutil.copy2(f, os.path.join(A2, 'tools', os.path.basename(f)))
for f in ('a-test.py', 'a_lock.py', 'a_mem.py', 'a-traces.py', 'a-pp6.json', 'steps-onboard.json', 'steps-lobby.json',
          'engine-mixins-asm.jar', 'a-list-engine.cjs', 'unpack-engine-tool.js'):
    shutil.copy2(os.path.join(A, f), os.path.join(A2, f))
for f in glob.glob(A + r'\*.java') + glob.glob(A + r'\*.class'):
    shutil.copy2(f, os.path.join(A2, os.path.basename(f)))
# A's 25 port entries (A2 owns them now)
for f in glob.glob(H + r'\ports\*.json'):
    if os.path.basename(f) != 'A-source-ports.json':
        shutil.copy2(f, os.path.join(A2, 'ports', 'A-' + os.path.basename(f)))
print(sorted(os.listdir(os.path.join(A2, 'tools'))))
print(len(os.listdir(os.path.join(A2, 'ports'))), 'port files')
