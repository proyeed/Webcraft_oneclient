import sys
# usage: count.py patfile file1 file2 ...   (one pattern per line)
pats = [l.rstrip('\n') for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
texts = [(p, open(p, encoding='utf-8', errors='replace').read()) for p in sys.argv[2:]]
print('pattern'.ljust(60), *[str(i) for i in range(len(texts))])
for p in pats:
    print(p[:60].ljust(60), *[t.count(p) for _, t in texts])
