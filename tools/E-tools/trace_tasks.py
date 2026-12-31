"""trace_tasks.py <trace.json> <pid> <tid> [window_s]: the main thread's timer/JS tasks in the last window: count, durations, functions."""
import json, sys, collections
d = json.load(open(sys.argv[1], encoding='utf-8', errors='replace'))
ev = d['traceEvents'] if isinstance(d, dict) else d
pid, tid = int(sys.argv[2]), int(sys.argv[3]); win = float(sys.argv[4]) if len(sys.argv) > 4 else 60
mine = [e for e in ev if e.get('pid') == pid and e.get('tid') == tid and 'ts' in e]
end = max(e['ts'] + e.get('dur', 0) for e in mine); start = end - win * 1e6
first = min(e['ts'] for e in mine)
print('thread span %.1f s' % ((end - first) / 1e6))
fn = collections.Counter(); durs = []
for e in mine:
    if e.get('ph') != 'X' or e['ts'] < start: continue
    if e['name'] in ('v8.callFunction', 'FunctionCall', 'TimerFire', 'v8.run', 'EvaluateScript'):
        a = e.get('args', {}).get('data', {}) or {}
        k = (e['name'], str(a.get('functionName', '')), str(a.get('url', ''))[-40:], a.get('lineNumber'), a.get('timerId'))
        fn[k] += e.get('dur', 0) / 1e6; durs.append(e.get('dur', 0) / 1e3)
print('JS calls in window:', len(durs), 'max ms %.1f' % (max(durs) if durs else 0), 'median ms %.2f' % (sorted(durs)[len(durs)//2] if durs else 0))
for k, v in fn.most_common(15): print('  %6.2f s  %s' % (v, k))
# 10 s buckets of main-thread busy time over the whole span (to see when the stop starts)
b = collections.Counter()
for e in mine:
    if e.get('ph') == 'X' and e['name'] == 'ThreadControllerImpl::RunTask': b[int((e['ts'] - first) / 1e7)] += e.get('dur', 0) / 1e6
print('busy s per 10 s bucket:', ' '.join('%d:%.1f' % (k * 10, b[k]) for k in sorted(b)))
