package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinChunkNoiseSamplerFlatCache. 26.2 target: NoiseChunk$FlatCache, the
// per-chunk array of a function's values filled when the chunk was created; the mixin (IFastCacheLike, no injector)
// let C2ME's compiled code read values from that array (c2me$getCached) instead of computing them. 26.3: the per-chunk
// array of a cache's values is the cache cell of the chunk's SamplerContext (SamplerContext$CacheCell: the volume it
// was filled for and its buffer). The duck reads it as 26.3's sampleValueCached / sampleVolumeCached do
// (indexOfBlock -> buffer.get; equal volume -> copy), without computing anything. A cell's delegate is its buffer; a
// cell is refilled by SamplerContext.sampleVolumeCached, not by swapping a delegate, so withDelegate is refused.
import com.ishland.c2me.opts.dfc.common.ducks.IFastCacheLike;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(targets = "net/minecraft/world/level/levelgen/densityfunction/SamplerContext$CacheCell")
public abstract class MixinChunkNoiseSamplerFlatCache implements IFastCacheLike {
   @Shadow
   private DensityVolume volume;
   @Shadow
   private ScopedDensityBuffer buffer;

   @Override
   public float c2me$getCached(int x, int y, int z) {
      DensityVolume cv = this.volume;
      ScopedDensityBuffer cb = this.buffer;
      if (cv != null && cb != null) {
         int index = cv.indexOfBlock(x, y, z);
         if (index != -1) {
            return cb.get(index);
         }
      }
      return Float.NaN;
   }

   @Override
   public boolean c2me$getCached(DensityBuffer res, DensityVolume volume) {
      DensityVolume cv = this.volume;
      ScopedDensityBuffer cb = this.buffer;
      if (cv != null && cb != null && volume.equals(cv)) {
         res.copyFrom(cb);
         return true;
      }
      return false;
   }

   @Override
   public boolean c2me$isActualCache() {
      return true;
   }

   @Override
   public String c2me$describeCacheLike() {
      return "flat_cache";
   }

   @Override
   public Object c2me$getDelegate() {
      return this.buffer;
   }

   @Override
   public Object c2me$withDelegate(Object delegate) {
      throw new UnsupportedOperationException("A 26.3 cache cell is refilled by SamplerContext.sampleVolumeCached, not by a new delegate");
   }
}
