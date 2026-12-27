package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinChunkNoiseSamplerDensityInterpolator. 26.2 target:
// NoiseChunk$NoiseInterpolator, a per-chunk wrapper that held the current cell's eight corner values
// (noise000..noise111, stepped by NoiseChunk.updateForY/X/Z and swapSlices, C2ME's fast loop) and answered samples
// inside the cell from them (wrapSample) instead of evaluating the input again.
// 26.3 target: InterpolatedFunction$Sampler, the compiled "interpolated" sampler (shared by every chunk; it
// interpolates whole volumes itself in sampleWithBlockStep). Its sampleValue for a block that is not a cell corner
// samples the input over the cell's 2x2x2 corner volume, every call. wrapSample keeps C2ME's interpolator state per
// sampler, per SamplerContext (= per chunk) and per thread, and answers blocks in the same cell from the stored
// corners (DelegatingBlendingCachingAwareVisitor.c2me$interpolatedValue: same corner sampleVolume, same Mth.lerp3
// arguments as 26.3). Corner blocks keep 26.3's own path (one input.sampleValue).
// IFastCacheLike: delegate = the input sampler; withDelegate builds the same record around another input.
import com.ishland.c2me.opts.dfc.common.ducks.IFastCacheLike;
import com.ishland.c2me.opts.dfc.common.gen.DelegatingBlendingCachingAwareVisitor;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.densityfunction.op.InterpolatedFunction;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(targets = "net/minecraft/world/level/levelgen/densityfunction/op/InterpolatedFunction$Sampler")
public abstract class MixinChunkNoiseSamplerDensityInterpolator implements IFastCacheLike {
   @Shadow
   @Final
   private DensitySampler input;
   @Shadow
   @Final
   private int cellSizeXz;
   @Shadow
   @Final
   private int cellSizeY;
   @Shadow
   @Final
   private float cellSizeXzInv;
   @Shadow
   @Final
   private float cellSizeYInv;

   @Inject(method = "sampleValue", at = @At("HEAD"), cancellable = true)
   private void wrapSample(SamplerContext context, int blockX, int blockY, int blockZ, CallbackInfoReturnable<Float> cir) {
      if (Math.floorMod(blockX, this.cellSizeXz) != 0 || Math.floorMod(blockY, this.cellSizeY) != 0 || Math.floorMod(blockZ, this.cellSizeXz) != 0) {
         cir.setReturnValue(
            DelegatingBlendingCachingAwareVisitor.c2me$interpolatedValue(this, this.input, this.cellSizeXz, this.cellSizeY, context, blockX, blockY, blockZ)
         );
      }
   }

   @Override
   public boolean c2me$isActualCache() {
      return false;
   }

   @Override
   public String c2me$describeCacheLike() {
      return "interpolated";
   }

   @Override
   public Object c2me$getDelegate() {
      return this.input;
   }

   @Override
   public Object c2me$withDelegate(Object delegate) {
      return new InterpolatedFunction.Sampler((DensitySampler) delegate, this.cellSizeXz, this.cellSizeY, this.cellSizeXzInv, this.cellSizeYInv);
   }
}
