import re, glob, os, sys
seen = set()
for f in glob.glob(sys.argv[1] + r'\**\*.*', recursive=True):
    t = open(f, 'rb').read().decode('utf-8', 'replace')
    for m in re.finditer(r'indexedDB\.open\(([^,)]{1,80})', t): seen.add((os.path.basename(f), 'open', m.group(1)))
    for m in re.finditer(r'"((?:minecraft|webcraft)[_-][A-Za-z0-9_.-]+)"', t): seen.add((os.path.basename(f), 'str', m.group(1)))
    for m in re.finditer(r'/saves/', t): seen.add((os.path.basename(f), 'saves', t[max(0, m.start() - 60):m.end() + 40].replace('\n', ' ')))
for s in sorted(seen): print(*s)
