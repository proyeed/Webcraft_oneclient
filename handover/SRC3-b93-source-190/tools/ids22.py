import sys, json, re
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
src = open(H/'SRC3-b93-source-190'/'tools'/'build22.py', encoding='utf-8-sig').read()
ns = {}
for kind in ('plain', 'lithium'):
    g = {}; exec(src.split('base =')[0].replace('kind = sys.argv[1]', 'kind=%r' % kind).replace("verify = '--verify-b93-20' in sys.argv", 'verify=False'), g)
    dirs = g['COMMON_A'] + (g['PLAIN_B'] if kind == 'plain' else g['LITH_B']) + g['REST'] + g['NEW']
    base = 'B93-3\\recipes' if kind == 'plain' else 'B93-3\\recipesL'
    ids = []
    for d in [H/base] + [H/d/'recipes' for d in dirs]:
        for f in sorted(Path(d).glob('*.json')): ids += [r['id'] for r in json.load(open(f, encoding='utf-8'))]
    raw = (H/'CR1-lobby-crash'/('p21' if kind=='plain' else 'p21L')/'build.log').read_bytes()
    log = raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8', 'replace')
    got = re.findall(r'^\s+(?:ok|skip|FAIL)\s+(\S+)', log, re.M)
    print(kind, 'now', len(ids), 'p21 log', len(got), 'same order:', ids == got)
    if ids != got:
        print(' only now:', [i for i in ids if i not in got][:20]); print(' only log:', [i for i in got if i not in ids][:20])
