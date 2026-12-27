package com.ishland.c2me.opts.dfc.common.gen;

// C11 port (26.2 -> 26.3) of C2ME's per-chunk DFC layer.
//
// 26.2: NoiseChunk copied the whole noise router per chunk (NoiseRouter.mapAll / DensityFunction.mapAll with a
// Visitor). MixinChunkNoiseSampler wrapped that visitor in this class so that (a) every equal compiled entry became ONE
// per-chunk instance (backingCache, C2ME's "dedupe per-chunk wrappers"), (b) compiled code could ask whether the chunk
// blends (c2me$isBlendingEnabled), and (c) the router's finalDensity + beardifier was replaced by the final-final
// density C2ME compiled once in RandomState (wrapFinalFinalDensity0..3).
//
// 26.3: there is no per-chunk copy. A DensityFunction is compiled once per RandomState (DensityFunctionCompiler) and a
// chunk binds it to its SamplerContext through the DensitySamplerSet that RandomState.samplersWithContext returns; every
// get() of that set looks the sampler up again and allocates a new Bound. This class is now that per-chunk set,
// installed by MixinChunkNoiseSampler around NoiseChunk's samplersWithContext call. It does the same three jobs in
// 26.3 terms:
//   (a) one Bound per function per chunk (identity map, as C2ME's Reference2ReferenceOpenHashMap),
//   (b) c2me$isBlendingEnabled = the chunk's SamplerContext carries Blender.CONTEXT_KEY,
//   (c) a request for the router's finalDensity is answered with the router's c2me$getFinalFinalDensity() (C9's
//       MixinNoiseRouter: in 26.3 that is the finalDensity itself, which already holds the beardifier term, unless a
//       C2ME caller set another one), so the compiled final-final density is reused instead of a second binding.
// It also carries MixinChunkNoiseSampler's interpolation-loop guard: once the chunk is closed (its buffer pool is back
// in RandomState and may serve another chunk) no new binding may be created.
//
// The static helpers hold the per-cell / per-position state of C2ME's 26.2 NoiseInterpolator and CacheOnce wrappers
// (MixinChunkNoiseSamplerDensityInterpolator, MixinChunkNoiseSamplerCacheOnce call them). They are here, in a plain
// C2ME class, because a source port cannot add a class and a mixin may not have non-private static methods; plain
// methods can also be checked offline against 26.3 (tools\DfcLayerTest.java).
import com.ishland.c2me.opts.dfc.common.ducks.IBlendingAwareVisitor;
import com.ishland.c2me.opts.dfc.common.ducks.ICompiledCachingAwareVisitor;
import it.unimi.dsi.fastutil.objects.Reference2ReferenceOpenHashMap;
import java.util.Arrays;
import java.util.IdentityHashMap;
import java.util.Objects;
import net.minecraft.util.Mth;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensitySamplerSet;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;

public class DelegatingBlendingCachingAwareVisitor implements DensitySamplerSet, IBlendingAwareVisitor, ICompiledCachingAwareVisitor {
   private final DensitySamplerSet delegate;
   private final Reference2ReferenceOpenHashMap<DensityFunction, DensitySampler.Bound> backingCache;
   private final boolean blendingEnabled;
   private DensityFunction finalDensity;
   private DensityFunction finalFinalDensity;
   private boolean closed;

   public DelegatingBlendingCachingAwareVisitor(DensitySamplerSet delegate, Reference2ReferenceOpenHashMap<DensityFunction, DensitySampler.Bound> backingCache, boolean blendingEnabled) {
      this.delegate = Objects.requireNonNull(delegate);
      this.backingCache = Objects.requireNonNull(backingCache);
      this.blendingEnabled = blendingEnabled;
   }

   /** wrapFinalFinalDensity: requests for {@code finalDensity} resolve to {@code finalFinalDensity} when it is set. */
   public void c2me$bindFinalFinalDensity(DensityFunction finalDensity, DensityFunction finalFinalDensity) {
      this.finalDensity = finalDensity;
      this.finalFinalDensity = finalFinalDensity;
   }

