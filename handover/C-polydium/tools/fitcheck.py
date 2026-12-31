"""Compile and run FitCheck over Polydium's client mixins. usage: fitcheck.py [regex] -> logs\\fitcheck.txt"""
import subprocess, sys
C = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-C'
L = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\org\ow2\asm'
CP = L + r'\asm\9.10.1\asm-9.10.1.jar;' + L + r'\asm-tree\9.10.1\asm-tree-9.10.1.jar'
r = subprocess.run(['javac', '-nowarn', '-cp', CP, '-d', C + r'\tools\fc', C + r'\tools\FitCheck.java'], capture_output=True, text=True)
if r.returncode: print(r.stdout, r.stderr); sys.exit(1)
args = ['java', '-cp', CP + ';' + C + r'\tools\fc', 'FitCheck', r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar',
        C + r'\engine-classes', r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\26.3\minecraft-26.3-client.jar',
        r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\gpu-relocations.json', 'org/polyfrost/polydium/mixin/client/'] + sys.argv[1:]
r = subprocess.run(args, capture_output=True, text=True, errors='replace')
open(C + r'\logs\fitcheck.txt', 'w', encoding='utf-8').write(r.stdout + r.stderr)
from collections import Counter
print(Counter(l.split()[0] for l in r.stdout.splitlines() if l.strip()))
print(r.stderr[-2000:])
