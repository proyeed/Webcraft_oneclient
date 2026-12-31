package net.mehvahdjukaar.polytone.mixins;

import net.mehvahdjukaar.polytone.Polytone;
import net.minecraft.world.level.biome.Biome;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

// Task B4 port to 26.3: Biome.BIOME_INFO_NOISE is a levelgen.synth.Noise in 26.3 (26.2: PerlinSimplexNoise, a class
// 26.3 removed), read with get(x, z) as 26.3's own swamp modifier does. 26.3 grass colours are ARGB (the swamp
// modifier returns 0xFF4C763C / 0xFF6A7039, 26.2 returned the same RGB without alpha), so Polytone's colours and
// its defaults get the opaque alpha.
@Mixin(targets = "net/minecraft/world/level/biome/BiomeSpecialEffects$GrassColorModifier$3")
public class SwampColorMixin {
   @Inject(method = "modifyColor", at = @At("HEAD"), cancellable = true)
   public void poly$modifyColor(double d, double e, int i, CallbackInfoReturnable<Integer> cir) {
      Integer a = Polytone.COLORS.getSpecialSwampLight();
      Integer b = Polytone.COLORS.getSpecialSwampDark();
      if (a != null || b != null) {
         a = a == null ? 5011004 : a;
         b = b == null ? 6975545 : b;
         double f = Biome.BIOME_INFO_NOISE.get(d * 0.0225, e * 0.0225);
         cir.setReturnValue((f < -0.1 ? a : b) | 0xFF000000);
      }
   }
}
