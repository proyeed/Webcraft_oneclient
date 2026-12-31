"""Run a command while holding the shared browser/build lock (task D).
usage: locked.py <cmd> [args...]   (waits for the lock and for >=3 GB free RAM)"""
import os, sys, time, subprocess, ctypes
LOCK = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock'


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong),
                    ('tf', ctypes.c_ulonglong), ('af', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('ae', ctypes.c_ulonglong)]
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30


def acquire():
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, ('D %s\n' % time.strftime('%Y-%m-%d %H:%M:%S')).encode()); os.close(fd); return
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(LOCK) > 25 * 60:
                    os.remove(LOCK); print('removed stale lock', flush=True); continue
            except OSError: pass
            time.sleep(10)


if __name__ == '__main__':
    args = sys.argv[1:]; need = 4.5
    if args[0] == '--build': args = args[1:]  # repack steps take the same lock and floor
    # fairness: let every other task that is already waiting take the lock first
    def waiters():
        out = subprocess.run(['powershell', '-NoProfile', '-Command',
                              "Get-CimInstance Win32_Process | ? { $_.CommandLine -match 'lock\\.py take|locked\\.py|a-build\\.py' } | % { \"$($_.ProcessId)\" }"],
                             capture_output=True, text=True).stdout.split()
        me = {str(os.getpid()), str(os.getppid())}
        return {p for p in out if p not in me}
    first = waiters()
    while first & waiters():
        print('other tasks waiting for the lock (pids %s); letting them go first' % sorted(first & waiters()), flush=True); time.sleep(30)
    while free_gb() < need:
        print('waiting for memory before lock, free %.2f GB' % free_gb(), flush=True); time.sleep(20)
    acquire()
    sys.argv = [sys.argv[0]] + args
    try:
        while free_gb() < need:
            print('waiting for memory, free %.2f GB' % free_gb(), flush=True); time.sleep(20)
        print('lock held, free %.2f GB' % free_gb(), flush=True)
        rc = subprocess.call(sys.argv[1:])
    finally:
        try: os.remove(LOCK)
        except OSError: pass
    sys.exit(rc)


