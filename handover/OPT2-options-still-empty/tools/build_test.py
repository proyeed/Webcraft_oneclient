"""OPT2 test build: b93-21-lithium's line (CR1 tools\\build21.py, lithium) + OPT2-options-still-empty\\recipes at the end.
Output goes to OPT2\\build\\ only (never the Desktop).  usage: python build_test.py"""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
dirs = ['S7-b93-startup', 'L1-lithium-blockinfo', 'S8-b93-one-reload',
        'L3-b93-6', 'S9-b93-join-reload', 'B93-7', 'S10-countdown', 'B93-9-alttab', 'B93-10-lobby-render',
        'P1-pruned-injectors', 'B93-12-lobby-avatar', 'NET1-polyplus-connection', 'B93-13', 'S11-startup-freezes',
        'S13-long-calls', 'S14-compile-cache', 'B93-15', 'B93-16-squish', 'B93-19-gpudiag', 'B93-20',
        'OPT1-empty-options', 'MSA1-microsoft-login', 'MIX2-polydium-oneconfig',
        'PP2-polyplus-login', 'CR1-lobby-crash', 'OPT2-options-still-empty']
extra = [str(H / d / 'recipes') for d in dirs]
for d in extra: assert Path(d).is_dir(), d
outd = H / 'OPT2-options-still-empty' / 'build'; outd.mkdir(exist_ok=True)
out = str(outd / 'webcraft-opt2-test-b93-21-lithium.html')
env = dict(os.environ, REAPPLY_TAG_MODE='jvm', B90_TAG='OPT2-L',
           B93_EXTRA_PORTS=str(H / 'P1-pruned-injectors' / 'ports') + ';' + str(H / 'NET1-polyplus-connection' / 'ports'),
           B93_FIRST_PORTS=str(H / 'MIX2-polydium-oneconfig' / 'ports'))
cmd = [sys.executable, str(H / 'B93-11' / 'tools' / 'build93_11.py'), str(H / 'B93-3' / 'recipesL'), out] + extra
sys.exit(subprocess.run(cmd, env=env, cwd=str(H)).returncode)
