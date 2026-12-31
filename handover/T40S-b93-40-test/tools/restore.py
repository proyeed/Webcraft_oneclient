import ctypes, psutil, sys
from ctypes import wintypes
prof = sys.argv[1]; u32 = ctypes.windll.user32; pids = set()
for p in psutil.process_iter(['name','cmdline']):
    try:
        if (p.info['name'] or '').lower()=='chrome.exe' and prof in ' '.join(p.info['cmdline'] or []): pids.add(p.pid)
    except psutil.Error: pass
hw=[]
CB=ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
def f(h,l):
    pid=wintypes.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    if pid.value in pids and u32.IsWindowVisible(h) and u32.GetWindowTextLengthW(h)>0: hw.append(h)
    return True
u32.EnumWindows(CB(f),0)
for h in hw: print('hwnd', h, 'iconic', u32.IsIconic(h)); u32.ShowWindow(h, 4)
print('pids', len(pids), 'restored', len(hw))
