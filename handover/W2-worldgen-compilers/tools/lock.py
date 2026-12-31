"""Shared browser/build lock. Usage: python lock.py take <tag> | python lock.py release
take: waits for >= 6 GB (MIN_GB; conductor rule for tests and repacks) free memory and an exclusive create of the lock. A held lock is removed only when
tasklist shows no process with its pid= (checked twice); every removal and release is logged in locks\\lock-events.log."""
import os, sys, time, ctypes, datetime, re
from pathlib import Path
LOCK = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock')

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong),
                ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30

def commit_free_gb():
    # conductor rule 2026-12-24 23:36: commit free = page-file-backed commit left (ullAvailPageFile), >= 8 GB to take
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap / 2**30

def pid_alive(pid):
    # Fixed 2026-12-24 21:10: OpenProcess also fails with ERROR_ACCESS_DENIED for a live process of another
    # session/sandbox; the old check read that as "dead" and removed E's live locks (20:05:51, 20:59:29).
    # Now a pid is dead only when tasklist lists no process with it; any doubt counts as alive.
    import subprocess
    try:
        out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return True
    return f'"{pid}"' in out

def log_event(text):
    with open(LOCK.parent / 'lock-events.log', 'a') as lf: lf.write(f'{datetime.datetime.now().isoformat()} W {text}\n')

if sys.argv[1] == 'release':
    # only the line this holder wrote (same pid), never another task's or another W step's lock
    holder = os.environ.get('HOLDER_PID', str(os.getppid()))
    if LOCK.exists():
        line = LOCK.read_text(errors='replace').strip()
        if line.startswith('W ') and line.endswith(f' pid={holder}'): LOCK.unlink(); print('released'); log_event(f'released own lock: {line}')
        else: print('not released, lock is not ours:', line)
    sys.exit(0)
tag = sys.argv[2] if len(sys.argv) > 2 else ''
LOCK.parent.mkdir(parents=True, exist_ok=True)
deadline = time.time() + float(os.environ.get('LOCK_WAIT', '1500'))
while time.time() < deadline:
    if free_gb() < float(os.environ.get('MIN_GB', '6')) or commit_free_gb() < 8:
        print(f'memory {free_gb():.1f} GB, commit free {commit_free_gb():.1f} GB', flush=True); time.sleep(5); continue
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        holder = os.environ.get('HOLDER_PID', str(os.getppid()))  # the heavy.ps1 process that holds the lock for the whole step
        os.write(fd, f'W {datetime.datetime.now().isoformat()} {tag} pid={holder}\n'.encode()); os.close(fd)
        print(f'taken, {free_gb():.1f} GB free'); sys.exit(0)
    except FileExistsError:
        try:
            age = time.time() - LOCK.stat().st_mtime
            line = LOCK.read_text(errors='replace').strip()
            m = re.search(r' pid=(\d+)$', line)
            if m and not pid_alive(int(m.group(1))) and not pid_alive(int(m.group(1))):  # asked twice, 0 hits both times
                if LOCK.read_text(errors='replace').strip() == line:  # still the same line we checked
                    LOCK.unlink(); print('removed dead lock (no process with its pid):', line, flush=True)
                    log_event(f'removed dead lock (tasklist: no process with pid {m.group(1)}): {line}')
                continue
            # no pid= or a running pid: wait, never break a lock by age
            print('held:', LOCK.read_text(errors='replace').strip(), int(age), flush=True)
        except FileNotFoundError: continue
        time.sleep(5)
print('TIMEOUT'); sys.exit(1)