   /** protectInterpolationLoop: called from NoiseChunk.close(). */
   public void c2me$close() {
      this.closed = true;
   }

   @Override
   public boolean c2me$isBlendingEnabled() {
      return this.blendingEnabled;
   }

   @Override
   public DensityFunction c2me$visitIfAbsent(DensityFunction function) {
      DensityFunction fff = this.finalFinalDensity;
      return fff != null && function == this.finalDensity ? fff : function;
   }

   @Override
   public DensitySampler.Bound get(DensityFunction function) {
      DensityFunction key = this.c2me$visitIfAbsent(function);
      DensitySampler.Bound bound = this.backingCache.get(key);
      if (bound == null) {
         if (this.closed) {
            throw new IllegalStateException("Cannot create more wrapping after the noise chunk was closed");
         }
         bound = this.delegate.get(key);
         this.backingCache.put(key, bound);
      }
      return bound;
   }

   @Override
   public float sampleValue(DensityFunction function, int blockX, int blockY, int blockZ) {
      return this.get(function).sampleValue(blockX, blockY, blockZ);
   }

   // ---- C2ME NoiseInterpolator state (26.2 noise000..noise111 of the current cell), per thread and per sampler ----

   private static final ThreadLocal<IdentityHashMap<Object, Object[]>> CELLS = ThreadLocal.withInitial(IdentityHashMap::new);

