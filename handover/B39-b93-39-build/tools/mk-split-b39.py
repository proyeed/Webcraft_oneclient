from pathlib import Path
B = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B39-b93-39-build')
s = (B / 'tools' / 'split-b38.py').read_text(encoding='utf-8')
def rep(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
rep("H / 'B38-b93-38-build' / 'inputs' / 'r801']\n", "H / 'B38-b93-38-build' / 'inputs' / 'r801', H / 'B39-b93-39-build' / 'inputs' / 'r781', H / 'B39-b93-39-build' / 'inputs' / 'r810']\n")
rep("out = str(H / 'B38-b93-38-build' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '38'}", "out = str(H / 'B39-b93-39-build' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '39'}")
rep("B90_TAG=('B93-38' if", "B90_TAG=('B93-39' if")
s = "# B39 copy of B38 split-b38.py: + B39\\inputs\\r781 (CD2 781, byte copy) then B39\\inputs\\r810 (SCN1 810 only, byte copy) after r801; output B39\\build as b93-39, tag B93-39.\n" + s
(B / 'tools' / 'split-b39.py').write_text(s, encoding='utf-8')
