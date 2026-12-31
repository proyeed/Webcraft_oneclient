"""FB3: count, per class, every handler of every mixin into it (FB1 index.json, the same config set the harness loads) and
whether the woven class reaches it from one of the target's own methods; then check that Webcraft's port code is still in
the woven bodies. usage: count.py <scenario>  (reads work/h-<scenario>/<Class>-client-out.class, writes .../count.txt)"""
import json, os, re, subprocess, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FW = os.path.join(D, '..', 'FB1-mojang-fallbacks', 'work')
CP = os.path.join(D, 'tools', 'pcls') + ';' + os.path.join(D, '..', 'INJ1-fabric-architectury', 'tools', 'mixin-classes-mf.jar')
idx = json.load(open(os.path.join(FW, 'index.json'))); configs = json.load(open(os.path.join(FW, 'configs.json')))
scen = sys.argv[1]; HD = os.path.join(D, 'work', 'h-' + scen)
PORT = {  # method -> substrings that only Webcraft's port body has
 'EntityRenderDispatcher': {'onResourceManagerReload(': ['WEB263_LAZY', 'web263DeferredManager', 'web263LoadRenderers'],
                            'web263LoadRenderers(': ['webDynamicEntityRenderersHook', 'web263LastContext', 'createEntityRenderers'],
                            'web263GetOrRefreshRenderer(': ['webDynamicEntityRenderersHook']},
 'SectionCompiler': {' compile(': ['ShaderBlockIds.active', 'web263Compile'],
                     'web263Compile(': ['ShaderBlockIds.bitsFor', 'web263SortTranslucent', 'BlockModelLighter.clearCache'],
                     'lambda$web263Compile$0(': ['addAnimatedSprite']},
 'ParticleGroup': {'ParticleGroup(net.minecraft.client.particle.ParticleEngine)': ['WEB263_LOW_MEM'],
                   ' add(': ['WEB263_MAX_PARTICLES', 'WEB263_RESERVOIR_START']},
 'ClientLevel': {'doAnimateTick(': ['LevelChunkSection.getBlockState', 'web263AmbientParticlesFromSection', 'isOutsideBuildHeight']},
}
T = {'EntityRenderDispatcher': 'net/minecraft/client/renderer/entity/EntityRenderDispatcher', 'SectionCompiler': 'net/minecraft/client/renderer/chunk/SectionCompiler',
     'ParticleGroup': 'net/minecraft/client/particle/ParticleGroup', 'ClientLevel': 'net/minecraft/client/multiplayer/ClientLevel'}
MERGED = re.compile(r'^(handler|redirect|modify|wrapOperation|wrapWithCondition|constant|localvar|wrapMethod|modifyExpressionValue|modifyReturnValue|mixinextras\$bridge)\$')
out = []
def p(*a): out.append(' '.join(str(x) for x in a))
def short(h, mod):  # Mixin drops a leading "<prefix>$" or "<modid>_" from handler names when it merges them
    return [h, h.split('$', 1)[-1], re.sub(r'^[a-z0-9]+_', '', h), re.sub('^' + re.escape(mod) + '_', '', h)]
for simple, t in T.items():
    f = os.path.join(HD, simple + '-client-out.class')
    if not os.path.exists(f): continue
    refs = {}
    for l in subprocess.run(['java', '-cp', CP, 'Refs', f], capture_output=True, text=True).stdout.splitlines():
        k, _, v = l.partition('\t'); refs[k] = v.split()
    roots = [k for k in refs if not MERGED.match(k)]  # the target's own methods (incl. WrapMethod's renamed originals)
    seen, stack = set(), list(roots)
    while stack:
        k = stack.pop()
        for c in refs.get(k, []):
            if c not in seen: seen.add(c); stack.append(c)
    txt = subprocess.run(['javap', '-c', '-p', f], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    blocks = re.split(r'\n(?=  \S)', txt)
    n = ok = 0
    p('==', simple, '(', scen, ')')
    for e in idx:
        if t not in e['targets'] or configs[e['config']]['env'] not in ('both', '*', 'client'): continue
        for h in e['handlers']:
            name = h['handler'].split('(')[0]; n += 1
            cands = [k for k in refs if MERGED.match(k) and not k.startswith('mixinextras$bridge') and any(re.search(r'\$' + re.escape(s) + r'(\(|\$)', k) for s in short(name, e['mod']))]
            reached = [k for k in cands if k in seen]
            callers = sorted({r.split('(')[0] for r in roots if any(c in refs[r] for c in cands) or any(b in refs[r] for b in refs if b.startswith('mixinextras$bridge') and any(c in refs[b] for c in cands))})
            applied = bool(reached); ok += applied
            req0 = "'require', 0" in h['raw'] or 'require=0' in h['raw']
            p('  ', 'APPLIED    ' if applied else ('MERGED-ONLY' if cands else 'NOT-MERGED '), e['mod'], e['mixin'].split('.')[-1] + '.' + name,
              '@' + h['ann'].split('/')[-1].rstrip(';'), 'method=' + ','.join(h['method'])[:70], '(require=0)' if req0 else '', '<-', ', '.join(callers)[:120])
    p('  handlers applied:', ok, '/', n)
    for mh, needles in PORT[simple].items():
        b = [x for x in blocks if mh in x.split('\n')[0]]
        if not b: p('  PORT CHECK', mh.strip(), 'METHOD MISSING'); continue
        miss = [nd for nd in needles if nd not in b[0]]
        p('  PORT CHECK', mh.strip(), 'ok' if not miss else 'MISSING ' + ','.join(miss), '(' + ', '.join(needles) + ')')
open(os.path.join(HD, 'count.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
