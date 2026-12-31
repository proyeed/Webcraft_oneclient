package org.codeberg.zenxarch.fastnoise.mixin.perf.ore;

// W port (26.2 -> 26.3) of zfastnoise "perf.ore: replace ore vein sampler impl with allocation free version".
// 26.2: OreVeinifier.create built a BlockStateFiller that called randomDeriver.at(x, y, z) per candidate block,
// allocating a XoroshiroRandomSource + Xoroshiro128PlusPlus each time; zfastnoise replaced it with OreVeinSamplerImpl,
// which seeds a reusable 128-bit state in place (AllocFreeRandom.splitXoroshiro) and steps it with nextFloatXoroshiro.
// 26.3: OreVeinifier is gone; ore veins are the OreVeinRule material rule, and Webcraft's MaterialSystem evaluates it
// with MaterialSystem$CompiledOreVeinRule.tryApply, which still does `RandomSource rng = oreRandom.at(x, y, z)` and
// then up to three rng.nextFloat(). This port applies zfastnoise's allocation-free random to that evaluator:
// at() seeds this evaluator's reusable XoroshiroSeed instead of allocating, and each nextFloat() steps it.
// The arithmetic is Xoroshiro128PlusPlus/XoroshiroRandomSource.nextFloat bit for bit (Mth.getSeed ^ seedLo, the same
// zero-seed fallback, nextLong >>> 40 * 2^-24), so every ore/filler choice is unchanged. Non-Xoroshiro factories
// (legacy random worlds) and SharedConstants.DEBUG_ORE_VEINS keep the vanilla path, as in zfastnoise.
import net.minecraft.SharedConstants;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.PositionalRandomFactory;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import org.codeberg.zenxarch.fastnoise.util.AllocFreeRandom;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(targets = "net.minecraft.world.level.levelgen.material.MaterialSystem$CompiledOreVeinRule")
public abstract class OreVeinSamplerMixin {
   @Unique
   private final AllocFreeRandom.XoroshiroSeed zenxarch$seed = new AllocFreeRandom.XoroshiroSeed();

   @Redirect(
      method = "tryApply(III)Lnet/minecraft/world/level/block/state/BlockState;",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/levelgen/PositionalRandomFactory;at(III)Lnet/minecraft/util/RandomSource;")
   )
   private RandomSource zenxarch$at(PositionalRandomFactory factory, int x, int y, int z) {
      if (!SharedConstants.DEBUG_ORE_VEINS && factory instanceof XoroshiroRandomSource.XoroshiroPositionalRandomFactory xoroshiro) {
         AllocFreeRandom.splitXoroshiro(xoroshiro.seedLo, xoroshiro.seedHi, x, y, z, this.zenxarch$seed);
         return null; // the seed lives in zenxarch$seed; every use of this value is the nextFloat() redirected below
      }
      return factory.at(x, y, z);
   }

   @Redirect(
      method = "tryApply(III)Lnet/minecraft/world/level/block/state/BlockState;",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/util/RandomSource;nextFloat()F")
   )
   private float zenxarch$nextFloat(RandomSource random) {
      return random != null ? random.nextFloat() : AllocFreeRandom.nextFloatXoroshiro(this.zenxarch$seed);
   }
}
