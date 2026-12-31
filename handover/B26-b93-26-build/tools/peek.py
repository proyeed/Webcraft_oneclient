"""S18: print context around a literal (or @offset) in a dumped source file.
usage: peek.py <file in S17\\src> <literal|@offset> [before=300] [after=600] [max=5]"""
import sys
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S17-b93-25-lobby-build-freeze\src'
f, pat = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 300; a = int(sys.argv[4]) if len(sys.argv) > 4 else 600
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 5
t = open(S + '\\' + f, encoding='utf-8').read()
if pat.startswith('@'):
    offs = [int(pat[1:])]
else:
    offs = []; i = t.find(pat)
    while i >= 0:
        offs.append(i); i = t.find(pat, i + 1)
print('count', len(offs))
for o in offs[:mx]:
    print('=====', o); print(t[max(0, o - b):o + a])
