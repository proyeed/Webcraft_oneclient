"""Repack and/or browser-test a task B build under the shared browser lock.
Usage: python run-test.py <tag> [subset.json | --all] [--no-pack]
  - waits for the lock C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\locks\\browser.lock (O_CREAT|O_EXCL),
    breaking it when older than 25 minutes, and for >= 4.5 GB free memory
  - repacks webcraft-B/patched-js into con/outputs/B-<tag>.html (unless --no-pack)
  - runs kiro-gui-test.py on the subset, log in handover/logs/B-<tag>-<subset>.log
  - deletes the lock and reports any headless Chrome the test left behind"""
import os, sys, time, subprocess, ctypes, datetime
from pathlib import Path
LOCK = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks\browser.lock')
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B-partial-mods')
B = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B'
OUT = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\outputs'
tag = sys.argv[1]
subset = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--no') else None
pack = '--no-pack' not in sys.argv

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong),
                ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30

def take_lock():
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    while True:
        try:
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f'B {datetime.datetime.now().isoformat()} {tag}\n'.encode()); os.close(fd); return
        except FileExistsError:
            try:
                age = time.time() - LOCK.stat().st_mtime
                if age > 25 * 60: print('breaking stale lock', LOCK.read_text(errors='replace').strip(), flush=True); LOCK.unlink(); continue
                print('lock held:', LOCK.read_text(errors='replace').strip(), f'{age:.0f}s', flush=True)
            except FileNotFoundError: continue
            time.sleep(30)

def chrome_pids():
    out = subprocess.run(['powershell', '-NoProfile', '-Command',
        "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { $_.CommandLine -match 'headless' } | ForEach-Object { $_.ProcessId }"],
        capture_output=True, text=True).stdout.split()
    return set(out)

while free_gb() < 4.5:
    print(f'waiting for memory: {free_gb():.1f} GB free', flush=True); time.sleep(30)
before = chrome_pids()
take_lock()
try:
    print(f'lock taken; {free_gb():.1f} GB free', flush=True)
    html = f'B-{tag}.html'
    if pack:
        r = subprocess.run(['python', B + r'\repack.py', 'pack', OUT + '\\' + html], capture_output=True, text=True)
        print(r.stdout[-800:], r.stderr[-800:], flush=True)
        if r.returncode: sys.exit('repack failed')
    if subset:
        (H / 'logs').mkdir(exist_ok=True)
        name = 'all' if subset == '--all' else Path(subset).stem
        log = H / 'logs' / f'B-{tag}-{name}.log'
        with open(log, 'w', encoding='utf-8', errors='replace') as f:
            try:
                subprocess.run(['python', B + r'\kiro-gui-test.py', html, subset], stdout=f, stderr=subprocess.STDOUT, timeout=900)
            except subprocess.TimeoutExpired:
                f.write('\nTEST TIMEOUT\n')
        print('log', log, flush=True)
finally:
    # kiro-gui-test.py closes its own browser; only report a leftover headless Chrome here.
    left = chrome_pids() - before
    if left: print('WARNING leftover headless chrome pids', sorted(left), flush=True)
    try: LOCK.unlink()
    except FileNotFoundError: pass
    print('lock released', flush=True)
