"""ENG2: per harness tag, how many runs print the fail-safe line and how many [FB5 frames] rebuild lines; key lines of ServerLevel."""
import glob, os, re
E = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = os.path.join(E, 'work', 'h5')
for tag in ['c2', 'ep-c2', 'mut-gather', 'mut-set', 'mut-noeffect', 'mut-second', 'mut-log']:
    runs = sorted(glob.glob(os.path.join(H, tag, '*.txt')))
    counts = [open(p, encoding='utf-8', errors='replace').read() for p in runs]
    fs = [t.count('Mixin frame metadata could not be rebuilt') for t in counts]
    fr = sum(t.count('[FB5 frames]') for t in counts)
    print('%s: runs=%d runs-with-failsafe-line=%d max-lines-per-run=%d [FB5 frames]-lines=%d' % (tag, len(runs), sum(1 for x in fs if x), max(fs or [0]), fr))
for tag in ['mut-gather', 'mut-set', 'mut-noeffect', 'mut-second', 'mut-log']:
    print('--- %s ServerLevel-server' % tag)
    for l in open(os.path.join(H, tag, 'net.minecraft.server.level.ServerLevel-server.txt'), encoding='utf-8', errors='replace'):
        if 'could not be rebuilt' in l or l.startswith('[FB5 frames]') or l.startswith('[result]'):
            print('  ' + l.rstrip()[:330])
