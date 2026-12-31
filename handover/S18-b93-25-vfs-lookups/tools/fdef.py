"""S18: find the nearest definitions of minified names before an offset.
usage: fdef.py <file> <offset> name1 name2 ... [--len=700]"""
import sys, re
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S17-b93-25-lobby-build-freeze\src'
args = [a for a in sys.argv[1:] if not a.startswith('--')]; ln = 700
for a in sys.argv[1:]:
    if a.startswith('--len='): ln = int(a[6:])
t = open(S + '\\' + args[0], encoding='utf-8').read(); off = int(args[1])
for n in args[2:]:
    best = -1
    for pat in (r'function %s\(' % re.escape(n), r'[,;{ (]%s=function\(' % re.escape(n), r'[,;{ (]%s=tg\(function\(' % re.escape(n), r'[,;{(]\s*(?:var |let |const )?%s=' % re.escape(n)):
        for m in re.finditer(pat, t[:off]): best = max(best, m.start())
    print('=====', n, best); print(t[best:best + ln] if best >= 0 else '(none)')