   /**
    * InterpolatedFunction$Sampler.sampleValue for a block that is not a cell corner. 26.3 samples the input over the
    * cell's 2x2x2 corner volume and lerps; C2ME keeps the corners of the last cell it sampled (per sampler, per thread,
    * per SamplerContext) and lerps from them while later blocks fall in the same cell. Same corner values (same
    * sampleVolume call), same Mth.lerp3 arguments as 26.3.
    */
   public static float c2me$interpolatedValue(Object self, DensitySampler input, int cellSizeXz, int cellSizeY, SamplerContext context, int blockX, int blockY, int blockZ) {
      int xInCell = Math.floorMod(blockX, cellSizeXz);
      int yInCell = Math.floorMod(blockY, cellSizeY);
      int zInCell = Math.floorMod(blockZ, cellSizeXz);
      int ox = blockX - xInCell, oy = blockY - yInCell, oz = blockZ - zInCell;
      IdentityHashMap<Object, Object[]> cells = CELLS.get();
      Object[] state = cells.get(self);
      if (state == null) {
         state = new Object[]{null, new int[3], new float[8]};
         cells.put(self, state);
      }
      int[] origin = (int[]) state[1];
      float[] c = (float[]) state[2];
      if (state[0] != context || origin[0] != ox || origin[1] != oy || origin[2] != oz) {
         DensityVolume volume = new DensityVolume(2, 2, 2, ox, oy, oz, cellSizeXz, cellSizeY, cellSizeXz);
         float v000, v100, v010, v110, v001, v101, v011, v111;
         try (ScopedDensityBuffer buffer = context.acquireBuffer(volume)) {
            input.sampleVolume(context, buffer, volume);
            v000 = buffer.get(volume.indexUnchecked(0, 0, 0));
            v100 = buffer.get(volume.indexUnchecked(1, 0, 0));
            v010 = buffer.get(volume.indexUnchecked(0, 1, 0));
            v110 = buffer.get(volume.indexUnchecked(1, 1, 0));
            v001 = buffer.get(volume.indexUnchecked(0, 0, 1));
            v101 = buffer.get(volume.indexUnchecked(1, 0, 1));
            v011 = buffer.get(volume.indexUnchecked(0, 1, 1));
            v111 = buffer.get(volume.indexUnchecked(1, 1, 1));
         }
         c[0] = v000; c[1] = v100; c[2] = v010; c[3] = v110; c[4] = v001; c[5] = v101; c[6] = v011; c[7] = v111;
         origin[0] = ox; origin[1] = oy; origin[2] = oz;
         state[0] = context;
      }
      return Mth.lerp3((float) xInCell / cellSizeXz, (float) yInCell / cellSizeY, (float) zInCell / cellSizeXz, c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7]);
   }

   // ---- C2ME CacheOnce state (26.2 c2me$lastX/Y/Z/Value and c2me$lastXa/../Valuea), for contexts without caches ----

   // shortcut: volumes above this many values are not remembered (an uncached context rarely fills one); raise it if a
   // profile shows big uncached volume fills repeating.
   private static final int ONCE_MAX_VOLUME = 65536;
   private static final ThreadLocal<Object[]> ONCE = ThreadLocal.withInitial(() -> new Object[]{null, new long[0], new float[0], new boolean[0], new DensityVolume[0], new float[0][]});

   private static Object[] c2me$onceState(SamplerContext context, int cacheId) {
      Object[] s = ONCE.get();
      if (s[0] != context) {
         s[0] = context;
         Arrays.fill((boolean[]) s[3], false);
         Arrays.fill((DensityVolume[]) s[4], null);
         Arrays.fill((float[][]) s[5], null);
      }
      if (((long[]) s[1]).length <= cacheId) {
         int n = cacheId + 16;
         s[1] = Arrays.copyOf((long[]) s[1], n);
         s[2] = Arrays.copyOf((float[]) s[2], n);
         s[3] = Arrays.copyOf((boolean[]) s[3], n);
         s[4] = Arrays.copyOf((DensityVolume[]) s[4], n);
         s[5] = Arrays.copyOf((float[][]) s[5], n);
      }
      return s;
   }

   /** SamplerContext.sampleValueCached when the context has no cache cells (26.3 then recomputes every time). */
   public static float c2me$cacheOnceValue(SamplerContext context, int cacheId, DensitySampler input, int blockX, int blockY, int blockZ) {
      Object[] s = c2me$onceState(context, cacheId);
      long key = net.minecraft.core.BlockPos.asLong(blockX, blockY, blockZ);
      long[] keys = (long[]) s[1];
      float[] values = (float[]) s[2];
      boolean[] has = (boolean[]) s[3];
      if (has[cacheId] && keys[cacheId] == key) {
         return values[cacheId];
      }
      // C2ME 26.2 also looked the block up in the last filled array; that value comes from sampleVolume, 26.3 here
      // returns input.sampleValue, so only values from the same sampleValue path are reused.
      float value = input.sampleValue(context, blockX, blockY, blockZ);
      if (!Float.isNaN(value)) {
         keys[cacheId] = key;
         values[cacheId] = value;
         has[cacheId] = true;
      }
      return value;
   }

   /** SamplerContext.sampleVolumeCached when the context has no cache cells. */
   public static void c2me$cacheOnceVolume(SamplerContext context, int cacheId, DensitySampler input, DensityBuffer outputBuffer, DensityVolume volume) {
      Object[] s = c2me$onceState(context, cacheId);
      DensityVolume[] vols = (DensityVolume[]) s[4];
      float[][] saved = (float[][]) s[5];
      int n = volume.size();
      if (volume.equals(vols[cacheId])) {
         float[] values = saved[cacheId];
         for (int i = 0; i < n; i++) {
            outputBuffer.set(i, values[i]);
         }
         return;
      }
      input.sampleVolume(context, outputBuffer, volume);
      if (n <= ONCE_MAX_VOLUME) {
         float[] values = saved[cacheId];
         if (values == null || values.length < n) {
            values = new float[n];
         }
         for (int i = 0; i < n; i++) {
            values[i] = outputBuffer.get(i);
         }
         saved[cacheId] = values;
         vols[cacheId] = volume;
      } else {
         vols[cacheId] = null;
      }
   }
}
