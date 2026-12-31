"""Shared browser/build lock. Usage: python lock.py take <tag> | python lock.py release
take: waits for >= 4.5 GB (MIN_GB; conductor rule for tests and repacks) free memory and an exclusive create of the lock (stale after 25 min)."""
import os, sys, time, ctypes, datetime
from pathlib import Path
LOCK = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock')

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong),
                ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30

if sys.argv[1] == 'release':
    if LOCK.exists() and LOCK.read_text(errors='replace').startswith('B '): LOCK.unlink(); print('released')
    sys.exit(0)
tag = sys.argv[2] if len(sys.argv) > 2 else ''
LOCK.parent.mkdir(parents=True, exist_ok=True)
deadline = time.time() + float(os.environ.get('LOCK_WAIT', '1500'))
while time.time() < deadline:
    if free_gb() < float(os.environ.get('MIN_GB', '4.5')):
        print(f'memory {free_gb():.1f} GB', flush=True); time.sleep(20); continue
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.write(fd, f'B {datetime.datetime.now().isoformat()} {tag}\n'.encode()); os.close(fd)
        print(f'taken, {free_gb():.1f} GB free'); sys.exit(0)
    except FileExistsError:
        try:
            age = time.time() - LOCK.stat().st_mtime
            if age > 25 * 60: LOCK.unlink(); print('broke stale lock'); continue
            print('held:', LOCK.read_text(errors='replace').strip(), int(age), flush=True)
        except FileNotFoundError: continue
        time.sleep(20)
print('TIMEOUT'); sys.exit(1)


