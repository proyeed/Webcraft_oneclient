"""Shared test/build lock, two slots (conductor rule, 5:00 PM PST Dec 25).
Usage: python lock.py take <tag> | python lock.py release | python lock.py watch <pid>
Slot 1 = locks\\browser.lock: take at >= 6 GB RAM and >= 8 GB commit free; stop the run below 2 GB commit free.
Slot 2 = locks\\browser2.lock: take at >= 9 GB RAM and >= 12 GB commit free (measured while slot 1's run goes);
         stop the run below 2 GB RAM or 3 GB commit free.
take tries slot 1 first, then slot 2. It writes the slot it took to logs\\slot-<holder pid>.txt so the run script can give
a slot-2 run its own profile dir and output names. SLOT=1 or SLOT=2 in the environment restricts it to that slot.
The lock line ends with ' pid=<N>' (N = the PowerShell script that holds the lock for the whole step). A lock whose pid
is not running is dead and is removed. Take, release and dead-lock removal go to locks\\lock-events.log.
This task never holds both slots: release removes only the line naming this holder's pid."""
import os, sys, time, ctypes, datetime, re, subprocess
from pathlib import Path
LOCKS = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks')
SLOTS = {1: LOCKS / 'browser.lock', 2: LOCKS / 'browser2.lock'}
TAKE = {1: (6, 8), 2: (9, 12)}            # (RAM GB, commit GB) needed to take
STOP = {1: (0, 2), 2: (2, 3)}             # stop the run below (RAM GB, commit GB)
EVENTS = LOCKS / 'lock-events.log'
LOGS = Path(__file__).resolve().parent.parent / 'logs'

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong),
                ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
def _ms():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m
def free_gb(): return _ms().avail / 2**30
def commit_gb(): return _ms().ap / 2**30   # available commit (ullAvailPageFile)

def running(pid):
    out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout
    return str(pid) in out

def event(msg):
    with open(EVENTS, 'a', encoding='utf-8') as f: f.write(f'{datetime.datetime.now().isoformat(timespec="seconds")} B {msg}\n')

def mine(slot, pid):
    p = SLOTS[slot]
    try: return p.read_text(errors='replace').startswith('B ') and f'pid={pid}' in p.read_text(errors='replace')
    except FileNotFoundError: return False

def held_slot(pid):
    for s in SLOTS:
        if mine(s, pid): return s
    return None

def release(pid, why='released own lock'):
    for s, p in SLOTS.items():
        if mine(s, pid):
            line = p.read_text(errors='replace').strip(); p.unlink(); event(f'{why} (slot {s}): {line}'); print('released slot', s)
    (LOGS / f'slot-{pid}.txt').unlink(missing_ok=True)

if sys.argv[1] == 'watch':
    # watch <pid>: while <pid> runs, check memory every 2 minutes; below the slot's stop floor kill this task's test
    # driver and its browser, write logs\VOID and release. The run is then void.
    pid = int(sys.argv[2])
    while running(pid):
        s = held_slot(pid) or 1
        ram_min, com_min = STOP[s]
        if commit_gb() < com_min or free_gb() < ram_min:
            ps = subprocess.run(['powershell', '-NoProfile', '-Command', "Get-CimInstance Win32_Process | ? { $_.CommandLine -like '*B4-b3-leftovers\\tools\\kiro-D-run.py*' } | % { $_.ProcessId }"], capture_output=True, text=True).stdout.split()
            for p in ps: subprocess.run(['taskkill', '/F', '/T', '/PID', p], capture_output=True)
            (LOGS / 'VOID').write_text(f'{datetime.datetime.now().isoformat()} slot {s}: RAM {free_gb():.1f} GB, commit {commit_gb():.1f} GB, run pid {pid} stopped\n')
            release(pid, f'stopped run, memory under slot {s} floor, released')
            print('VOID: memory low, run stopped', flush=True); sys.exit(2)
        time.sleep(120)
    sys.exit(0)

holder = int(os.environ.get('LOCK_PID') or os.getppid())
if sys.argv[1] == 'release':
    release(holder); sys.exit(0)

tag = sys.argv[2] if len(sys.argv) > 2 else ''
only = int(os.environ['SLOT']) if os.environ.get('SLOT') else None
LOCKS.mkdir(parents=True, exist_ok=True)
deadline = time.time() + float(os.environ.get('LOCK_WAIT', '1500'))
last = ''
while time.time() < deadline:
    if held_slot(holder): print('already holds a slot'); sys.exit(1)   # never both slots
    status = []
    for s in ([only] if only else [1, 2]):
        p = SLOTS[s]
        if p.exists():
            try:
                line = p.read_text(errors='replace').strip()
                m = re.search(r'pid=(\d+)', line)
                if m and not running(int(m.group(1))):
                    p.unlink(); event(f'removed dead lock (pid {m.group(1)} not running), slot {s}: {line}'); print('removed dead lock:', line, flush=True)
                else:
                    status.append(f'slot{s} held: {line}'); continue
            except FileNotFoundError: pass
        ram, com = free_gb(), commit_gb()
        if ram < TAKE[s][0] or com < TAKE[s][1]:
            status.append(f'slot{s} free, memory {ram:.1f} GB / commit {com:.1f} GB under {TAKE[s][0]}/{TAKE[s][1]}'); continue
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            line = f'B {datetime.datetime.now().isoformat()} {tag} pid={holder}'
            os.write(fd, (line + '\n').encode()); os.close(fd)
            (LOGS / f'slot-{holder}.txt').write_text(str(s))
            event(f'took lock slot {s}: {line} (RAM {ram:.1f} GB, commit free {com:.1f} GB)')
            print(f'taken slot {s}, {ram:.1f} GB free, commit {com:.1f} GB, pid={holder}'); sys.exit(0)
        except FileExistsError:
            status.append(f'slot{s} just taken')
    msg = ' | '.join(status)
    if msg != last: print(msg, flush=True); last = msg
    time.sleep(5)
print('TIMEOUT'); sys.exit(1)
