from pathlib import Path
B = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B41-b93-41-build')
s = (B / 'tools' / 'split-b40.py').read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("H / 'B40-b93-40-build' / 'inputs' / 'r811']\n", "H / 'B41-b93-41-build' / 'inputs' / 'r811']\n")
rep("out = str(H / 'B40-b93-40-build' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '40'}", "out = str(H / 'B41-b93-41-build' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '41'}")
rep("B90_TAG=('B93-40' if", "B90_TAG=('B93-41' if")
s = "# B41 copy of B40 split-b40.py: B40\\inputs\\r811 (811 v2) -> B41\\inputs\\r811 (LATCH1 811 v3, byte copy, same name/id); output B41\\build as b93-41, tag B93-41.\n" + s
(B / 'tools' / 'split-b41.py').write_text(s, encoding='utf-8')
print('ok')
