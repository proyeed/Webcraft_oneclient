"""S15: list the synchronous stacks of Console warnings inside a line window of a Chrome Console log.
usage: python stacks.py <log> <from_line> <to_line>
Prints, per stacked message: line, message head, depth, whether stepTrip / Ol-style stepping is on the stack,
the jvm__ frame that calls stepTrip, and the outermost jvm__ frames (the long-running main-thread caller)."""
import re, sys, collections
log, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
MSG = re.compile(r'^(webcraft-v31\S*|VM\d+:\d+) ')
ASYNC = re.compile(r'^(requestAnimationFrame|setTimeout|Promise\.then|postMessage|Worker\.postMessage|MessagePort\.postMessage)$')
lines = []
with open(log, encoding='utf-8', errors='replace') as fh:
    for n, s in enumerate(fh, 1):
        if n > b: break
        if n >= a: lines.append((n, s.rstrip('\n')))
stacks = []
i = 0
while i < len(lines):
    n, s = lines[i]
    if MSG.match(s) and i + 1 < len(lines) and not MSG.match(lines[i + 1][1]):
        fr = []; j = i + 1
        while j < len(lines) and not MSG.match(lines[j][1]) and not ASYNC.match(lines[j][1]):
            fr.append(lines[j][1]); j += 1
        stacks.append((n, MSG.sub('', s)[:70], fr))
        while j < len(lines) and not MSG.match(lines[j][1]): j += 1
        i = j
    else:
        i += 1
outer = collections.Counter()
for n, m, fr in stacks:
    trip = next((k for k, f in enumerate(fr) if f.startswith('stepTrip')), None)
    caller = fr[trip + 1] if trip is not None and trip + 1 < len(fr) else '-'
    jv = [f.split(' @')[0] for f in fr if f.startswith('jvm__')]
    outer.update(set(jv))
    print(f"{n} d={len(fr)} trip={trip is not None} caller={caller} | {m} | outer: {' < '.join(jv[-6:])}")
print('--- jvm frames by number of stacks they appear in (of', len(stacks), ')')
for k, c in outer.most_common(25): print(c, k)
