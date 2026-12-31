"""Run a command while holding one of the two shared test slots (task E).
usage: locked.py [--build] [--slot1-only] <cmd> [args...]
Slot 1 (browser.lock):  take at >=6 GB RAM and >=8 GB commit free; stop the run below 2 GB commit free.
Slot 2 (browser2.lock): take at >=9 GB RAM and >=12 GB commit free (measured while slot 1 runs);
                        stop the run below 2 GB RAM or 3 GB commit free.
Lock line 'E <time> <tag> pid=<N>', create-if-absent, dead-pid removal only, take/release logged in lock-events.log.
Only one slot is ever held. The child gets E_SLOT=1|2 so it can pick its own profile dir and output names."""
import os, sys, time, subprocess, ctypes
LOCKS = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
# 17:45 rule: three slots, take at >=7 GB free RAM (no commit floor); RAM checked every 30 s; stop after two checks in a row
# below 1.5 GB (slot 1: below 1 GB); on slots 2/3 only the run whose lock was taken most recently stops (newest()).
SLOTS = {1: dict(path=os.path.join(LOCKS, 'browser.lock'), ram=7.0, commit=0.0, stop_ram=1.0, stop_commit=0.0),
         2: dict(path=os.path.join(LOCKS, 'browser2.lock'), ram=7.0, commit=0.0, stop_ram=1.5, stop_commit=0.0),
         3: dict(path=os.path.join(LOCKS, 'browser3.lock'), ram=7.0, commit=0.0, stop_ram=1.5, stop_commit=0.0)}
EVENTS = os.path.join(LOCKS, 'lock-events.log')


class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong),
                ('tf', ctypes.c_ulonglong), ('af', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('ae', ctypes.c_ulonglong)]


def mem():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30, m.af / 2**30  # free RAM, commit free


def event(msg):
    with open(EVENTS, 'a', encoding='utf-8') as f: f.write('%s P4 %s\n' % (time.strftime('%Y-%m-%dT%H:%M:%S'), msg))


def kill_tree(pid):
    subprocess.run(['taskkill', '/T', '/F', '/PID', str(pid)], capture_output=True)


def pid_alive(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h: return False
    code = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code)); ctypes.windll.kernel32.CloseHandle(h)
    return code.value == 259


def clear_dead(path):
    """Remove the lock at path only when its pid= is not running (or a pid-less line is older than 25 min). True if the slot is free."""
    try: line = open(path).read()
    except FileNotFoundError: return True
    except OSError: return False
    try:
        if ' pid=' in line:
            pid = int(line.rsplit(' pid=', 1)[1].split()[0])
            if pid_alive(pid): return False
            os.remove(path); event('removed dead lock %s (pid %d not running): %s' % (os.path.basename(path), pid, line.strip()))
            print('removed dead lock', line.strip(), flush=True); return True
        if time.time() - os.path.getmtime(path) > 25 * 60:
            os.remove(path); event('removed stale pid-less lock %s: %s' % (os.path.basename(path), line.strip())); return True
    except (OSError, ValueError): pass
    return False


def try_take(n, tag):
    s = SLOTS[n]
    if not clear_dead(s['path']): return None
    # WGP1: one test browser at a time on this PC (2:42 PM ruling): take a slot only while no other browser lock is held
    if any(not clear_dead(SLOTS[k]['path']) for k in SLOTS if k != n): return None
    ram, com = mem()
    if ram < s['ram'] or com < s['commit']: return None
    line = 'P4 %s %s pid=%d\n' % (time.strftime('%Y-%m-%dT%H:%M:%S'), tag, os.getpid())
    try:
        fd = os.open(s['path'], os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, line.encode()); os.close(fd)
    except FileExistsError: return None
    event('took %s: %s (RAM %.1f GB, commit free %.1f GB)' % (os.path.basename(s['path']), line.strip(), ram, com))
    return line


def newest(n, skip1=False):
    """True when my slot's lock was taken after every other held lock (lock files are created at take, so mtime = take time).
    skip1: leave slot 1 out (between 1 and 1.5 GB a slot-1 run does not stop, so it cannot be the one that stops first)."""
    try: mine = os.path.getmtime(SLOTS[n]['path'])
    except OSError: return True
    for k in SLOTS:
        if k == n or (skip1 and k == 1): continue
        try:
            if os.path.getmtime(SLOTS[k]['path']) > mine: return False
        except OSError: pass
    return True


