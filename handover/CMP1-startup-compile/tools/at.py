import sys
p = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CMP1-startup-compile\src\b32L\jvm_js_translator.js'
lines = open(p, 'r', encoding='utf-8').read().split('\n')
ln, col, n = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 1500
b = int(sys.argv[4]) if len(sys.argv) > 4 else 200
print(len(lines), 'lines; line', ln, 'len', len(lines[ln]))
print(lines[ln][max(0, col - b):col + n])
