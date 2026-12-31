import sys, re
sys.argv = [sys.argv[0], '__none__']
exec(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload\tools\wasmscan.py').read())
hits = []
for fi, off, sz in bodies:
    b = d[off:off + sz]
    for m in re.finditer(b'\x41\xac\x02[\x48\x4e\x4a\x4c]', b):
        win = b[max(0,m.start()-60): m.start() + 60]
        if re.search(b'\x41\x02[\x48\x4e\x4a\x4c]', win) or re.search(b'\x41\x01[\x48\x4e\x4a\x4c]', win):  # i32.const 2 ; i32.ge_s  | const 1 gt_s
            hits.append((fi, off, sz, off + m.start()))
print('candidates', len(hits))
for fi, off, sz, at in hits[:20]:
    print(fi, 'body', off, 'size', sz, 'at', at, d[at - 40:at + 40].hex(' '))

