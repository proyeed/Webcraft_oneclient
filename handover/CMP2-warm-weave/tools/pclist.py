import json, glob, os
D = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP2-warm-weave'
m = {}
for f in glob.glob(os.path.join(D, 'scratch', 'plug', '*', '*.class')):
    n = os.path.basename(f)[:-6].replace('_', '/')
    m[n] = f
for f in glob.glob(os.path.join(D, 'scratch', 'mf', '**', '*.class'), recursive=True):
    n = os.path.relpath(f, os.path.join(D, 'scratch', 'mf'))[:-6].replace('\\', '/'); m[n] = f
json.dump(m, open(os.path.join(D, 'logs', 'plugin-classes.json'), 'w'), indent=1); print(len(m))
