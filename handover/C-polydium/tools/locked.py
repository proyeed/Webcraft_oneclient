"""Run a command while holding the shared browser/build lock (task C, copied from task E's locked.py).
usage: locked.py <cmd> [args...]
Waits for 6 GB free, lets tasks already waiting go first, writes 'C <time> pid=<N>' (N = this process, which
holds the lock for the whole step), removes a lock whose pid is dead or one older than 25 minutes,
and leaves the lock free for 2 minutes after the step."""
import os, sys, time, subprocess, ctypes
LOCK = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock'


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong),
                    ('tf', ctypes.c_ulonglong), ('af', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('ae', ctypes.c_ulonglong)]
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ap / 2**30


def pid_alive(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h: return False
    code = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code)); ctypes.windll.kernel32.CloseHandle(h)
    return code.value == 259


def acquire():
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, ('C %s pid=%d\n' % (time.strftime('%Y-%m-%d %H:%M:%S'), os.getpid())).encode()); os.close(fd); return
        except FileExistsError:
            try:
                line = open(LOCK).read()
                if ' pid=' in line:
                    pid = int(line.rsplit(' pid=', 1)[1].split()[0])
                    if not pid_alive(pid):
                        os.remove(LOCK); print('removed dead lock (pid %d not running): %s' % (pid, line.strip()), flush=True); continue
                if time.time() - os.path.getmtime(LOCK) > 25 * 60:
                    os.remove(LOCK); print('removed stale lock: %s' % line.strip(), flush=True); continue
            except OSError: pass
            time.sleep(5)


def waiters():
    out = subprocess.run(['powershell', '-NoProfile', '-Command',
                          "Get-CimInstance Win32_Process | ? { $_.CommandLine -match 'lock\\.py take|locked\\.py|a-build\\.py' } | % { \"$($_.ProcessId)\" }"],
                         capture_output=True, text=True).stdout.split()
    me = {str(os.getpid()), str(os.getppid())}
    return {p for p in out if p not in me}


if __name__ == '__main__':
    args = sys.argv[1:]; need = 6.0
    first = waiters(); t0 = time.time()
    # let tasks already waiting go first, but at most 10 minutes (a holder's own 'take' process also matches)
    while first & waiters() and time.time() - t0 < 600:
        print('other tasks waiting for the lock (pids %s); letting them go first' % sorted(first & waiters()), flush=True); time.sleep(30)
    while free_gb() < need:
        print('waiting for memory before lock, free %.2f GB' % free_gb(), flush=True); time.sleep(20)
    acquire()
    try:
        while free_gb() < need:
            print('waiting for memory, free %.2f GB' % free_gb(), flush=True); time.sleep(20)
        print('lock held, free %.2f GB' % free_gb(), flush=True)
        rc = subprocess.call(args)
    finally:
        try:
            if (' pid=%d' % os.getpid()) in open(LOCK).read(): os.remove(LOCK)
        except OSError: pass
    print('lock released; 2-minute gap', flush=True); time.sleep(120)
    sys.exit(rc)
