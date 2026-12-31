"""grep helper: g.py <file> <ctx_before> <ctx_after> <literal>... ; prints offsets and context of each literal (max 12 each)."""
import sys
t = open(sys.argv[1], encoding='utf-8').read()
b, a = int(sys.argv[2]), int(sys.argv[3])
for k in sys.argv[4:]:
    i = -1; n = 0; offs = []
    while True:
        i = t.find(k, i + 1)
        if i < 0: break
        offs.append(i)
    print('##', repr(k), len(offs), offs[:40])
    if a or b:
        for o in offs[:12]:
            print('  @', o, t[max(0, o - b):o + a].replace('\n', ' '))
