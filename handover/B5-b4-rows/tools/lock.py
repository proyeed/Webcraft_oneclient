"""Shared test/build lock, three slots (conductor rule, 5:45 PM PST Dec 25).
Usage: python lock.py take <tag> | python lock.py release | python lock.py watch <pid>
Slots: locks\\browser.lock (1), browser2.lock (2), browser3.lock (3). Any run goes in any free slot; take one when at least
7 GB RAM is free (measured with the other runs going). No commit floor.
watch: every 30 s check free RAM. Two checks in a row under 1.5 GB: a slot-2/3 run stops if it is the most recently
started of the held locks; a slot-1 run stops only under 1 GB (two checks in a row). Stopping kills this task's test
driver and its browser, writes logs\\VOID and releases the slot.
The lock line ends with ' pid=<N>' (the PowerShell script holding the slot for the whole step); a lock whose pid is not
running is dead and is removed. Take, release and removals go to locks\\lock-events.log. Never more than one slot per task.
take writes the slot number to logs\\slot-<holder pid>.txt (the run scripts give slot 2/3 runs their own names/profile)."""
import os, sys, time, ctypes, datetime, re, subprocess
from pathlib import Path
LOCKS = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\locks')
SLOTS = {1: LOCKS / 'browser.lock', 2: LOCKS / 'browser2.lock', 3: LOCKS / 'browser3.lock'}
TAKE_RAM = 7.0
STOP_RAM = {1: 1.0, 2: 1.5, 3: 1.5}
EVENTS = LOCKS / 'lock-events.log'
LOGS = Path(__file__).resolve().parent.parent / 'logs'
TS = re.compile(r'(\d{4}-\d\d-\d\d)[T ](\d\d:\d\d:\d\d)')

class MS(ctypes.Structure):
    _fields_ = [('l', ctypes.c_ulong), ('load', ctypes.c_ulong), ('tot', ctypes.c_ulonglong), ('avail', ctypes.c_ulonglong),
                ('tp', ctypes.c_ulonglong), ('ap', ctypes.c_ulonglong), ('tv', ctypes.c_ulonglong), ('av', ctypes.c_ulonglong), ('x', ctypes.c_ulonglong)]
def free_gb():
    m = MS(); m.l = ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.avail / 2**30

def running(pid):
    out = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout
    return str(pid) in out

def event(msg):
    with open(EVENTS, 'a', encoding='utf-8') as f: f.write(f'{datetime.datetime.now().isoformat(timespec="seconds")} B {msg}\n')

def read(p):
    try: return p.read_text(errors='replace').strip()
    except FileNotFoundError: return None

def mine(slot, pid):
    t = read(SLOTS[slot]); return bool(t) and t.startswith('B ') and f'pid={pid}' in t

def held_slot(pid):
    for s in SLOTS:
        if mine(s, pid): return s
    return None

def started(line):
    m = TS.search(line or '')
    return f'{m.group(1)}T{m.group(2)}' if m else ''

def newest_is(pid):
    lines = {s: read(p) for s, p in SLOTS.items()}
    mine_s = held_slot(pid)
    if not mine_s: return False
    me = started(lines[mine_s])
    return all(started(l) <= me for s, l in lines.items() if l and s != mine_s)

def release(pid, why='released own lock'):
    for s, p in SLOTS.items():
        if mine(s, pid):
            line = read(p); p.unlink(); event(f'{why} (slot {s}): {line}'); print('released slot', s)
    (LOGS / f'slot-{pid}.txt').unlink(missing_ok=True)

if sys.argv[1] == 'watch':
    pid = int(sys.argv[2]); low = 0
    while running(pid):
        s = held_slot(pid) or 1
        ram = free_gb()
        low = low + 1 if ram < STOP_RAM[s] else 0
        if low >= 2 and (s == 1 or newest_is(pid)):
            ps = subprocess.run(['powershell', '-NoProfile', '-Command', "Get-CimInstance Win32_Process | ? { $_.CommandLine -like '*B5-b4-rows\\tools\\kiro-D-run.py*' } | % { $_.ProcessId }"], capture_output=True, text=True).stdout.split()
            for p in ps: subprocess.run(['taskkill', '/F', '/T', '/PID', p], capture_output=True)
            (LOGS / 'VOID').write_text(f'{datetime.datetime.now().isoformat()} slot {s}: RAM {ram:.1f} GB twice under {STOP_RAM[s]} GB, run pid {pid} stopped\n')
            release(pid, f'stopped run, RAM under slot {s} floor twice, released')
            print('VOID: memory low, run stopped', flush=True); sys.exit(2)
        time.sleep(30)
    sys.exit(0)

holder = int(os.environ.get('LOCK_PID') or os.getppid())
if sys.argv[1] == 'release':
    release(holder); sys.exit(0)

tag = sys.argv[2] if len(sys.argv) > 2 else ''
LOCKS.mkdir(parents=True, exist_ok=True)
deadline = time.time() + float(os.environ.get('LOCK_WAIT', '1500'))
last = ''
while time.time() < deadline:
    if held_slot(holder): print('already holds a slot'); sys.exit(1)   # never more than one slot
    status = []
    for s, p in SLOTS.items():
        line = read(p)
        if line is not None:
            m = re.search(r'pid=(\d+)', line)
            if m and not running(int(m.group(1))):
                try: p.unlink()
                except FileNotFoundError: pass
                event(f'removed dead lock (pid {m.group(1)} not running), slot {s}: {line}'); print('removed dead lock:', line, flush=True)
            else:
                status.append(f'slot{s} held: {line}'); continue
        ram = free_gb()
        if ram < TAKE_RAM:
            status.append(f'slot{s} free, RAM {ram:.1f} GB under {TAKE_RAM}'); continue
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            line = f'B {datetime.datetime.now().isoformat()} {tag} pid={holder}'
            os.write(fd, (line + '\n').encode()); os.close(fd)
            (LOGS / f'slot-{holder}.txt').write_text(str(s))
            event(f'took lock slot {s}: {line} (RAM {ram:.1f} GB)')
            print(f'taken slot {s}, {ram:.1f} GB free, pid={holder}'); sys.exit(0)
        except FileExistsError:
            status.append(f'slot{s} just taken')
    msg = ' | '.join(status)
    if msg != last: print(msg, flush=True); last = msg
    time.sleep(5)
print('TIMEOUT'); sys.exit(1)
