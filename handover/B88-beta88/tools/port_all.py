"""port_all.py [ids...]: srcport every B88 recipe that the source branch does not carry yet, in apply order; one commit per recipe."""
import sys, os, json, glob, subprocess, io, contextlib, traceback
T = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(T); sys.path.insert(0, T)
import srcport
WT = os.path.join(B, 'src-b88'); W = os.path.join(WT, 'target_teavm_263', 'wasm-gc')
FILES = {'jvm:js_translator.js': 'minecraft-web-jvm-translator.js', 'jvm:js_bridge.js': 'minecraft-web-jvm-bridge.js',
         'js_all:js_modrinth.js': 'minecraft-web-modrinth.js'}
cov = set(json.load(open(os.path.join(B, 'source', 'ALL-u2-coverage.b84.json'), encoding='utf-8'))['recipes'])
SKIP = {'S5-160-hold-finds-nest-readers', 'S5-160-no-setter-keeps-value', 'S5-160-no-setter-holds'}  # S5's own beta.88 patch
only = set(sys.argv[1:])
done = set(open(os.path.join(B, 'verify', 'ported.txt')).read().split()) if os.path.exists(os.path.join(B, 'verify', 'ported.txt')) else set()
for f in sorted(glob.glob(os.path.join(B, 'recipes', '*.json'))):
    for r in json.load(open(f, encoding='utf-8')):
        i = r['id']
        if i in cov or i in SKIP or i in done or (only and i not in only): continue
        if r['target'] not in FILES: print('MANUAL', i, r['target'], flush=True); continue
        src = os.path.join(W, FILES[r['target']])
        try:
            srcport.port(src, r['target'], f, i)
            subprocess.run(['git', '-C', WT, '-c', 'user.name=Kiro-B88', '-c', 'user.email=b88@local', 'commit', '-q', '-am', 'B88 source: ' + i + ' (' + os.path.basename(f) + ')'], check=True)
            open(os.path.join(B, 'verify', 'ported.txt'), 'a').write(i + '\n')
            print('PORTED', i, flush=True)
        except BaseException as e:
            subprocess.run(['git', '-C', WT, 'checkout', '--', '.'])
            print('FAILED', i, repr(e)[:600], flush=True)
