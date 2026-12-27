import os, sys, subprocess
W = os.path.dirname(os.path.abspath(__file__)); SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src'
env = dict(os.environ, JDK17_HOME=os.path.join(W, 'tools', 'jdk-17.0.21.1+2'), JDK25_HOME=r'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot', PYTHONUTF8='1')
env['JAVA_HOME'] = env['JDK17_HOME']
env['PATH'] = os.pathsep.join([os.path.join(W, 'tools', 'node-v24.24.0-win-x64'), os.path.join(env['JDK17_HOME'], 'bin'), env['PATH']])
rc = 0 if os.environ.get('SKIP_SITE') else subprocess.call([sys.executable, 'build.py', 'site', '--fast', '--minecraft-dir', os.path.join(W, 'mcdir')], cwd=SRC, env=env)
print('site rc', rc, flush=True)
if rc: sys.exit(rc)
rc = subprocess.call([sys.executable, 'scripts/make_offline.py', '--web', 'site', '--minecraft-dir', os.path.join(W, 'mcdir'), '--formats', 'html', '--zig', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W3-c2me-worlds\toolchain\zig-x86_64-windows-0.17.1\zig.exe'], cwd=SRC, env=env)
print('offline rc', rc, flush=True); sys.exit(rc)
