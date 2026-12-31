"""a-cycle.py TAG JOBS SUBSET [env K=V ...] - build A-TAG.html then test it; output to logs/TAG.build and logs/TAG.stdout,
writes logs/TAG.done when finished (for background runs)."""
import os, sys, subprocess
from pathlib import Path
r = Path(__file__).resolve().parent
tag, jobs, subset = sys.argv[1:4]
env = dict(os.environ)
env.setdefault('EXTRA_JARS', str(r / 'standins' / 'webcraft-awt-standins.jar'))
env.setdefault('WAIT', '150'); env.setdefault('SETTLE', '30'); env.setdefault('DISMISS', '1')
for kv in sys.argv[4:]:
    k, v = kv.split('=', 1); env[k] = v
(r / 'logs' / f'{tag}.done').unlink(missing_ok=True)
if jobs != '-':
    with open(r / 'logs' / f'{tag}.build', 'w') as f:
        b = subprocess.run([sys.executable, str(r / 'a-build.py'), tag, jobs], stdout=f, stderr=subprocess.STDOUT, env=env)
    if b.returncode != 0:
        (r / 'logs' / f'{tag}.done').write_text('build failed'); sys.exit(1)
html = env.get('HTML', f'A-{tag}.html')
with open(r / 'logs' / f'{tag}.stdout', 'w') as f:
    t = subprocess.run([sys.executable, str(r / 'a-test.py'), html, subset, tag], stdout=f, stderr=subprocess.STDOUT, env=env)
(r / 'logs' / f'{tag}.done').write_text(f'test rc={t.returncode}')
