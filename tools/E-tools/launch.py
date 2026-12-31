"""launch.py <tag> <ps1>: start locked.py running the ps1 in the background, output to webcraft-E\\E-<tag>.out/.err"""
import sys, subprocess
E = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\'
tag, ps1 = sys.argv[1], sys.argv[2]
out = open(E + 'E-%s.out' % tag, 'w'); err = open(E + 'E-%s.err' % tag, 'w')
p = subprocess.Popen([sys.executable, E + 'tools\\locked.py', 'powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps1],
                     stdout=out, stderr=err, creationflags=0x00000200 | 0x08000000)
print('started pid', p.pid)
