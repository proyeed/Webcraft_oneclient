"""Shared test locks, two slots (conductor 2026-12-25 17:00, replaces the 16:52 rule).
  slot 1 locks\\browser.lock : any run; take at >= 6 GB RAM and >= 8 GB commit free (stop below 2 GB commit, heavy.ps1).
  slot 2 locks\\browser2.lock: any run, 140 jars included; take at >= 9 GB RAM and >= 12 GB commit free, measured
                              with slot 1's run going (stop below 2 GB RAM or 3 GB commit, heavy.ps1).
  2-minute gap: a slot is not taken within 120 s of a release seen in lock-events.log or of the slot going free.
Usage: python lock.py take <tag> | python lock.py release
  RULE OF 17:45 (replaces the slot lines above): three slots browser.lock / browser2.lock / browser3.lock, any run in
  any free slot at >= 7 GB RAM free, no commit floor; stop rule in heavy.ps1.
  env LOCK_SLOTS = "1,2,3" (default, any slot), SLOT_FILE = file that gets the
  slot number taken, HOLDER_PID = the process that holds the lock for the whole step (written as pid=<N>).
Both slots: create-if-absent, a held lock is removed only when tasklist shows no process with its pid= (checked twice),
earlier waiters go first, every take / removal / release is logged in locks\\lock-events.log. One process takes one
slot, so a W step never holds both."""
import os, sys, time, ctypes, datetime, re
from pathlib import Path
G = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks')
LOCKS = {1: G / 'browser.lock', 2: G / 'browser2.lock', 3: G / 'browser3.lock'}
# conductor 17:45: any run in any free slot at >= 7 GB RAM free (measured with the other runs going); no commit floor
FLOOR = {1: (7.0, 0.0), 2: (7.0, 0.0), 3: (7.0, 0.0)}  # (RAM GB, commit free GB) to take

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong),
                ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
def _ms():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m
def free_gb(): return _ms().avail / 2**30
def commit_free_gb(): return _ms().ap / 2**30  # page-file-backed commit left (conductor rule 2026-12-24 23:36)

def pid_alive(pid):
    # a pid is dead only when tasklist lists no process with it; any doubt counts as alive (fix of 2026-12-24 21:10)
    import subprocess
    try:
        out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return True
    return f'"{pid}"' in out

def log_event(text):
    with open(G / 'lock-events.log', 'a') as lf: lf.write(f'{datetime.datetime.now().isoformat()} W {text}\n')

holder = os.environ.get('HOLDER_PID', str(os.getppid()))
if sys.argv[1] == 'release':
    # only a line this holder wrote (same pid), in either slot; never another task's or another W step's lock
    for slot, lock in LOCKS.items():
        if lock.exists():
            line = lock.read_text(errors='replace').strip()
            if line.startswith('W ') and line.endswith(f' pid={holder}'):
                lock.unlink(); print('released slot', slot); log_event(f'released own lock (slot {slot}, {lock.name}): {line}')
    sys.exit(0)

tag = sys.argv[2] if len(sys.argv) > 2 else ''
slots = [int(s) for s in os.environ.get('LOCK_SLOTS', '1,2,3').split(',') if s.strip()]
G.mkdir(parents=True, exist_ok=True)

START = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')

def waiters():
    # earlier waiters first (task C's locked.py waiters()); other tasks' waiters/holders show up as these command
    # lines; our own process tree is excluded.
    import subprocess
    out = subprocess.run(['powershell', '-NoProfile', '-Command',
                          "Get-CimInstance Win32_Process | % { \"$($_.ProcessId) $($_.ParentProcessId) $([int]($_.CommandLine -match 'lock\\.py take|locked\\.py|a-build\\.py|run-subset|kiro-D-run')) $(if ($_.CreationDate) { $_.CreationDate.ToString('s') } else { '-' })\" }"],
                          capture_output=True, text=True).stdout.split('\n')
    rows = [p for p in (l.split() for l in out) if len(p) == 4]
    # earlier waiters first: only waiters that started before this W step queued (QUEUED_AT, kept across a restart
    # of the same step) are let go first; a waiter that queued later waits for us
    queued = os.environ.get('QUEUED_AT', START)
    rows = [p for p in rows if p[2] != '1' or p[3] == '-' or p[3] < queued]
    parent = {p[0]: p[1] for p in rows}
    def chain(pid):  # pid and its ancestors
        seen = []
        while pid and pid not in seen and len(seen) < 64:
            seen.append(pid); pid = parent.get(pid)
        return seen
    me = {str(os.getpid()), str(os.getppid()), holder}
    hold = holders()
    # a lock holder's whole process tree (its outer shell above it, its test driver below it) is running, not
    # waiting; so is our own tree (fix 17:45)
    busy = set()
    for p in rows:
        c = chain(p[0])
        if hold & set(c) or me & set(c): busy.add(p[0])
    for h in hold | me:
        busy.update(chain(h))
    return {p[0] for p in rows if p[2] == '1' and p[0] not in busy}

