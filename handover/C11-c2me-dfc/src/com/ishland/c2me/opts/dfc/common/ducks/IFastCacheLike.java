package com.ishland.c2me.opts.dfc.common.ducks;

// C11 port (26.2 -> 26.3). 26.2: IFastCacheLike extended levelgen.DensityFunction and was implemented by NoiseChunk's
// per-chunk cache wrappers (Cache2D, CacheOnce, FlatCache, CacheAllInCell, NoiseInterpolator) and by Marker; C2ME's
// 26.2 compiler (McToAst) used it to look through a wrapper (getDelegate / withDelegate) and to read values the
// chunk had already cached (getCached). 26.3 has no per-chunk wrapper objects: a cache is a CacheFunction definition,
// deduplicated by DensityFunctionCompiler into a PreparedCache that compiles to a CachingDensitySampler, and the values
// live in the chunk's SamplerContext cache cells; interpolation is InterpolatedFunction$Sampler. The duck is
// implemented by those 26.3 classes. Delegates are typed Object because a 26.3 wrapper may hold a definition
// (CacheFunction: DensityFunction) or a sampler (CachingDensitySampler, InterpolatedFunction$Sampler: DensitySampler).
// The 26.2 write methods (c2me$cache) are gone: every 26.3 cache fills itself (SamplerContext.sample*Cached).
// A read miss is Float.NaN, the same value 26.3's CacheCell uses for "no value".
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;

public interface IFastCacheLike {
   long CACHE_MISS_NAN_BITS = 9222769054270909007L;

   /** The value this cache already holds for the block, or Float.NaN when it holds none (nothing is computed). */
   default float c2me$getCached(int x, int y, int z) {
      return Float.NaN;
   }

   /** Copies the values this cache already holds for the whole volume into res; false when it does not hold them. */
   default boolean c2me$getCached(DensityBuffer res, DensityVolume volume) {
      return false;
   }

   boolean c2me$isActualCache();

   String c2me$describeCacheLike();

   Object c2me$getDelegate();

   Object c2me$withDelegate(Object delegate);
}
