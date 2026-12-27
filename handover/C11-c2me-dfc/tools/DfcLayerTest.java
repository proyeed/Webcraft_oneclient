import com.ishland.c2me.opts.dfc.common.gen.DelegatingBlendingCachingAwareVisitor;
import it.unimi.dsi.fastutil.objects.Reference2ReferenceOpenHashMap;
import java.lang.reflect.*;
import java.util.*;
import net.minecraft.core.Holder;
import net.minecraft.resources.Identifier;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import net.minecraft.world.level.levelgen.densityfunction.*;
import net.minecraft.world.level.levelgen.synth.Noise;
import net.minecraft.world.level.levelgen.synth.NormalNoise;

/**
 * C11 offline density-equality test (desktop JVM, Webcraft's 26.3 classes: port classes first, then Mojang's).
 * Builds overworld-shaped density trees from 26.3 DensityFunctions (noises, shifts, caches, interpolation, gradients,
 * end islands, clamps, selects), compiles them with 26.3's own DensityFunctionCompiler, and compares, bit for bit
 * (Float.floatToRawIntBits; NaN counted apart), 26.3's own path against C11's ported layer:
 *  A. per-chunk bound set: RandomState$2-style set (compiler.getSampler(f).bind(ctx), as RandomState.samplersWithContext)
 *     vs DelegatingBlendingCachingAwareVisitor around it: sampleValue and whole-chunk sampleVolume, chunk contexts with
 *     caches (NoiseChunk's builder) ; final-final mapping (same instance, and a value-equal copy) ; closed guard.
 *  B. InterpolatedFunction$Sampler.sampleValue (26.3) vs DelegatingBlendingCachingAwareVisitor.c2me$interpolatedValue
 *     (the C2ME cell state MixinChunkNoiseSamplerDensityInterpolator installs), random walks with repeats, cached and
 *     uncached contexts.
 *  C. cache inputs on an uncached context: 26.3 (input.sampleValue / input.sampleVolume every call) vs
 *     c2me$cacheOnceValue / c2me$cacheOnceVolume (MixinChunkNoiseSamplerCacheOnce).
 */
public class DfcLayerTest {
   static long checks, mismatches, nans;
   static java.io.PrintStream OUT = System.out; // Bootstrap redirects System.out to the (NOP) logger

   static void eq(String what, float a, float b) {
      checks++;
      if (Float.isNaN(a) && Float.isNaN(b)) { nans++; return; }
      if (Float.floatToRawIntBits(a) != Float.floatToRawIntBits(b)) {
         if (mismatches++ < 20) OUT.println("MISMATCH " + what + ": 26.3 " + a + " c11 " + b);
      }
   }

   static Holder<NormalNoise> noise(int baseOctave, int octaves) {
      return Holder.direct(NormalNoise.builder().setBaseOctave(baseOctave).setOctaveCount(octaves).build());
   }

   static DensityFunctionCompiler compiler(long seed) {
      return new DensityFunctionCompiler(new DensityFunction.CompileContext() {
         public Noise createNoiseSampler(Holder<NormalNoise> parameters) {
            return parameters.value().create(new XoroshiroRandomSource(seed, parameters.value().hashCode()));
         }
         public RandomSource createRandom(Identifier id) { return new XoroshiroRandomSource(seed, id.hashCode()); }
         public RandomSource createEndIslandRandom() { return new LegacyRandomSource(seed); }
      });
   }

   static SamplerContext chunkContext() {
      return SamplerContext.builder().useBufferArena(new DensityBufferPool(20)).enableCaches().build();
   }

