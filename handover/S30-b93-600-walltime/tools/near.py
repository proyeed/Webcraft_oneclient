"""S30: list every match of a literal with its offset, and print the text of the match nearest before a given offset.
usage: near.py file literal offset [chars]"""
import sys
t = open(sys.argv[1], encoding='utf-8').read(); s = sys.argv[2]; off = int(sys.argv[3]); n = int(sys.argv[4]) if len(sys.argv) > 4 else 1500
L = []; i = 0
while True:
    i = t.find(s, i)
    if i < 0: break
    L.append(i); i += 1
print('matches', L)
b = [x for x in L if x < off]
if b: print(t[b[-1]:b[-1] + n])
