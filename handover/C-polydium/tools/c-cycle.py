"""Task C: build C-<tag>.html (unless --test-only) and run one browser test. Run under locked.py.
usage: c-cycle.py <tag> <subset.json|--all> [--test-only] [--no-a] [steps...]
Default steps: mod-errors screen, records, screenshot, GUI check. Log: webcraft-C\\logs\\C-<tag>-<set>.log"""
import sys, os, subprocess, json
W = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work'
C = W + '\\webcraft-C'; T = C + '\\tools'
OUT = 'C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\outputs'
STANDINS = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\A-oneclient-ui\webcraft-awt-standins.jar'
a = sys.argv[1:]; tag, subset = a[0], a[1]; rest = a[2:]
test_only = '--test-only' in rest; no_a = '--no-a' in rest
steps = [s for s in rest if not s.startswith('--')]
if not test_only:
    rc = subprocess.call(['python', T + '\\c-build.py', tag] + (['--no-a'] if no_a else []))
    if rc: sys.exit(rc)
setname = 'all' if subset == '--all' else os.path.splitext(os.path.basename(subset))[0]
log = C + '\\logs\\C-%s-%s.log' % (tag, setname)
if not steps: steps = ['wait:WebModErrorsScreen:420', 'sleep:15', 'records', 'shot:%s-errors' % setname]
env = dict(os.environ); env['VERBOSE'] = '1'; env['PYTHONIOENCODING'] = 'utf-8'
if not no_a: env['EXTRA_JARS'] = STANDINS
env['RECORDS_JSON'] = C + '\\logs\\C-%s-%s-records.json' % (tag, setname)
html = OUT + '\\C-%s.html' % tag
with open(log, 'w', encoding='utf-8') as f:
    p = subprocess.run(['python', T + '\\kiro-D-run.py', html, subset] + steps, stdout=f, stderr=subprocess.STDOUT, env=env, timeout=1500)
print('test rc', p.returncode, 'log', log)
shot = OUT + '\\C-%s-%s-errors.png' % (tag, setname)
if os.path.exists(shot):
    subprocess.call(['python', T + '\\kiro-gui-check.py', shot])
# leftover headless chrome from this run is closed by c-cleanup.py (separate script)
