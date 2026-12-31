from pathlib import Path
B = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B40-b93-40-build')
s = (B / 'tools' / 'split-b39.py').read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("H / 'B39-b93-39-build' / 'inputs' / 'r810']\n", "H / 'B39-b93-39-build' / 'inputs' / 'r810', H / 'B40-b93-40-build' / 'inputs' / 'r811']\n")
rep("out = str(H / 'B39-b93-39-build' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '39'}", "out = str(H / 'B40-b93-40-build' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '40'}")
rep("B90_TAG=('B93-39' if", "B90_TAG=('B93-40' if")
s = "# B40 copy of B39 split-b39.py: + B40\\inputs\\r811 (LATCH1 811, byte copy) after B39\\inputs\\r810; output B40\\build as b93-40, tag B93-40.\n" + s
(B / 'tools' / 'split-b40.py').write_text(s, encoding='utf-8')
