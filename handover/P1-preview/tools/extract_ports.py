"""Pull webcraftGpuRelocations and webcraftSourcePorts out of a patched translator into JSON files.
usage: extract_ports.py patched_translator.js out_dir"""
import sys, re, json, os, base64
t = open(sys.argv[1], encoding='utf-8').read(); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
a = t.index('const webcraftGpuRelocations='); b = t.index(';const webcraftSourcePorts=', a)
gpu = json.loads(t[a + len('const webcraftGpuRelocations='):b])
c = b + len(';const webcraftSourcePorts='); d = t.index('];const webcraftSourcePortsByLength', c) + 1
arr = t[c:d]
arr = re.sub(r'([{,])(original|ported|length|name):', r'\1"\2":', arr)
ports = json.loads(arr)
for e in ports: assert len(base64.b64decode(e['original'])) == e['length'], e['name']
json.dump(gpu, open(os.path.join(out, 'gpu-relocations.json'), 'w'), indent=0)
pd = os.path.join(out, 'ports'); os.makedirs(pd, exist_ok=True)
json.dump(ports, open(os.path.join(pd, '000-v29-ports.json'), 'w'), separators=(',', ':'))
names = {}
for e in ports: names[e['name']] = names.get(e['name'], 0) + 1
print('gpu', len(gpu), 'ports', len(ports), 'distinct names', len(names))
for k, v in sorted(names.items()): print('  %3d  %s' % (v, k))
