package com.ishland.c2me.opts.dfc.mixin;

// W2 port (26.2 -> 26.3), C2ME DFC hook. 26.2: this mixin on RandomState (NoiseConfig) compiled the noise router's
// density functions when the RandomState was built. 26.3: every density function is compiled on demand by
// DensityFunctionCompiler (getSampler -> optimizeAndCompile, and prepareCache for each cache's input), so C2ME's
// compiler runs on the sampler tree those two produce (common.gen.jvm.BytecodeGen).
import com.ishland.c2me.opts.dfc.common.gen.jvm.BytecodeGen;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunctionCompiler;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(DensityFunctionCompiler.class)
public class MixinNoiseConfig {
   @Inject(method = "optimizeAndCompile", at = @At("RETURN"), cancellable = true)
   private void c2me$compile(DensityFunction function, CallbackInfoReturnable<DensitySampler> cir) {
      cir.setReturnValue(BytecodeGen.compile(cir.getReturnValue()));
   }

   @ModifyArg(
      method = "prepareCache",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/level/levelgen/densityfunction/CachingDensitySampler;<init>(ILnet/minecraft/world/level/levelgen/densityfunction/DensitySampler;)V"
      ),
      index = 1
   )
   private DensitySampler c2me$compileCacheInput(DensitySampler sampler) {
      return BytecodeGen.compile(sampler);
   }
}
