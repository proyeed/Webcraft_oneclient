package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinDFTBinaryOperation. 26.2 target: DensityFunctions$Ap2 (binary op);
// for ADD, wrapFill filled argument1 into the output, argument2 into a scratch array from the chunk's DfcObjectCache
// and added them element by element. 26.3 target: BinaryFunction$AddSampler (the compiled ADD of two non-constant
// inputs; Webcraft's port class), sampleVolume. Same steps; the scratch is a buffer of the context's arena, which in
// 26.3 is the chunk's pool (NoiseChunk: SamplerContext.useBufferArena(bufferPool)), where 26.2's DfcObjectCache
// arrays came from. Same float adds in the same order as 26.3.
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.op.BinaryFunction;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(BinaryFunction.AddSampler.class)
public class MixinDFTBinaryOperation {
   @Shadow
   @Final
   private DensitySampler left;
   @Shadow
   @Final
   private DensitySampler right;

   @Inject(method = "sampleVolume", at = @At("HEAD"), cancellable = true)
   private void wrapFill(SamplerContext context, DensityBuffer densities, DensityVolume volume, CallbackInfo ci) {
      this.left.sampleVolume(context, densities, volume);
      try (ScopedDensityBuffer ds = context.acquireBuffer(volume)) {
         this.right.sampleVolume(context, ds, volume);
         for (int i = 0, n = densities.size(); i < n; i++) {
            densities.set(i, densities.get(i) + ds.get(i));
         }
      }
      ci.cancel();
   }
}
