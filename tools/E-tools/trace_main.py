"""trace_main.py <trace.json> [window_s]: what the renderer main thread did in the last window_s seconds of a Chrome trace.
Prints the long (>500 ms) events and the event names by total time in the window (self time is not separated)."""
import json, sys, collections
d = json.load(open(sys.argv[1], encoding='utf-8', errors='replace'))
ev = d['traceEvents'] if isinstance(d, dict) else d
win = float(sys.argv[2]) if len(sys.argv) > 2 else 60
names = {}
for e in ev:
    if e.get('ph') == 'M' and e.get('name') == 'thread_name': names[(e['pid'], e['tid'])] = e['args']['name']
mains = [k for k, v in names.items() if v == 'CrRendererMain']
cnt = collections.Counter((e.get('pid'), e.get('tid')) for e in ev if (e.get('pid'), e.get('tid')) in mains)
print('renderer main threads (events):', cnt.most_common())
key = cnt.most_common(1)[0][0]
mine = [e for e in ev if (e.get('pid'), e.get('tid')) == key and 'ts' in e]
end = max(e['ts'] + e.get('dur', 0) for e in mine); start = end - win * 1e6
print('trace end %.1f s after first event' % ((end - min(e['ts'] for e in mine)) / 1e6))
open_b = {}
tot = collections.Counter()
for e in mine:
    ph = e.get('ph'); ts = e['ts']; dur = e.get('dur', 0)
    if ph == 'X' and ts + dur >= start:
        tot[e['name']] += (min(ts + dur, end) - max(ts, start)) / 1e6
        if dur > 5e5: print('LONG %.1f s  %s  at %.1f  args=%s' % (dur / 1e6, e['name'], (ts - start) / 1e6, str(e.get('args'))[:200]))
    elif ph == 'B': open_b.setdefault(e['name'], []).append(e)
    elif ph == 'E' and open_b.get(e['name']): open_b[e['name']].pop()
for n, l in open_b.items():
    for e in l: print('STILL OPEN at trace end:', n, 'since %.1f s before end' % ((end - e['ts']) / 1e6), str(e.get('args'))[:200])
print('time by event name in the last %d s:' % win)
for n, t in tot.most_common(25): print('  %7.1f s  %s' % (t, n))
# other threads of that renderer with most time (GC helpers, etc.)
other = collections.Counter()
for e in ev:
    if e.get('pid') == key[0] and e.get('ph') == 'X' and e.get('ts', 0) >= start:
        other[(names.get((e['pid'], e['tid']), str(e['tid'])), e['name'])] += e.get('dur', 0) / 1e6
print('renderer process, all threads, top events in window:')
for (t, n), v in other.most_common(20): print('  %7.1f s  %-22s %s' % (v, t, n))
