import subprocess, os, sys
env = dict(os.environ, ELECTRON_RUN_AS_NODE='1')
for f in sys.argv[1:]:
    r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', '--check', f], env=env, capture_output=True, text=True)
    print('node --check rc=%d' % r.returncode, os.path.basename(f), r.stderr.strip()[:300])
