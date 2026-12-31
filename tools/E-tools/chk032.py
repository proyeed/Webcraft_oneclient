"""Apply recipe 032 to the x-a5 extracted copies (into x-032\\), check each anchor hits once, then syntax-check."""
import json, os, subprocess
R = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes\\032-engine-mixin-field-inits.json'
ET = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
os.makedirs(ET + r'\x-032', exist_ok=True)
for r in json.load(open(R, encoding='utf-8')):
    f = r['target'].split(':', 1)[1]
    s = open(ET + '\\x-a5\\jvm\\' + f, encoding='utf-8').read()
    print(r['id'], 'hits', s.count(r['anchor']))
    out = ET + '\\x-032\\' + f
    open(out, 'w', encoding='utf-8').write(s.replace(r['anchor'], r['replacement'], 1))
    env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
    p = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', '--check', out], capture_output=True, text=True, env=env)
    print('  syntax', p.returncode, (p.stderr or p.stdout)[:400])
