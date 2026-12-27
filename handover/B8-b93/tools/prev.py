"""prev.py FILEKEY OFFSET REGEX [N]: last N matches of REGEX before OFFSET in the beta.93 script (with 120 chars context)."""
import sys, re
N = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93'
F = {'tr': r'jvm\js_translator.js', 'br': r'jvm\js_bridge.js', 'mr': r'js_all\js_modrinth.js', 'b5': r'boot\slot5.bin'}
t = open(N + r'\x93\\' + F[sys.argv[1]], encoding='latin-1').read()
off = int(sys.argv[2]); n = int(sys.argv[4]) if len(sys.argv) > 4 else 3
ms = [m for m in re.finditer(sys.argv[3].replace('~', chr(34)), t[:off])][-n:]
for m in ms: print(m.start(), t[m.start() - 60:m.end() + 60].replace('\n', ' '))

