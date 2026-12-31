r"""T28 errdiff.py (T29: set ERRDIFF_EXC=1 for the Immutable/copyOf/ClassCastException variant) NEWLOG OLDLOG: missing-resource / file / texture / sound error lines in NEWLOG that OLDLOG does not have.
Works on p4-run console.log ("  12.3 kind text") and chrome_debug.log ('[pid:tid:date:INFO:CONSOLE:N] "text", source').
Lines are normalised (time prefix dropped, numbers -> #) and compared as sets; counts are printed for both."""
import re, sys
from collections import Counter
PAT = re.compile(r'Missing|missing|not found|NotFound|NoSuchFile|Unable to|Failed to load|Couldn.t|Unknown|FileNotFound|No such|'
                 r'Invalid path|does not exist|texture|sound', re.I)
import os
if os.environ.get('ERRDIFF_EXC'): PAT = re.compile(r'Immutable|copyOf|ClassCastException')
NOISE = re.compile(r'Failed to load resource: net::ERR_FAILED|cloudflareinsights', re.I)
def lines(p):
    c = Counter()
    for l in open(p, encoding='utf-8', errors='replace'):
        m = re.search(r'CONSOLE:\d+\] "(.*)", source', l)
        t = m.group(1) if m else re.sub(r'^\s*[\d.]+ \S+ ', '', l.rstrip('\n'))
        if not PAT.search(t) or NOISE.search(t): continue
        if not re.search(r'warn|error|fail|missing|not found|unable|couldn|unknown|exception|no such', t, re.I): continue
        c[re.sub(r'\d+', '#', t)[:240]] += 1
    return c
new, old = lines(sys.argv[1]), lines(sys.argv[2])
print('matching lines: new', sum(new.values()), 'distinct', len(new), '| old', sum(old.values()), 'distinct', len(old))
only = [k for k in new if k not in old]
print('only in new (%d distinct):' % len(only))
for k in only: print('  %4d  %s' % (new[k], k))
gone = [k for k in old if k not in new]
print('only in old (%d distinct):' % len(gone))
for k in gone[:40]: print('  %4d  %s' % (old[k], k))