   public static void main(String[] args) throws Exception {
      OUT = System.out;
      net.minecraft.SharedConstants.tryDetectVersion();
      net.minecraft.server.Bootstrap.bootStrap();
      Holder<NormalNoise> nA = noise(-7, 4), nB = noise(-5, 3), nC = noise(-8, 2), nS = noise(-3, 4);
      DensityFunction shiftX = DensityFunctions.cache(DensityFunctions.shiftA(nS));
      DensityFunction shiftZ = DensityFunctions.cache(DensityFunctions.shiftB(nS));
      DensityFunction continents = DensityFunctions.cache(DensityFunctions.shiftedNoise2d(shiftX, shiftZ, 0.25, nA));
      DensityFunction erosion = DensityFunctions.cache(DensityFunctions.shiftedNoise2d(shiftX, shiftZ, 0.25, nB));
      DensityFunction grad = DensityFunctions.yClampedGradient(-64, 320, 1.5F, -1.5F);
      DensityFunction depth = DensityFunctions.cache(DensityFunctions.add(grad, DensityFunctions.mul(continents, DensityFunctions.constant(0.6F))));
      DensityFunction caves = DensityFunctions.cache(DensityFunctions.noise(nC, 1.0, 1.5));
      DensityFunction sloped = DensityFunctions.add(DensityFunctions.mul(depth, DensityFunctions.constant(4.0F)), DensityFunctions.mul(erosion, caves).square());
      DensityFunction interp = DensityFunctions.interpolated(DensityFunctions.clamp(sloped, -64.0F, 64.0F), 4, 8);
      DensityFunction finalDensity = DensityFunctions.min(
         DensityFunctions.add(DensityFunctions.mul(interp, DensityFunctions.constant(0.64F)).squeeze(), DensityFunctions.endOuterIslands().mul(0.1F)),
         DensityFunctions.max(caves, DensityFunctions.constant(-0.2F))
      );
      DensityFunction interpSmall = DensityFunctions.interpolated(DensityFunctions.add(caves, erosion), 4, 4);
      List<DensityFunction> functions = List.of(finalDensity, depth, continents, erosion, interp, interpSmall, caves, sloped);

      Random rnd = new Random(1234);
      long[] seeds = {-896190203255285755L, 0L, 20261227L};
      int chunkCount = 0;
      for (long seed : seeds) {
         DensityFunctionCompiler comp = compiler(seed);
         for (int ch = 0; ch < 4; ch++) {
            int cx = (rnd.nextInt(4000) - 2000) * 16, cz = (rnd.nextInt(4000) - 2000) * 16;
            chunkCount++;
            DensityVolume vol = new DensityVolume(16, 384, 16, cx, -64, cz);
            // ---- A: bound set ----
            SamplerContext ctxV = chunkContext(), ctxC = chunkContext();
            DensitySamplerSet vanilla = f -> comp.getSampler(f).bind(ctxV);
            DensitySamplerSet vanillaForC = f -> comp.getSampler(f).bind(ctxC);
            DelegatingBlendingCachingAwareVisitor c11 = new DelegatingBlendingCachingAwareVisitor(vanillaForC, new Reference2ReferenceOpenHashMap<>(), false);
            c11.c2me$bindFinalFinalDensity(finalDensity, finalDensity);
            for (DensityFunction f : functions) {
               try (ScopedDensityBuffer a = vanilla.get(f).sampleVolume(vol); ScopedDensityBuffer b = c11.get(f).sampleVolume(vol)) {
                  for (int i = 0; i < vol.size(); i++) eq("A volume", a.get(i), b.get(i));
               }
               for (int k = 0; k < 300; k++) {
                  int x = cx + rnd.nextInt(16), y = -64 + rnd.nextInt(384), z = cz + rnd.nextInt(16);
                  eq("A value", vanilla.sampleValue(f, x, y, z), c11.sampleValue(f, x, y, z));
               }
            }
            if (c11.get(finalDensity) != c11.get(finalDensity)) throw new AssertionError("one Bound per function per chunk");
            // final-final density given as another (value-equal) instance: requests for finalDensity resolve to it
            SamplerContext ctxF = chunkContext();
            DensityFunction fff = DensityFunctions.min(
               DensityFunctions.add(DensityFunctions.mul(interp, DensityFunctions.constant(0.64F)).squeeze(), DensityFunctions.endOuterIslands().mul(0.1F)),
               DensityFunctions.max(caves, DensityFunctions.constant(-0.2F)));
            DelegatingBlendingCachingAwareVisitor c11f = new DelegatingBlendingCachingAwareVisitor(f -> comp.getSampler(f).bind(ctxF), new Reference2ReferenceOpenHashMap<>(), false);
            c11f.c2me$bindFinalFinalDensity(finalDensity, fff);
            if (c11f.c2me$visitIfAbsent(finalDensity) != fff) throw new AssertionError("final-final mapping");
            for (int k = 0; k < 500; k++) {
               int x = cx + rnd.nextInt(16), y = -64 + rnd.nextInt(384), z = cz + rnd.nextInt(16);
               eq("A final-final", vanilla.sampleValue(finalDensity, x, y, z), c11f.sampleValue(finalDensity, x, y, z));
            }
            c11.c2me$close();
            c11.get(finalDensity); // already bound: still served
            boolean threw = false;
            try { c11.get(DensityFunctions.constant(3.0F)); } catch (IllegalStateException e) { threw = true; }
            if (!threw) throw new AssertionError("closed guard");
            // ---- B: interpolated sampleValue ----
            for (DensityFunction f : List.of(interp, interpSmall)) {
               DensitySampler s = comp.getSampler(f);
               Method mIn = s.getClass().getDeclaredMethod("input"), mXz = s.getClass().getDeclaredMethod("cellSizeXz"), mY = s.getClass().getDeclaredMethod("cellSizeY");
               mIn.setAccessible(true); mXz.setAccessible(true); mY.setAccessible(true);
               DensitySampler input = (DensitySampler) mIn.invoke(s);
               int cxz = (Integer) mXz.invoke(s), cy = (Integer) mY.invoke(s);
               for (SamplerContext[] pair : new SamplerContext[][]{{chunkContext(), chunkContext()}, {SamplerContext.EMPTY_UNCACHED, SamplerContext.EMPTY_UNCACHED}}) {
                  // warm the cached context with the chunk volume, as doFill does, on both sides
                  if (pair[0] != SamplerContext.EMPTY_UNCACHED) {
                     try (ScopedDensityBuffer w = s.bind(pair[0]).sampleVolume(vol); ScopedDensityBuffer w2 = s.bind(pair[1]).sampleVolume(vol)) { }
                  }
                  int x = cx + rnd.nextInt(16), y = rnd.nextInt(300) - 64, z = cz + rnd.nextInt(16);
                  for (int k = 0; k < 3000; k++) {
                     if (rnd.nextInt(4) == 0) { x = cx + rnd.nextInt(16); y = rnd.nextInt(384) - 64; z = cz + rnd.nextInt(16); }
                     else { x += rnd.nextInt(3) - 1; y += rnd.nextInt(3) - 1; z += rnd.nextInt(3) - 1; }
                     float v = s.sampleValue(pair[0], x, y, z);
                     boolean corner = Math.floorMod(x, cxz) == 0 && Math.floorMod(y, cy) == 0 && Math.floorMod(z, cxz) == 0;
                     float c = corner ? input.sampleValue(pair[1], x, y, z)
                        : DelegatingBlendingCachingAwareVisitor.c2me$interpolatedValue(s, input, cxz, cy, pair[1], x, y, z);
                     eq("B interpolated", v, c);
                  }
               }
            }
            // ---- C: cache_once on an uncached context ----
            int id = 0;
            for (DensityFunction f : List.of(continents, erosion, caves, depth, sloped)) {
               DensitySampler input = comp.getSampler(f);
               int myId = 1000 + id++;
               int x = cx, y = 0, z = cz;
               for (int k = 0; k < 2000; k++) {
                  if (rnd.nextInt(3) != 0) { x = cx + rnd.nextInt(16); y = rnd.nextInt(384) - 64; z = cz + rnd.nextInt(16); }
                  eq("C value", input.sampleValue(SamplerContext.EMPTY_UNCACHED, x, y, z),
                     DelegatingBlendingCachingAwareVisitor.c2me$cacheOnceValue(SamplerContext.EMPTY_UNCACHED, myId, input, x, y, z));
               }
               DensityVolume small = new DensityVolume(4, 48, 4, cx, -64, cz, 4, 8, 4);
               for (int rep = 0; rep < 3; rep++) {
                  DensityBuffer a = DensityBuffer.createUnpooled(small.size()), b = DensityBuffer.createUnpooled(small.size());
                  input.sampleVolume(SamplerContext.EMPTY_UNCACHED, a, small);
                  DelegatingBlendingCachingAwareVisitor.c2me$cacheOnceVolume(SamplerContext.EMPTY_UNCACHED, myId, input, b, small);
                  for (int i = 0; i < small.size(); i++) eq("C volume", a.get(i), b.get(i));
               }
            }
         }
      }
      OUT.println("seeds " + seeds.length + ", chunks " + chunkCount + ", checks " + checks + ", NaN pairs " + nans + ", mismatches " + mismatches);
      OUT.println(mismatches == 0 ? "ALL EQUAL" : "DIFFERENT");
      System.exit(mismatches == 0 ? 0 : 1);
   }
}
