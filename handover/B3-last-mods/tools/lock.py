"""Shared browser/build lock. Usage: python lock.py take <tag> | python lock.py release
take: waits for >= 6 GB free memory (MIN_GB, conductor 6:50 PM) and an exclusive create of the lock.
The lock line ends with ' pid=<N>': N is the process that holds the lock for the whole step (the PowerShell
script that called take and calls release). A lock whose pid is not running is dead and is removed (logged);
a line without pid= is stale after 25 minutes (conductor rule)."""
import os, sys, time, ctypes, datetime, re, subprocess
from pathlib import Path
LOCK = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock')

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong),
                ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30

def running(pid):
    out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout
    return str(pid) in out

if sys.argv[1] == 'release':
    if LOCK.exists() and LOCK.read_text(errors='replace').startswith('B '): LOCK.unlink(); print('released')
    sys.exit(0)
tag = sys.argv[2] if len(sys.argv) > 2 else ''
holder = int(os.environ.get('LOCK_PID') or os.getppid())
LOCK.parent.mkdir(parents=True, exist_ok=True)
deadline = time.time() + float(os.environ.get('LOCK_WAIT', '1500'))
while time.time() < deadline:
    if free_gb() < float(os.environ.get('MIN_GB', '6')):
        print(f'memory {free_gb():.1f} GB', flush=True); time.sleep(20); continue
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f'B {datetime.datetime.now().isoformat()} {tag} pid={holder}\n'.encode()); os.close(fd)
        print(f'taken, {free_gb():.1f} GB free, pid={holder}'); sys.exit(0)
    except FileExistsError:
        try:
            line = LOCK.read_text(errors='replace').strip()
            age = time.time() - LOCK.stat().st_mtime
            m = re.search(r'pid=(\d+)', line)
            if m and not running(int(m.group(1))):
                LOCK.unlink(); print('removed dead lock (pid not running):', line, flush=True); continue
            if not m and age > 25 * 60:
                LOCK.unlink(); print('broke stale lock:', line, flush=True); continue
            print('held:', line, int(age), flush=True)
        except FileNotFoundError: continue
        time.sleep(5)   # poll as often as the other tasks' lock tools (10 s), so this task gets its turn
print('TIMEOUT'); sys.exit(1)
