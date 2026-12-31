import pickle, collections
P = pickle.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S33-mixin-setup\logs\s21prof1.cpuprofile.s33.pkl', 'rb'))
n = [x for x in P['nodes'] if x['callFrame']['functionName'].startswith('jvm__')][:5]
for x in n: print(x['callFrame'])
