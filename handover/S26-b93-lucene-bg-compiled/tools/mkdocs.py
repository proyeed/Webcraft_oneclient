"""S26: real mod UI text for the probe: values of assets/*/lang/en_us.json in the 140 mod jars (config titles and
descriptions are a large part of SmartSearch's OneConfig corpus). One document per line: 1-4 consecutive strings joined."""
import zipfile, glob, json, os, re
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
out = []
for jp in sorted(glob.glob(os.path.join(D, '*.jar'))):
    try: z = zipfile.ZipFile(jp)
    except Exception: continue
    for n in z.namelist():
        if re.match(r'assets/[^/]+/lang/en_us\.json$', n):
            try: j = json.loads(z.read(n).decode('utf-8', 'replace'))
            except Exception: continue
            vals = [v for v in j.values() if isinstance(v, str) and v.strip()]
            for i in range(0, len(vals), 3):
                out.append(' '.join(vals[i:i + 3]).replace('\r', ' ').replace('\n', '\\n'))
S = os.path.join(os.path.dirname(__file__), '..', 'scratch')
open(os.path.join(S, 'docs-all.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
step = max(1, len(out) // 2440)
sel = out[::step][:2440]
open(os.path.join(S, 'docs.txt'), 'w', encoding='utf-8').write('\n'.join(sel) + '\n')
print('docs all', len(out), 'selected', len(sel), 'chars', sum(len(x) for x in sel))
