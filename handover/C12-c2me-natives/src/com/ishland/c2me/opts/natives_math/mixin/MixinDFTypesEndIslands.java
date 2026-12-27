package com.ishland.c2me.opts.natives_math.mixin;

// C12 port (26.2 -> 26.3) of C2ME's natives-math MixinDFTypesEndIslands.
// 26.2: DensityFunctions.EndIslandDensityFunction; @Inject <init> RETURN copies the island SimplexNoise's permutation
// table into native memory; @Overwrite compute returns (c2me_natives_end_islands_sample(x / 8, z / 8) - 8) / 128,
// with the Java getHeightValue as the fallback when no native data exists.
// 26.3: the function is densityfunction.generator.EndIslandFunction; compileSampler builds the private record
// EndIslandFunction.Sampler(SimplexNoise islandNoise), whose sampleValue is (getHeightValue(noise, x / 8, z / 8) - 8F)
// / 128F and whose sampleVolume calls sampleValue per column. 26.3's getHeightValue is a new float loop (no centre
// term, doffs starts at -100, island size and distance in float) over SimplexNoise.get(DD) (double math, byte perms,
// GradientNoise offsets), so the 26.2 kernel does not match; this port calls the new 26.3 kernel
// c2me_natives_end_islands_263_sample, bit-exact with 26.3 (C12\test).
//  - <init> RETURN: native copy of the island noise's perms and offsets (ISimplexNoiseSampler, C12 version).
//  - sampleValue: @Inject HEAD, cancellable, instead of 26.2's @Overwrite: 26.3's getHeightValue is a private static
//    method of the outer class EndIslandFunction, which a mixin on the Sampler cannot @Shadow; with the injector the
//    26.3 body stays in place as the fallback when there is no native data, exactly as 26.2's fallback did.
import com.ishland.c2me.base.mixin.access.ISimplexNoiseSampler;
import com.ishland.c2me.opts.natives_math.common.Bindings;
import com.ishland.c2me.opts.natives_math.common.BindingsTemplate;
import java.lang.foreign.Arena;
import java.lang.foreign.MemorySegment;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.synth.SimplexNoise;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(targets = "net.minecraft.world.level.levelgen.densityfunction.generator.EndIslandFunction$Sampler")
public abstract class MixinDFTypesEndIslands {
   @Shadow @Final private SimplexNoise islandNoise;
   @Unique private Arena c2me$arena;
   @Unique private MemorySegment c2me$samplerData;
   @Unique private long c2me$samplerDataPtr;

   @Inject(method = "<init>", at = @At("RETURN"))
   private void postInit(CallbackInfo ci) {
      ISimplexNoiseSampler noise = (ISimplexNoiseSampler)(Object)this.islandNoise;
      Arena arena = Arena.ofAuto();
      MemorySegment segment = BindingsTemplate.end_islands_263$create(
         arena, noise.getPermutation(), noise.getOriginX(), noise.getOriginY(), noise.getOriginZ()
      );
      this.c2me$arena = arena;
      this.c2me$samplerData = segment;
      this.c2me$samplerDataPtr = segment.address();
   }

   @Inject(method = "sampleValue", at = @At("HEAD"), cancellable = true)
   private void c2me$nativeSampleValue(SamplerContext context, int blockX, int blockY, int blockZ, CallbackInfoReturnable<Float> cir) {
      if (this.c2me$samplerDataPtr != 0L) {
         cir.setReturnValue(Bindings.c2me_natives_end_islands_263_sample(this.c2me$samplerDataPtr, blockX, blockZ));
      }
   }
}
