"""rx.py FILE REGEX [START] [END] [CTX] - regex hits (with context) inside a char range of a big text file."""
import sys, re
p, rx = sys.argv[1], sys.argv[2]
s = int(sys.argv[3]) if len(sys.argv) > 3 else 0
e = int(sys.argv[4]) if len(sys.argv) > 4 else -1
c = int(sys.argv[5]) if len(sys.argv) > 5 else 200
t = open(p, encoding='utf-8', errors='replace').read()
seg = t[s:e if e >= 0 else len(t)]
for k, m in enumerate(re.finditer(rx, seg)):
    if k >= 20: break
    i = s + m.start()
    print(f'@{i}:', t[max(0, i - c):i + c + len(m.group(0))].replace('\n', '\\n')); print('-----')
