"""SCN1: wait until at least 7 GB RAM is free for 60 s in a row (conductor rule, 6:05 PM), then run the given command."""
import sys, time, ctypes, subprocess


class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong),
                ('tf', ctypes.c_ulonglong), ('af', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('ae', ctypes.c_ulonglong)]


def free():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap / 2**30


ok_since = None
while True:
    f = free(); now = time.time()
    if f >= 7.0:
        ok_since = ok_since or now
        if now - ok_since >= 60: break
    else: ok_since = None
    print('memgate %s free %.2f GB' % (time.strftime('%H:%M:%S'), f), flush=True); time.sleep(10)
print('memgate passed', time.strftime('%H:%M:%S'), flush=True)
sys.exit(subprocess.call(sys.argv[1:]))
