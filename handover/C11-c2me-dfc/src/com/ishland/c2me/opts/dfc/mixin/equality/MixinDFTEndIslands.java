package com.ishland.c2me.opts.dfc.mixin.equality;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc equality.MixinDFTEndIslands. 26.2 target:
// DensityFunctions$EndIslandDensityFunction (held the SimplexNoise). 26.3: EndIslandFunction is a field-less definition;
// the noise is built in compileSampler and held by EndIslandFunction$Sampler. Same comparison as 26.2 over islandNoise
// (SimplexNoise value equality: C9).
import java.util.Objects;
import net.minecraft.world.level.levelgen.synth.SimplexNoise;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(targets = "net/minecraft/world/level/levelgen/densityfunction/generator/EndIslandFunction$Sampler")
public abstract class MixinDFTEndIslands {
   @Shadow
   @Final
   private SimplexNoise islandNoise;

   /**
    * @author ishland (C2ME), C11 26.3 port
    * @reason value equality over the island noise
    */
   @Overwrite
   public boolean equals(Object object) {
      if (this == object) {
         return true;
      } else if (object != null && this.getClass() == object.getClass()) {
         MixinDFTEndIslands that = (MixinDFTEndIslands) object;
         return Objects.equals(this.islandNoise, that.islandNoise);
      } else {
         return false;
      }
   }

   /**
    * @author ishland (C2ME), C11 26.3 port
    * @reason value equality over the island noise
    */
   @Overwrite
   public int hashCode() {
      return Objects.hashCode(this.islandNoise);
   }
}
