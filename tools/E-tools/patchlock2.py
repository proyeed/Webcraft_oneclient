P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\tools\\locked.py'
s = open(P).read()
# commit free (GB) = FreeVirtualMemory; GlobalMemoryStatusEx ullAvailPageFile is the same quantity
s = s.replace("def pid_alive(pid):", """def commit_gb():
    class MS(ctypes.Structure):
        _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong),
                    ('tf', ctypes.c_ulonglong), ('af', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('ae', ctypes.c_ulonglong)]
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.af / 2**30


def kill_tree(pid):
    subprocess.run(['taskkill', '/T', '/F', '/PID', str(pid)], capture_output=True)


def pid_alive(pid):""", 1)
old1 = """    while free_gb() < need:
        print('waiting for memory before lock, free %.2f GB' % free_gb(), flush=True); time.sleep(20)
    acquire()"""
new1 = """    while free_gb() < need or commit_gb() < 8.0:
        print('waiting for memory before lock, free %.2f GB, commit free %.2f GB' % (free_gb(), commit_gb()), flush=True); time.sleep(20)
    acquire()"""
assert old1 in s; s = s.replace(old1, new1)
old2 = """        while free_gb() < need:
            print('waiting for memory, free %.2f GB' % free_gb(), flush=True); time.sleep(20)
        print('lock held, free %.2f GB' % free_gb(), flush=True)
        rc = subprocess.call(sys.argv[1:])"""
new2 = """        while free_gb() < need or commit_gb() < 8.0:
            print('waiting for memory, free %.2f GB, commit free %.2f GB' % (free_gb(), commit_gb()), flush=True); time.sleep(20)
        print('lock held, free %.2f GB, commit free %.2f GB' % (free_gb(), commit_gb()), flush=True)
        child = subprocess.Popen(sys.argv[1:])
        # while holding: commit free is checked (every 20 s, within the 2-minute rule); below 2 GB the run and its browser are stopped
        while True:
            try:
                rc = child.wait(timeout=20); break
            except subprocess.TimeoutExpired:
                if commit_gb() < 2.0:
                    print('commit free %.2f GB < 2 GB: stopping the run and its browser' % commit_gb(), flush=True)
                    kill_tree(child.pid); rc = 3; break"""
assert old2 in s; s = s.replace(old2, new2)
open(P, 'w').write(s)
print('patched')
