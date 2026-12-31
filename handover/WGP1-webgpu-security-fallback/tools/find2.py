import sys
t = open(sys.argv[1], encoding='utf-8').read()
i = 0
while True:
    i = t.find('.set(W[G[', i)
    if i < 0: break
    print(i, t[i - 200:i + 120].replace('\n', ' ')); print()
    i += 5
