r"""summarize.py TAG : R010 evidence from logs\TAG.console.log + logs\TAG.stdout -> logs\TAG.r010.txt
Lists, for Ixeris / RSLS / ImmediatelyFast: every 'left out', 'Pruned', filter ('in place of', 'disabled', 'DIAG') line,
the E-070 plugin mixin lists, R010 handler log lines, probes, lobby/OneConfig/F5 steps and frame-loop stops."""
import sys, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
tag = sys.argv[1]
con = (R / 'logs' / (tag + '.console.log')).read_text(encoding='utf-8', errors='replace').splitlines()
std = (R / 'logs' / (tag + '.stdout')).read_text(encoding='utf-8', errors='replace').splitlines()
MOD = re.compile(r'ixeris|rsls|immediatelyfast', re.I)
out = []
def sec(t): out.append('\n== ' + t)
sec('left out / pruned / failed (Ixeris, RSLS, ImmediatelyFast), distinct')
seen = set()
for l in con:
    if MOD.search(l) and re.search(r'left out|Pruned|pruned|does not fit|Mixin apply for mod', l):
        k = re.sub(r'^\s*\d+\.\d\s+', '', l)[:400]
        if k not in seen: seen.add(k); out.append(k)
if not seen: out.append('(none)')
sec('filter lines (v29 style "in place of" / "disabled" / R010-DIAG)')
n = 0
for l in con:
    if re.search(r'in place of access\.ISoundExecutor|in place of MixinSoundExecutor|font atlas resizing is disabled|Ixeris browser port uses SDL cursor-queue|R010-DIAG', l):
        out.append(l[:300]); n += 1
if not n: out.append('(none)')
sec('plugin mixin lists (E-070) for ixeris')
for l in con:
    if '[E-070] ixeris' in l: out.append(l[:700])
sec('R010 handler lines')
for l in con:
    if '[R010]' in l: out.append(l[:300])
sec('run steps')
for l in std:
    if re.search(r'seeded|opened|UNTIL|STARTUP|PROBE|clicked|key |reloaded|RESULT|WATCHER', l): out.append(l[:500])
sec('frame loop')
out.append('frame attempts failed: %d; FRAME LOOP STOPPED: %d' % (sum('frame attempt' in l and 'failed' in l for l in con),
                                                                   sum('FRAME LOOP STOPPED' in l for l in con)))
(R / 'logs' / (tag + '.r010.txt')).write_text('\n'.join(out) + '\n', encoding='utf-8')
print('\n'.join(out))
