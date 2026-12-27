package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinChunkNoiseSamplerCellCache. 26.2 target: NoiseChunk$CacheAllInCell,
// the per-chunk wrapper holding the current cell's values; IFastCacheLike let C2ME's compiler look through it, and its
// wrapSample answered blocks of the current cell from those values. 26.3 target: CachingDensitySampler, the compiled
// form of every cache (cache_all_in_cell, cache_2d, cache_once and flat_cache are all CacheFunction in 26.3). Its
// values live in the SamplerContext's cache cell; reading a block from the cell's filled values is
// MixinChunkNoiseSamplerFlatCache (IFastCacheLike on SamplerContext$CacheCell), and 26.3's sampleValueCached already
// does that read after its last-value check (see HANDOVER.md, row CellCache).
// IFastCacheLike here: delegate = the cache's compiled input; withDelegate = the same cache id around another input.
import com.ishland.c2me.opts.dfc.common.ducks.IFastCacheLike;
import net.minecraft.world.level.levelgen.densityfunction.CachingDensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(CachingDensitySampler.class)
public abstract class MixinChunkNoiseSamplerCellCache implements IFastCacheLike {
   @Shadow
   @Final
   private int id;
   @Shadow
   @Final
   private DensitySampler input;

   @Override
   public boolean c2me$isActualCache() {
      return true;
   }

   @Override
   public String c2me$describeCacheLike() {
      return "cache_all_in_cell";
   }

   @Override
   public Object c2me$getDelegate() {
      return this.input;
   }

   @Override
   public Object c2me$withDelegate(Object delegate) {
      return new CachingDensitySampler(this.id, (DensitySampler) delegate);
   }
}
