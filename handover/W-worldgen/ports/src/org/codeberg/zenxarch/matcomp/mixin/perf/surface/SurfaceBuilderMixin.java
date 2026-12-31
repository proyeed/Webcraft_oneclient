package org.codeberg.zenxarch.matcomp.mixin.perf.surface;

// W port (26.2 -> 26.3) of zmatcomp perf.surface.SurfaceBuilderMixin (one of the 15 zmatcomp mixins that 26.2's
// loader never reached, because the first mixin of zmatcomp.mixins.json already had no target in 26.3).
// 26.2: SurfaceSystem.getSurfaceDepth(x, z) = (int)(surfaceNoise.getValue(x, 0, z) * 2.75 + 3 + noiseRandom.at(x, 0, z)
// .nextDouble() * 0.25), allocating a RandomSource per column; zmatcomp computed the first nextDouble of that random
// straight from the factory seeds (AllocFreeRandom) without allocating.
// 26.3: SurfaceSystem is MaterialSystem; getSurfaceDepth is the same formula with the float Noise surfaceNoise.
// This port keeps 26.3's formula and computes the first nextDouble() of noiseRandom.at(x, 0, z) in place:
//  - Xoroshiro: lo = Mth.getSeed(x, 0, z) ^ seedLo, hi = seedHi (all-zero state replaced as Xoroshiro128PlusPlus does),
//    first nextLong = rotl(lo + hi, 17) + lo, nextDouble = (nextLong >>> 11) * 2^-53 (XoroshiroRandomSource.nextDouble);
//  - Legacy: LegacyRandomSource(Mth.getSeed(x, 0, z) ^ seed): scrambled seed, next(26) and next(27), combined * 2^-53
//    (BitRandomSource.nextDouble); any other factory uses at() as before.
// The arithmetic is the same as the classes it replaces (double 1.1102230246251565E-16 == 2^-53), so the depth is
// unchanged. Seed fields are read through zmatcomp's own class tweaker (zmatcomp.ct widens them).
import net.minecraft.util.Mth;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.PositionalRandomFactory;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import net.minecraft.world.level.levelgen.material.MaterialSystem;
import net.minecraft.world.level.levelgen.synth.Noise;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(MaterialSystem.class)
public abstract class SurfaceBuilderMixin {
   @Shadow
   @Final
   private Noise surfaceNoise;
   @Shadow
   @Final
   private PositionalRandomFactory noiseRandom;

   /** @author ZenXArch (zmatcomp), ported to 26.3 by Webcraft task W @reason allocation-free surface depth random */
   @Overwrite
   protected int getSurfaceDepth(final int blockX, final int blockZ) {
      double noiseValue = this.surfaceNoise.get(blockX, 0.0, blockZ);
      double next;
      if (this.noiseRandom instanceof XoroshiroRandomSource.XoroshiroPositionalRandomFactory xoro) {
         long lo = Mth.getSeed(blockX, 0, blockZ) ^ xoro.seedLo;
         long hi = xoro.seedHi;
         if ((lo | hi) == 0L) {
            lo = -7046029254386353131L;
            hi = 7640891576956012809L;
         }
         long first = Long.rotateLeft(lo + hi, 17) + lo;
         next = (double)(first >>> 11) * 1.1102230246251565E-16;
      } else if (this.noiseRandom instanceof LegacyRandomSource.LegacyPositionalRandomFactory legacy) {
         long s = (Mth.getSeed(blockX, 0, blockZ) ^ legacy.seed ^ 25214903917L) & 281474976710655L;
         s = s * 25214903917L + 11L & 281474976710655L;
         int upper = (int)(s >> 22);
         s = s * 25214903917L + 11L & 281474976710655L;
         int lower = (int)(s >> 21);
         next = (double)(((long)upper << 27) + lower) * 1.1102230246251565E-16;
      } else {
         next = this.noiseRandom.at(blockX, 0, blockZ).nextDouble();
      }
      return (int)(noiseValue * 2.75 + 3.0 + next * 0.25);
   }
}
