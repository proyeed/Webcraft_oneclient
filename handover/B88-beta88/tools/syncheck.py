import subprocess, sys, os
r = subprocess.run([r'C:\Program Files\KiroCrew\KiroCrew.exe', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check_syntax.cjs')] + sys.argv[1:], env=dict(os.environ, ELECTRON_RUN_AS_NODE='1'), capture_output=True, text=True)
print(r.stdout.strip()); print(r.stderr.strip()[-800:]); sys.exit(r.returncode)
