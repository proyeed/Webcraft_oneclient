"""Give every X-audit not-covered row of W2's mods (c2me, zmatcomp, zfastnoise, zfastsurface) a W2 status.
Writes logs\\audit-rows-status.tsv (mod, nested jar, class, kind, target, member, status, reason) and prints counts.
Usage: python rows_status.py"""
import json, collections, os
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers')
A = json.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\X-audit\AUDIT.json', encoding='utf-8'))
ported = {p.relative_to(H / 'ports' / 'classes').as_posix()[:-6] for p in (H / 'ports' / 'classes').rglob('*.class')}
W_PORTED = {'com/ishland/c2me/opts/allocs/mixin/surfacebuilder/MixinMaterialRulesSequenceMaterialRule'}

def status(r):
    c = r['class']; mod = r['mod']; base = c.split('$')[0]
    if c in ported:
        return 'ported (W2)', 'class replaced by the W2 source port (H\\ports\\src)'
    if base in ported:
        return 'superseded', 'nested class of a class the W2 port replaced; the 26.3 version no longer references it'
    if 'lithostitched' in c or 'tectonic' in c:
        return 'not applicable', 'integration with Lithostitched/Tectonic, neither is in JJ\'s pack; the mixin/class only loads with that mod'
    if mod == 'zmatcomp':
        return 'superseded', 'zmatcomp 26.2 compiler class not used by the 26.3 port (flattener/interpreter/ASM writer replace it; static conditions come from Webcraft\'s compileOptimizedCondition, vertical gradients from VerticalGradientPredicate)'
    if mod in ('zfastnoise', 'zfastsurface'):
        if c.endswith('FastNoiseBindings') or '/ocl/' in c:
            return 'not applicable', 'OpenCL / Lithostitched noise binding: loads only with zfastnoise-ocl/Lithostitched and a native OpenCL runtime'
        return 'superseded', 'helper class of the 26.2 mixin; the W/W2 mixin ports carry its logic for 26.3 and never load this class'
    # c2me
    if 'surfacebuilder/MixinMaterialRulesSequenceBlockStateRule' in c:
        return 'already in 26.3', 'conductor ruling: 26.3 SequenceRule already iterates a RuleEvaluator[]; no hook'
    if 'chunksystem/mixin/MixinChunkLevelManager' in c:
        return 'static false positive', '@MixinSquared handler on VMP\'s ticketpropagator MixinChunkLevelManager.tickTickets (present in vmp jar); resolved at runtime when VMP applies, require=0'
    if 'instrumentation/MixinServerChunkManager' in c:
        return 'static false positive', 'method list holds 26.2 alternatives; the first target, ServerChunkCache.getChunk(IILChunkStatus;Z), exists in v30 and calls MainThreadExecutor.managedBlock (javap)'
    if 'taskredir/MixinChunkRenderingDataPreparer' in c:
        return 'open (decision)', 'v30 SectionOcclusionGraph.scheduleFullUpdate runs the full update incrementally on the render thread (startFullUpdate/PendingFullUpdate), no CompletableFuture.runAsync to redirect; moving it onto C2ME\'s executor changes Webcraft\'s renderer design'
    if '/natives_math/' in c:
        return 'open (step 5 follow-up)', 'C2ME loads its x86_64/aarch64 native library through java.lang.foreign and disables this module when none loads (ModuleEntryPoint); the browser equivalent is a WASM build of the same kernels'
    if '/opts/dfc/' in c or '/base/mixin/access/' in c:
        return 'open (step 5 follow-up)', '26.2 DFC piece (AST/emitters/mixins on 26.2 DensityFunctions/NoiseChunk) or an accessor only it uses; the 26.3 DFC core (BytecodeGen + MixinNoiseConfig) replaces the hook, the remaining ops/volume fusion are the next parts'
    return 'open', 'not classified'

rows = [r for r in A['rows'] if r['mod'] in ('c2me', 'zmatcomp', 'zfastnoise', 'zfastsurface') and r['coverage'] == 'not covered']
cnt = collections.Counter(); per = collections.Counter()
with open(H / 'logs' / 'audit-rows-status.tsv', 'w', encoding='utf-8') as f:
    f.write('mod\tnested\tclass\tkind\ttarget\tmember\tstatus\treason\n')
    for r in rows:
        s, why = status(r)
        cnt[s] += 1; per[(r['mod'], s)] += 1
        f.write('\t'.join([r['mod'], r['nested'].split('/')[-1], r['class'], r['kind'], r['target'], r.get('member', ''), s, why]) + '\n')
print('rows', len(rows))
for k, n in cnt.most_common(): print(n, k)
for k, n in sorted(per.items()): print('  ', n, *k)

