"""Run webcraft's own build.py steps with U1's portable tools.
usage: python build-src.py <step> [extra build.py args...]"""
import os, sys, subprocess
W = os.path.dirname(os.path.abspath(__file__))
SRC = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-U1-src'
env = dict(os.environ)
env['JDK17_HOME'] = os.path.join(W, 'tools', 'jdk-17.0.21.1+2')
env['JDK25_HOME'] = r'C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot'
env['JAVA_HOME'] = env['JDK17_HOME']
env['PATH'] = os.pathsep.join([os.path.join(W, 'tools', 'node-v24.24.0-win-x64'),
                               os.path.join(env['JDK17_HOME'], 'bin'), env['PATH']])
env['GRADLE_USER_HOME'] = os.path.join(SRC, 'build', 'gradle-home')
env['PYTHONUTF8'] = '1'
args = [sys.executable, 'build.py'] + sys.argv[1:] + [
    '--minecraft-dir', os.path.join(W, 'mcdir')]
print('RUN', ' '.join(args), flush=True)
sys.exit(subprocess.call(args, cwd=SRC, env=env))
