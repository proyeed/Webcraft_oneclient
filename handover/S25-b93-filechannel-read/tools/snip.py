"""S24: print text at (line, col) of a dumped script. usage: snip.py FILE LINE0 COL [BEFORE=150] [AFTER=700]"""
import sys
f, ln, col = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
b = int(sys.argv[4]) if len(sys.argv) > 4 else 150; a = int(sys.argv[5]) if len(sys.argv) > 5 else 700
lines = open(f, encoding='utf-8', errors='replace').read().split('\n')
print('lines', len(lines)); s = lines[ln]; print(s[max(0, col - b):col + a])
