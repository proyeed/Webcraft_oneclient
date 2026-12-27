"""slice.py FILEKEY START LEN [b90]: print a slice of the beta.93 (or beta.90) script; long base64 runs are shortened."""
import sys, re
N = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93'
X90 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools\x90'
F = {'tr': r'jvm\js_translator.js', 'br': r'jvm\js_bridge.js', 'mr': r'js_all\js_modrinth.js', 'b5': r'boot\slot5.bin'}
root = X90 if len(sys.argv) > 4 and sys.argv[4] == 'b90' else N + r'\x93'
t = open(root + '\\' + F[sys.argv[1]], encoding='latin-1').read()
s = t[int(sys.argv[2]):int(sys.argv[2]) + int(sys.argv[3])]
print(re.sub(r'[A-Za-z0-9+/=]{200,}', lambda m: '<b64 %d>' % len(m.group(0)), s))
