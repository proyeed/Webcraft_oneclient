"""B34S: build the RULE1 harness class set from the COMBINED b93-34s page.
The two RULE1 classes (particle_core rule1, polytone jar bytes) are taken from the page's own port table (dumped translator),
not from RULE1's files; every other class (Mojang/original/mutant/b93port) is a byte copy of RULE1\\classes.
usage: mkclasses.py <dumped jvm_js_translator.js> <outdir>"""
import sys, os, re, json, base64, hashlib, shutil
R = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RULE1-particles-polytone'
tr, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
t = open(tr, encoding='utf-8').read()
m = re.search(r'const webcraftSourcePorts=(\[.*?\]);const webcraftSourcePortsByLength=', t, re.S)
ports = json.loads(m.group(1))
rule1 = json.load(open(os.path.join(R, 'ports', 'RULE1-ports.json'), encoding='utf-8'))
for f in os.listdir(os.path.join(R, 'classes')):
    shutil.copyfile(os.path.join(R, 'classes', f), os.path.join(out, f))
names = {0: 'particle_core-ParticleGroupCountMixin-rule1.class', 1: 'polytone-ParticleGroupMixin-original.class'}
for i, e in enumerate(rule1):
    hits = [p for p in ports if p['original'] == e['original']]
    assert len(hits) == 1, (i, len(hits))
    b = base64.b64decode(hits[0]['ported'])
    ref = open(os.path.join(R, 'classes', names[i]), 'rb').read()
    open(os.path.join(out, names[i]), 'wb').write(b)
    print('page entry', i, hits[0]['name'][:60], '| entries with this original x', len(hits), '| bytes', len(b),
          '| sha256', hashlib.sha256(b).hexdigest().upper(), '| == RULE1 class file', b == ref)
