"""T21: pull the key lines out of a run's console log and stdout. usage: t21-series.py TAG"""
import re, sys
from pathlib import Path
L = Path(__file__).resolve().parent.parent / 'logs'; tag = sys.argv[1]
con = (L / (tag + '.console.log')).read_text(encoding='utf-8', errors='replace').splitlines()
std = (L / (tag + '.stdout')).read_text(encoding='utf-8', errors='replace').splitlines()
out = []
R = re.compile(r'^\s*([\d.]+) .*\[CR1\] (\d+) s: JS heap (\d+) MB used / (\d+) total / (\d+) limit.*?WebAssembly memory (\d+) MB.*?step: ([^|]+)\|.*?GL textures \+(\d+)/-(\d+), buffers \+(\d+)/-(\d+); WebGPU textures \+(\d+)/-(\d+) \((\d+) MB live\), buffers \+(\d+)/-(\d+) \((\d+) MB live\); texture uploads total (\d+) MB \| mod debug.log buffer: (\d+) formatted')
out.append('## CR1 series (harness t, CR1 t, JS heap used/total, wasm MB, step, GL tex live, GL buf live, WebGPU tex/buf live MB, uploads MB, debug.log formatted)')
for l in con:
    m = R.search(l)
    if m:
        g = m.groups()
        out.append('%7s cr1=%4ss heap=%s/%s wasm=%s step=%s GLtex live=%d GLbuf live=%d gpuTex=%sMB gpuBuf=%sMB up=%sMB dbg=%s' % (
            g[0], g[1], g[2], g[3], g[5], g[6].strip(), int(g[7]) - int(g[8]), int(g[9]) - int(g[10]), g[13], g[16], g[17], g[18]))
    elif '[CR1]' in l and (' s: JS heap' not in l): out.append('CR1-OTHER ' + l[:400])
pats = [('B93-19', r'\[B93-19\] first|squish|DIFFERENT'), ('S11', r'stall summary'), ('S13', r'\[S13\]'), ('S15', r'\[S15\] long'),
        ('GFX', r'WebGPU failed|context ?lost|device lost|device\.lost|uncapturederror|navigated|RENDERER CRASH'), ('OPT1', r'\[OPT1\]')]
for name, p in pats:
    rx = re.compile(p); hits = [l[:500] for l in con if rx.search(l)]
    out.append('## %s (%d lines)' % (name, len(hits))); out += hits[:12] + (['...'] + hits[-3:] if len(hits) > 15 else hits[12:15])
for name, p in [('LAG1', r'\[LAG1\] \d'), ('B93-12', r'\[B93-12\] view')]:
    rx = re.compile(p); hits = [l for l in con if rx.search(l)]
    out.append('## %s (%d lines, every 6th)' % (name, len(hits)))
    for l in hits[::6]:
        m = re.search(r'browser frames \d+ \(([\d.]+)/s\).*?worst gap: frame (\d+) ms', l) or re.search(r'last (\d+) s: game (\d+) FPS', l)
        out.append(l.split(' ', 2)[0].strip() + ' ' + (str(m.groups()) if m else l[:200]))
out.append('## counts')
for p in ['Ticking entity', 'Disconnected', 'lost connection', 'Render Frame', 'JVM loop time budget']:
    out.append('%s: %d' % (p, sum(1 for l in con if p in l)))
out.append('## MEM / FPS lines (stdout)')
out += [l for l in std if ' MEM ' in l or 'FPS' in l or 'SOAK' in l or 'STAY' in l or 'STARTUP' in l or 'UNTIL' in l or 'GONE' in l or 'CRASH' in l or 'DOWNLOAD' in l]
(L / (tag + '.key-lines.txt')).write_text('\n'.join(out) + '\n', encoding='utf-8'); print(len(out), 'lines ->', L / (tag + '.key-lines.txt'))
