package net.minecraft.world.level.levelgen.densityfunction;

// C11 compile-only stub (never shipped) of the 26.3 members the C11 ports use; CacheCell is private in 26.3.
import net.minecraft.util.context.ContextKey;

public class SamplerContext {
   public static final SamplerContext EMPTY_UNCACHED = null;
   public CacheCell[] cacheCells;
   public <T> T getField(ContextKey<T> key) { throw new AssertionError(); }
   public ScopedDensityBuffer acquireBuffer(DensityVolume volume) { throw new AssertionError(); }
   public CacheCell getCacheCell(int cacheId) { throw new AssertionError(); }
   public void sampleVolumeCached(int cacheId, DensitySampler input, DensityBuffer outputBuffer, DensityVolume volume) { throw new AssertionError(); }
   public float sampleValueCached(int cacheId, DensitySampler input, int blockX, int blockY, int blockZ) { throw new AssertionError(); }

   public static class CacheCell {
      public DensityVolume volume;
      public ScopedDensityBuffer buffer;
      public long valueKey;
      public float value;
   }
}
