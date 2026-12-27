"""C12: build port entries {original, ported, length, name} (Webcraft source compatibility port format, as C9's
mkentries.py) from the C2ME 0.4.2-alpha.0.73 module jars and C12's compiled classes. One file per class in ports-c12."""
import base64, json, hashlib
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C12-c2me-natives')
OUT = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c12')
N = 'com/ishland/c2me/opts/natives_math/'
JOBS = [
 (N + 'mixin/MixinDoublePerlinNoiseSampler', 'C12-C2ME-natives-MixinDoublePerlinNoiseSampler', "C2ME opts-natives-math: native 26.3 float noise on NoiseStack.Perlin (NormalNoise.create's stack; 26.2 NormalNoise.getValue): profiled point get(DDD)F overwrite, native volume after Webcraft's SIMD hook declines"),
 (N + 'mixin/MixinInterpolatedNoiseSampler', 'C12-C2ME-natives-MixinInterpolatedNoiseSampler', "C2ME opts-natives-math: native 26.3 float smeared noise on NoiseStack.SmearedPerlin (BlendedNoise FbmSet stacks; 26.2 BlendedNoise.compute): native data at construction, point get(DDD)F overwrite, native volume after Webcraft's SIMD hook declines"),
 (N + 'mixin/MixinDFTypesEndIslands', 'C12-C2ME-natives-MixinDFTypesEndIslands', "C2ME opts-natives-math: native 26.3 end-island height on EndIslandFunction.Sampler.sampleValue (26.2 DensityFunctions.EndIslandDensityFunction.compute)"),
 (N + 'common/Bindings', 'C12-C2ME-natives-Bindings', "C2ME opts-natives-math: Bindings with the 26.3 downcalls (noise_stack_263_get, noise_stack_263_add_to_volume, end_islands_263_sample); existing members unchanged"),
 (N + 'common/BindingsTemplate', 'C12-C2ME-natives-BindingsTemplate', "C2ME opts-natives-math: BindingsTemplate = original class bytes plus the 26.3 downcall templates and data layouts (noise_stack_263, end_islands_263) merged in by C12 tools\\MergeTemplate"),
 (N + 'common/TrackingVH', 'C12-C2ME-natives-TrackingVH', "C2ME opts-natives-math: TrackingVH sample counter handle on 26.3 NoiseStack.Perlin.c2me$sampledCount (26.2 NormalNoise)"),
 ('com/ishland/c2me/base/mixin/access/ISimplexNoiseSampler', 'C12-C2ME-ISimplexNoiseSampler', "C2ME base: ISimplexNoiseSampler on 26.3 GradientNoise perms (byte[]) and offsetX/Y/Z (C12 version; supersedes C9-C2ME-ISimplexNoiseSampler)"),
]
OUT.mkdir(parents=True, exist_ok=True)
for cls, fid, name in JOBS:
    o = (H / 'orig' / (cls + '.class')).read_bytes(); p = (H / 'classes' / (cls + '.class')).read_bytes()
    e = [dict(original=base64.b64encode(o).decode(), ported=base64.b64encode(p).decode(), length=len(o), name=name)]
    f = OUT / (fid + '.json'); f.write_text(json.dumps(e), encoding='utf-8')
    print(fid, 'orig', len(o), hashlib.sha256(o).hexdigest()[:12], 'ported', len(p), hashlib.sha256(p).hexdigest()[:12], 'file', f.stat().st_size)
