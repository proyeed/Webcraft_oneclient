"""S28: show where two big one-line JS files differ (first 5 differing spans). usage: difftr.py a b"""
import sys, difflib
a = open(sys.argv[1], encoding='utf-8').read(); b = open(sys.argv[2], encoding='utf-8').read()
print(sys.argv[1], len(a), sys.argv[2], len(b), 'equal' if a == b else 'DIFFERENT')
if a != b:
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False) if len(a) < 200000 else None
    i = 0; n = 0
    while i < min(len(a), len(b)) and n < 5:
        if a[i] != b[i]:
            j = i
            while j < min(len(a), len(b)) and a[j] != b[j]: j += 1
            print('  @%d  a=%r  b=%r' % (i, a[i - 20:j + 20], b[i - 20:j + 20])); n += 1; i = j
        i += 1
