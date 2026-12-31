package com.ishland.c2me.opts.worldgen.vanilla.mixin.aquifer;

// W port (26.2 -> 26.3) of C2ME opts-worldgen-vanilla aquifer.MixinAquiferSamplerImpl.
// 26.2: C2ME overwrote Aquifer$NoiseBasedAquifer.computeSubstance and friends. Its pieces were: (1) the aquifer grid
// locations seeded without allocating a RandomSource per cell (RandomUtils.derive re-seeds one reused random in place),
// (2) a sorting network for the 4 nearest grid points, (3) a memoised barrier-noise value and (4) inlined pressure maths.
// 26.3 + Webcraft: computeSubstance(int, int, int, double) already memoises the barrier noise (barrierNoiseValue),
// inlines the pressure maths and, for whole strips, gets the 4 nearest points from Webcraft's SIMD Voronoi pass
// (web263PrepareStripVoronoi); the scalar fallback keeps the vanilla insertion. What 26.3 still does per new grid cell,
// in both computeSubstance and web263PrepareStripVoronoi, is `positionalRandomFactory.at(gx, gy, gz)` followed by
// nextInt(10), nextInt(9), nextInt(10), allocating a XoroshiroRandomSource + Xoroshiro128PlusPlus (or a
// LegacyRandomSource) for every cell. This port applies C2ME's piece (1) there, with C2ME's own RandomUtils: one random
// per aquifer, re-seeded in place by RandomUtils.derive (seedLo = Mth.getSeed(x, y, z) ^ factory.seedLo,
// seedHi = factory.seedHi; legacy: setSeed(Mth.getSeed ^ seed)), which is exactly what at() constructs, so every grid
// location is the same. (2)-(4) are already covered by 26.3/Webcraft's own code and are not duplicated.
// Note: like C2ME, derive does not re-apply Xoroshiro128PlusPlus's all-zero-seed substitution; that state needs
// seedHi == 0 for the world, so the zero case falls back to at() here to stay exact.
import com.ishland.c2me.base.mixin.access.IXoroshiro128PlusPlusRandomDeriver;
import com.ishland.c2me.opts.worldgen.general.common.random_instances.RandomUtils;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.PositionalRandomFactory;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "net.minecraft.world.level.levelgen.Aquifer$NoiseBasedAquifer")
public abstract class MixinAquiferSamplerImpl {
   @Unique
   private RandomSource c2me$random;
   @Unique
   private boolean c2me$unavailable;

   @Redirect(
      method = {"computeSubstance(IIID)Lnet/minecraft/world/level/block/state/BlockState;", "web263PrepareStripVoronoi"},
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/levelgen/PositionalRandomFactory;at(III)Lnet/minecraft/util/RandomSource;")
   )
   private RandomSource c2me$deriveInPlace(PositionalRandomFactory factory, int x, int y, int z) {
      if (this.c2me$unavailable) return factory.at(x, y, z);
      try {
         if (factory instanceof XoroshiroRandomSource.XoroshiroPositionalRandomFactory) {
            IXoroshiro128PlusPlusRandomDeriver d = (IXoroshiro128PlusPlusRandomDeriver)factory;
            if (((Mth.getSeed(x, y, z) ^ d.getSeedLo()) | d.getSeedHi()) == 0L) return factory.at(x, y, z);
         } else if (!(factory instanceof LegacyRandomSource.LegacyPositionalRandomFactory)) {
            return factory.at(x, y, z);
         }
         RandomSource random = this.c2me$random;
         if (random == null) this.c2me$random = random = RandomUtils.getRandom(factory);
         RandomUtils.derive(factory, random, x, y, z);
         return random;
      } catch (ClassCastException e) {
         // C2ME's c2me-base random accessors were not applied: keep the vanilla allocation for this aquifer
         this.c2me$unavailable = true;
         return factory.at(x, y, z);
      }
   }
}
