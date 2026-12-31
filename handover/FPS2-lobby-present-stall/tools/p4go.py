"""p4go.py TAG HTML SPEC step ...  -> watch.py (exit / 5-min silence / P4_MAX cap, default 900 s) around locked.py and p4-run.py.
Profile: P90-4-b90-start\prof-TAG (deleted before and after the run = clean localStorage/IndexedDB)."""
import sys, os, json, subprocess
from pathlib import Path
H = Path(__file__).resolve().parent.parent
tag, html, spec, steps = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
cmd = [sys.executable, str(H / 'tools' / 'locked.py')] + (['--slot1-only'] if os.environ.get('T36_SLOT1') == '1' else []) + [sys.executable, str(H / 'tools' / 'p4-run.py'), html, spec, tag] + steps
cf = H / 'logs' / (tag + '.cmd.json'); cf.write_text(json.dumps(cmd), encoding='utf-8')
env = dict(os.environ, P4_TAG=tag, PYTHONUNBUFFERED='1', PROFILE=str(H / ('prof-' + tag)))
sys.exit(subprocess.run([sys.executable, str(H / 'tools' / 'watch.py'), str(H / 'logs' / (tag + '.stdout')),
                         '--also', str(H / 'logs' / (tag + '.console.log')), '--max', os.environ.get('P4_MAX', '900'),
                         '--silence', '300', '--cmdfile', str(cf)], env=env).returncode)
