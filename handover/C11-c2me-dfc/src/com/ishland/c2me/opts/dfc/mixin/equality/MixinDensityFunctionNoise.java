package com.ishland.c2me.opts.dfc.mixin.equality;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc equality.MixinDensityFunctionNoise. 26.2 target: DensityFunction$NoiseHolder
// (parameter holder + the instantiated NormalNoise); equal when the instantiated noises are equal. 26.3: the definition
// (NoiseFunction) holds only the parameter holder; the instantiated noise lives in the compiled NoiseFunction$Sampler
// (noise, xzScale, yScale; Webcraft's port class). The port compares the instantiated noises as 26.2 did; the two
// scales are part of a 26.3 sampler (26.2 kept them in the function around the holder), so they are compared too:
// samplers with other scales sample other values.
import java.util.Objects;
import net.minecraft.world.level.levelgen.densityfunction.generator.NoiseFunction;
import net.minecraft.world.level.levelgen.synth.Noise;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(NoiseFunction.Sampler.class)
public abstract class MixinDensityFunctionNoise {
   @Shadow
   @Final
   private Noise noise;
   @Shadow
   @Final
   private double xzScale;
   @Shadow
   @Final
   private double yScale;

   /**
    * @author ishland (C2ME), C11 26.3 port
    * @reason value equality over the instantiated noise
    */
   @Overwrite
   public boolean equals(Object object) {
      if (this == object) {
         return true;
      } else if (object != null && this.getClass() == object.getClass()) {
         MixinDensityFunctionNoise that = (MixinDensityFunctionNoise) object;
         return Double.compare(this.xzScale, that.xzScale) == 0 && Double.compare(this.yScale, that.yScale) == 0 && Objects.equals(this.noise, that.noise);
      } else {
         return false;
      }
   }

   /**
    * @author ishland (C2ME), C11 26.3 port
    * @reason value equality over the instantiated noise
    */
   @Overwrite
   public int hashCode() {
      int result = Objects.hashCode(this.noise);
      result = 31 * result + Double.hashCode(this.xzScale);
      return 31 * result + Double.hashCode(this.yScale);
   }
}
