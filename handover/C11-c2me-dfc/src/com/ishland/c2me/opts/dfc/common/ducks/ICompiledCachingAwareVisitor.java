package com.ishland.c2me.opts.dfc.common.ducks;

// C11 port (26.2 -> 26.3). 26.2: a DensityFunction.Visitor that, during NoiseChunk's per-chunk mapAll, returned one
// shared per-chunk instance for every equal compiled entry (c2me$visitIfAbsent over C2ME's CompiledEntry). 26.3 has no
// per-chunk mapAll: a function is compiled once per RandomState (DensityFunctionCompiler) and bound per chunk
// (RandomState.samplersWithContext). The duck now names the function a visitor really resolves for a requested one,
// once per scope: per chunk in DelegatingBlendingCachingAwareVisitor (C2ME's final-final density substitution),
// per compiler in DensityFunctionCompiler$1 (26.3's cache dedupe). CompiledEntry / ArgumentVisitor are 26.2-only.
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;

public interface ICompiledCachingAwareVisitor {
   DensityFunction c2me$visitIfAbsent(DensityFunction function);
}
