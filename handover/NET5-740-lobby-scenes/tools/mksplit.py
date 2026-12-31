# NET5: builder = B36S split-b36.py with B34S inputs\r740 replaced by NET5\recipes (740b), output NET5\build as b93-37-net5, tag B93-37N5
import sys
s = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B36S-b93-36-stage\tools\split-b36.py', encoding='utf-8').read()
reps = [("[I / r for r in SPLITS['rec']]", "[(H / 'NET5-740-lobby-scenes' / 'recipes' if r == 'r740' else I / r) for r in SPLITS['rec']]"),
        ("out = str(H / 'B36S-b93-36-stage' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '36s'}.get(split, '33' + split), '' if kind == 'plain' else '-lithium')))",
         "out = str(H / 'NET5-740-lobby-scenes' / 'build' / ('webcraft-v31-preview-b93-37-net5%s.html' % ('' if kind == 'plain' else '-lithium')))"),
        ("B90_TAG=('B93-36S' if split", "B90_TAG=('B93-37N5' if split")]
for a, b in reps:
    assert s.count(a) == 1, a
    s = s.replace(a, b)
s = '# NET5 copy of B36S split-b36.py: r740 -> NET5\\recipes (740b); output NET5\\build b93-37-net5; tag B93-37N5.\n' + s
open(sys.argv[1], 'w', encoding='utf-8').write(s); print('ok')
