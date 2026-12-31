"""Shared memory gate for task A's heavy steps (browser test, repack): wait until at least 4.5 GB is available
before taking the shared browser lock (conductor rule, 2026-12-24). Reads Windows' available physical memory,
the same figure resource_status reports."""
import ctypes, time

class _MS(ctypes.Structure):
    _fields_ = [('dwLength', ctypes.c_ulong), ('dwMemoryLoad', ctypes.c_ulong), ('ullTotalPhys', ctypes.c_ulonglong),
                ('ullAvailPhys', ctypes.c_ulonglong), ('ullTotalPageFile', ctypes.c_ulonglong), ('ullAvailPageFile', ctypes.c_ulonglong),
                ('ullTotalVirtual', ctypes.c_ulonglong), ('ullAvailVirtual', ctypes.c_ulonglong), ('ullAvailExtendedVirtual', ctypes.c_ulonglong)]

def available_gb():
    s = _MS(); s.dwLength = ctypes.sizeof(_MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
    return s.ullAvailPhys / 2**30

def wait_for_memory(need_gb=4.5, log=print):
    while True:
        a = available_gb()
        if a >= need_gb:
            log(f'memory ok: {a:.2f} GB available')
            return
        log(f'waiting for memory: {a:.2f} GB available, need {need_gb} GB')
        time.sleep(30)
