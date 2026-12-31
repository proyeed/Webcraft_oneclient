"""Watcher for M1 test jobs: run a command with its output in LOG; end (and so wake the caller) on the command's
exit, crash, or when LOG and every extra file stay silent for more than SILENCE seconds (default 300).
On silence or timeout it kills the whole process tree and removes any browser lock whose pid= is one of the killed pids.
usage: watch.py LOG [--silence S] [--max S] [--also FILE ...] -- cmd args..."""
import sys, os, time, subprocess, glob
sys.path.insert(0, r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1\pylib')
import psutil
a = sys.argv[1:]
if '--cmdfile' in a:
    # the command comes from a JSON file, so only the locked.py process itself names locked.py in its command line
    # (other tasks' fairness check counts every process whose command line matches 'locked.py' as a waiter)
    j = a.index('--cmdfile'); import json as _json; cmd = _json.load(open(a[j + 1], encoding='utf-8')); opts = a[:j] + a[j + 2:]
else:
    i = a.index('--'); opts, cmd = a[:i], a[i + 1:]
log = opts[0]; silence = 300; mx = 4 * 3600; also = []
k = 1
while k < len(opts):
    if opts[k] == '--silence': silence = int(opts[k + 1]); k += 2
    elif opts[k] == '--max': mx = int(opts[k + 1]); k += 2
    elif opts[k] == '--also': also.append(opts[k + 1]); k += 2
    else: k += 1
LOCKS = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
f = open(log, 'a', encoding='utf-8')
p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)
t0 = time.time()


def last_activity():
    ts = []
    for x in [log] + also:
        try: ts.append(os.path.getmtime(x))
        except OSError: pass
    return max(ts) if ts else t0


def kill(reason):
    pids = set()
    try:
        pr = psutil.Process(p.pid); kids = pr.children(recursive=True); pids = {pr.pid} | {c.pid for c in kids}
    except psutil.Error: pass
    subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True)
    for lk in glob.glob(os.path.join(LOCKS, 'browser*.lock')):
        try:
            line = open(lk).read()
            if ' pid=' in line and int(line.rsplit(' pid=', 1)[1].split()[0]) in pids:
                os.remove(lk)
                with open(os.path.join(LOCKS, 'lock-events.log'), 'a') as ev: ev.write('%s P4 watcher removed own lock %s after %s: %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S'), os.path.basename(lk), reason, line.strip()))
        except (OSError, ValueError): pass
    f.write('\nWATCHER: %s; killed tree %s\n' % (reason, sorted(pids))); f.flush()
    print('WATCHER', reason, flush=True)


while True:
    try:
        rc = p.wait(timeout=15); print('WATCHER exit rc=%s after %.0f s' % (rc, time.time() - t0), flush=True)
        f.write('\nWATCHER: command exited rc=%s\n' % rc); sys.exit(rc)
    except subprocess.TimeoutExpired: pass
    if time.time() - last_activity() > silence: kill('log silent for more than %d s' % silence); sys.exit(4)
    if time.time() - t0 > mx: kill('max run time %d s' % mx); sys.exit(4)

