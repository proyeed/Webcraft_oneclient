"""Compare the old (OpenProcess) and new (tasklist) liveness checks of lock.py. Usage: python pidcheck.py <pid> [...]"""
import sys, ctypes, subprocess
def old(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)
    if not h: return False, ctypes.windll.kernel32.GetLastError()
    code = ctypes.c_ulong(); ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code)); ctypes.windll.kernel32.CloseHandle(h)
    return code.value == 259, 0
def new(pid):
    out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/FO', 'CSV', '/NH'], capture_output=True, text=True).stdout
    return f'"{pid}"' in out
for a in sys.argv[1:]:
    p = int(a); print(p, 'old', old(p), 'new', new(p))
