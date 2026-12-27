"""U1 lock wrapper: take a free browser slot, run a command, release.
usage: python ulock.py <tag> <min_free_gb> <cmd...>
Takes the first free slot of browser.lock/browser2.lock/browser3.lock when free RAM >= min_free_gb,
writes 'U1 <iso> <tag> pid=<N>', runs cmd, removes the lock and logs to lock-events.log.
While the command runs, if free RAM stays under 1.5 GB on two 30-second checks, the command is stopped."""
import os, sys, time, subprocess, datetime, ctypes

LOCKS = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks'
SLOTS = ['browser.lock', 'browser2.lock', 'browser3.lock']


class MS(ctypes.Structure):
    _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong),
                ('ullTotalPhys', ctypes.c_ulonglong), ('ullAvailPhys', ctypes.c_ulonglong),
                ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong),
                ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]


def free_gb():
    m = MS(); m.dwLength = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 2**30


def log(msg):
    with open(os.path.join(LOCKS, 'lock-events.log'), 'a') as f:
        f.write(datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S') + ' ' + msg + '\n')


def main():
    tag, need = sys.argv[1], float(sys.argv[2])
    cmd = sys.argv[3:]
    me = os.getpid()
    while True:
        if free_gb() >= need:
            for s in SLOTS:
                p = os.path.join(LOCKS, s)
                line = 'U1 %s %s pid=%d' % (datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), tag, me)
                try:
                    fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                except FileExistsError:
                    continue
                os.write(fd, (line + '\n').encode()); os.close(fd)
                log('U1 took %s: %s (RAM %.1f GB)' % (s, line, free_gb()))
                print('LOCK', s, line, flush=True)
                rc = 1
                try:
                    proc = subprocess.Popen(cmd)
                    low = 0; start_free = free_gb(); min_free = start_free
                    while proc.poll() is None:
                        time.sleep(30)
                        fr = free_gb(); min_free = min(min_free, fr)
                        print('MEM %s free %.1f GB (start %.1f, low %.1f)' % (datetime.datetime.now().strftime('%H:%M:%S'), fr, start_free, min_free), flush=True)
                        low = low + 1 if fr < 1.5 else 0
                        if low >= 2:
                            log('U1 stopping own %s: free RAM under 1.5 GB on two checks' % tag)
                            subprocess.run(['taskkill', '/T', '/F', '/PID', str(proc.pid)])
                    rc = proc.returncode
                finally:
                    try: os.remove(p)
                    except OSError: pass
                    log('U1 released %s: %s rc=%s' % (s, line, rc))
                    try: print('PEAK use about %.1f GB (free %.1f -> low %.1f)' % (start_free - min_free, start_free, min_free), flush=True)
                    except NameError: pass
                print('RC', rc, flush=True)
                sys.exit(rc)
        time.sleep(20)


main()