def waiters():
    out = subprocess.run(['powershell', '-NoProfile', '-Command',
                          "Get-CimInstance Win32_Process | ? { $_.CommandLine -match 'lock2?\\.py take|locked\\.py|a-build\\.py' } | % { \"$($_.ProcessId)\" }"],
                         capture_output=True, text=True).stdout.split()
    # M1 fix (s1b waited 40 min on its own grandparent shell, whose command line names locked.py): skip every ancestor
    me = {str(os.getpid())}
    try:
        sys.path.insert(0, r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-M1\pylib'); import psutil
        me |= {str(p.pid) for p in psutil.Process().parents()}
    except Exception: me.add(str(os.getppid()))
    holders = set()  # a process whose pid is on a lock line already has its turn: it is not waiting
    for n in SLOTS:
        try: holders.add(open(SLOTS[n]['path']).read().rsplit(' pid=', 1)[1].split()[0])
        except (OSError, IndexError): pass
    return {p for p in out if p not in me and p not in holders and pid_alive(int(p))}


if __name__ == '__main__':
    args = sys.argv[1:]; slots = (1, 2, 3)
    if args[0] == '--build': args = args[1:]
    if args[0] == '--slot1-only': args = args[1:]; slots = (1,)
    tag = os.environ.get('P4_TAG', 'run')
    # fairness across both slots: every task already waiting when this step was queued goes first
    first = set(os.environ['E_LOCK_FIRST'].split(',')) - {''} if 'E_LOCK_FIRST' in os.environ else waiters()
    while first & waiters():
        print('other tasks waiting for a slot (pids %s); letting them go first' % sorted(first & waiters()), flush=True); time.sleep(30)
    held = None
    while not held:
        for n in slots:
            line = try_take(n, tag)
            if line: held = (n, line); break
        if not held:
            ram, com = mem(); print('waiting for a slot, free %.2f GB, commit free %.2f GB' % (ram, com), flush=True); time.sleep(20); continue
        # FPS1 gate-race fix (8:14 PM ruling): two gates passed within 5 s. After taking the lock, wait 10 s and recount the
        # held browser*.lock files; with more than 2 held, give mine back and wait again.
        time.sleep(10)
        nheld = sum(1 for k in SLOTS if not clear_dead(SLOTS[k]['path']))
        if nheld > 1:  # WGP1: alone, not up to 2
            n, line = held; held = None
            try:
                if open(SLOTS[n]['path']).read() == line: os.remove(SLOTS[n]['path'])
            except OSError: pass
            event('FPS1 gave back %s: %d locks held 10 s after taking (%s)' % (os.path.basename(SLOTS[n]['path']), nheld, line.strip()))
            print('gave back slot %d: %d locks held after 10 s; waiting' % (n, nheld), flush=True); time.sleep(30)
    n, line = held; s = SLOTS[n]; rc = 1
    try:
        ram, com = mem(); print('lock held: slot %d, free %.2f GB, commit free %.2f GB' % (n, ram, com), flush=True)
        child = subprocess.Popen(args, env=dict(os.environ, E_SLOT=str(n)))
        # memory checked every 20 s while holding (within the 2-minute rule); below the slot's stop floor the run and its browser stop
        low = 0
        while True:
            try:
                rc = child.wait(timeout=30); break
            except subprocess.TimeoutExpired:
                ram, com = mem()
                low = low + 1 if (com < s['stop_commit'] or ram < s['stop_ram']) else 0
                if low >= 2 and n != 1 and not newest(n, skip1=ram >= 1.0):
                    print('RAM low (%.2f GB) but another slot took its lock after mine; that run stops first' % ram, flush=True); continue
                if low >= 2:
                    print('slot %d stop floor hit (free %.2f GB, commit free %.2f GB): stopping the run and its browser' % (n, ram, com), flush=True)
                    event('stopped own run at stop floor, slot %d (RAM %.1f, commit %.1f)' % (n, ram, com))
                    kill_tree(child.pid); rc = 3; break
    finally:
        try:
            if open(s['path']).read() == line: os.remove(s['path']); event('released %s: %s' % (os.path.basename(s['path']), line.strip()))
        except OSError: pass
    print('released slot %d; leaving the 2-minute gap' % n, flush=True)
    time.sleep(120)  # 2-minute gap before this task can queue again (the caller starts its next step only after this exits)
    sys.exit(rc)


