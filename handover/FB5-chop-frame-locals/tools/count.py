"""FB2: per harness run, count every mod handler into the class and check where it landed, plus Webcraft port-code markers.
usage: count.py <tag> <Class> <side>   (reads work/h/<tag>/<Class>-<side>-out.class and .cfg)
A handler counts as applied when the woven class has a merged method named ...$<mod>$<handler> (Mixin's merge naming)
or the handler is an accessor/overwrite/shadow-free member found by name, and a call to it exists in a target method."""
import json, os, re, subprocess, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W1 = os.path.join(D, '..', 'FB1-mojang-fallbacks', 'work')
tag, cls, side = sys.argv[1:4]
idx = json.load(open(os.path.join(W1, 'index.json')))
base = os.path.join(D, 'work', 'h', tag, '%s-%s' % (cls, side))
cfgs = dict(l.strip().split('=') for l in open(base + '.cfg') if '=' in l)
out = subprocess.run(['javap', '-p', '-c', base + '-out.class'], capture_output=True, text=True).stdout
# split into methods: header lines start with two spaces and contain '(' and end with ';'
methods, cur = {}, None
for l in out.splitlines():
    if re.match(r'^  \S.*\(.*\).*;$', l): cur = l.strip(); methods[cur] = []
    elif cur: methods[cur].append(l)
MARK = {'LivingEntity': [('hurtServer', 'webServerDamageHook')],
        'ServerLevel': [('void explode(', 'webExplosionHook')],
        'ChunkMap': [('lambda$scheduleUnload$0', 'activeUnloadHaveTime'), ('lambda$scheduleUnload$0', 'unloadSavesThisTick'),
                     ('lambda$scheduleUnload$0', 'featureTouchedChunks'), ('lambda$scheduleUnload$0', 'Web263ServerLoad.savesUnload'),
                     ('lambda$scheduleUnload$0', 'Method save:(Lnet/minecraft/world/level/chunk/ChunkAccess;)Z')],
        'NoiseBasedChunkGenerator': [('lambda$buildTerrain$0', 'anewarray'), ('lambda$buildTerrain$0', 'Long2ObjectOpenHashMap;)V')]}
target = 'net/minecraft/' + {'LivingEntity': 'world/entity/', 'ServerLevel': 'server/level/', 'ChunkMap': 'server/level/',
                            'NoiseBasedChunkGenerator': 'world/level/levelgen/'}[cls] + cls
tot = ok = 0
for e in idx:
    if target not in e['targets'] or e['config'] not in cfgs: continue
    if side == 'server' and e['side'] == 'client': continue
    for h in e['handlers']:
        name = h['handler'].split('(')[0]; ann = h['ann'].split('/')[-1].rstrip(';')
        merged = [m for m in methods if re.search(r'[ $]%s\(' % re.escape(name), m) or re.search(r'\$%s\(' % re.escape(name), m)]
        calls = []
        for m in merged:
            mn = re.search(r'([\w$]+)\(', m).group(1)
            for t, body in methods.items():
                if t != m and any(mn in l for l in body if 'invoke' in l): calls.append(re.search(r'([\w$<>]+)\(', t).group(1))
        tot += 1
        good = bool(merged) and (bool(calls) or ann in ('Overwrite',))
        ok += good
        print('%-4s %-26s %-38s %-16s %s -> called from %s' % ('ok' if good else 'MISS', e['mod'][:26], name[:38], ann, (merged[0][:70] if merged else '-'), sorted(set(calls))[:4]))
print('handlers applied: %d / %d' % (ok, tot))
for meth, mk in MARK.get(cls, []):
    hits = [t for t, body in methods.items() if meth in t and any(mk in l for l in body)]
    print('port code %-45s in %-28s: %s' % (mk, meth, 'present' if hits else 'ABSENT'))
