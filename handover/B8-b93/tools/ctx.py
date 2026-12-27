"""ctx.py FILEKEY PATTERN [before] [after] [max]: print every occurrence of PATTERN (literal) in beta.90 and beta.93 copies of a script.
FILEKEY: tr (translator), br (bridge), mr (modrinth), b5 (boot slot5)."""
import sys
N = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93'
X90 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\x90'
F = {'tr': r'jvm\js_translator.js', 'br': r'jvm\js_bridge.js', 'mr': r'js_all\js_modrinth.js', 'b5': r'boot\slot5.bin'}
k, pat = sys.argv[1], sys.argv[2].replace('~', chr(34))
b = int(sys.argv[3]) if len(sys.argv) > 3 else 200; a = int(sys.argv[4]) if len(sys.argv) > 4 else 300; mx = int(sys.argv[5]) if len(sys.argv) > 5 else 4
for tag, root in (('b90', X90), ('b93', N + r'\x93')):
    try: t = open(root + '\\' + F[k], encoding='latin-1').read()
    except FileNotFoundError: print(tag, 'missing'); continue
    c = t.count(pat); print('=====', tag, 'count', c)
    i = -1
    for _ in range(min(c, mx)):
        i = t.find(pat, i + 1); print('@%d: %s' % (i, t[max(0, i - b):i + a].replace('\n', '\\n'))); print('--')