def holders():
    # pids named by the current lock lines: those processes hold a slot, they are not waiting (fix 17:40: a holder of
    # slot 1 kept W out of a free slot 2 because its command line also matched the waiter pattern)
    out = set()
    for lock in LOCKS.values():
        try:
            m = re.search(r' pid=(\d+)$', lock.read_text(errors='replace').strip())
            if m: out.add(m.group(1))
        except FileNotFoundError:
            pass
    return out

def mem_ok(slot):
    ram, com = FLOOR[slot]
    return free_gb() >= ram and commit_free_gb() >= com

free_since = {}  # slot -> time we first saw it free after seeing it held

def last_release_age():
    # seconds since the newest release / removal line in lock-events.log (any task); large when none parse
    try:
        lines = (G / 'lock-events.log').read_text(errors='replace').splitlines()[-40:]
    except FileNotFoundError:
        return 1e9
    for l in reversed(lines):
        if re.search(r'releas|removed', l, re.I):
            try:
                t = datetime.datetime.fromisoformat(l.split(' ')[0])
                return (datetime.datetime.now() - t).total_seconds()
            except ValueError:
                continue
    return 1e9

def gap_ok(slot):
    if last_release_age() < 120: return False
    t = free_since.get(slot)
    return t is None or time.time() - t >= 120

def try_take(slot):
    lock = LOCKS[slot]
    if lock.exists():
        free_since[slot] = None
    elif free_since.get(slot, 0) is None:
        free_since[slot] = time.time()
    if not lock.exists() and not gap_ok(slot):
        return False
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try:
            line = lock.read_text(errors='replace').strip()
            m = re.search(r' pid=(\d+)$', line)
            if m and not pid_alive(int(m.group(1))) and not pid_alive(int(m.group(1))):  # asked twice, 0 hits both times
                if lock.read_text(errors='replace').strip() == line:
                    lock.unlink(); print('removed dead lock (no process with its pid):', line, flush=True)
                    log_event(f'removed dead lock (slot {slot}, tasklist: no process with pid {m.group(1)}): {line}')
            else:
                print(f'slot {slot} held:', line, flush=True)  # no pid= or a running pid: wait, never break by age
        except FileNotFoundError:
            pass
        return False
    os.write(fd, f'W {datetime.datetime.now().isoformat()} {tag} pid={holder}\n'.encode()); os.close(fd)
    log_event(f'took lock: W {tag} pid={holder} (slot {slot}, {lock.name}; RAM {free_gb():.1f} GB, commit free {commit_free_gb():.1f} GB)')
    if os.environ.get('SLOT_FILE'): Path(os.environ['SLOT_FILE']).write_text(str(slot))
    print(f'taken slot {slot}, {free_gb():.1f} GB free', flush=True)
    return True

# Queue: wait while any waiter that was there when we queued is still waiting. Exception for slot 2 only: when slot 2
# has stayed free for 150 s with those earlier waiters still queued, they are waiting for slot 1, so the slot-2 turn
# is ours without jumping anyone.
first = waiters(); t_q = time.time(); free2_since = None
while first & waiters():
    # a slot that stays free (and has memory) for 150 s while the earlier waiters stay queued is one they are not
    # waiting for, so taking it jumps nobody
    free_now = [sl for sl in slots if not LOCKS[sl].exists() and mem_ok(sl)]
    if free_now:
        free2_since = free2_since or time.time()
        if time.time() - free2_since >= 150:
            if try_take(free_now[0]): sys.exit(0)
            free2_since = None
    else:
        free2_since = None
    if time.time() - t_q > 3600: print('queue wait over 60 min, still waiting for', sorted(first & waiters()), flush=True); t_q = time.time()
    print('other tasks queued before us (pids %s); letting them go first' % sorted(first & waiters()), flush=True); time.sleep(30)

deadline = time.time() + float(os.environ.get('LOCK_WAIT', '1500'))
while time.time() < deadline:
    for slot in slots:
        if not mem_ok(slot):
            print(f'slot {slot}: memory {free_gb():.1f} GB, commit free {commit_free_gb():.1f} GB', flush=True); continue
        if try_take(slot): sys.exit(0)
    time.sleep(5)
print('TIMEOUT'); sys.exit(1)
