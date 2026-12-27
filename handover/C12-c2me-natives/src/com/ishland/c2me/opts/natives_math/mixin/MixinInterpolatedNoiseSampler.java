package com.ishland.c2me.opts.natives_math.mixin;

// C12 port (26.2 -> 26.3) of C2ME's natives-math MixinInterpolatedNoiseSampler.
// 26.2: @Inject BlendedNoise.<init> RETURN builds the native data of BlendedNoise's three octave samplers (min limit,
// max limit, main) at construction; @Overwrite BlendedNoise.compute samples all three through
// c2me_natives_noise_interpolated (with the main-noise early out).
// 26.3: BlendedNoise is a record of scales; compileSampler builds BlendedNoise.FbmSet (createFbm: three NoiseStacks
// of SmearedPerlinNoise layers; NoiseStack.Builder makes them NoiseStack.SmearedPerlin, and nothing else in 26.3
// builds SmearedPerlinNoise) and composes them with 26.3's own Lerp / Clamp / ConstAdd samplers, which already do the
// main-noise early out (LerpFunction.Sampler skips the side whose alpha is 0 or 1). So the octave sampling C2ME made
// native is NoiseStack.SmearedPerlin, and this mixin targets it:
//  - <init> RETURN: native data built at construction, as 26.2 did in BlendedNoise's constructor (no profiling).
//  - point sampling, @Overwrite get(DDD)F: native float kernel c2me_natives_noise_stack_263_get (smeared kind).
//  - volume sampling: Webcraft's SIMD hook (NoiseStack.simdSmearedPerlinStackHook) first, unchanged; where 26.3 falls
//    back to its Java layer loop (no hook, a layer without a usable fudge scale, or the hook declines), the native
//    kernel c2me_natives_noise_stack_263_add_to_volume. Bit-exact with 26.3 Java (C12\test).import com.ishland.c2me.opts.natives_math.common.Bindings;
import com.ishland.c2me.opts.natives_math.common.BindingsTemplate;
import com.ishland.c2me.opts.natives_math.common.Bindings;
import com.ishland.c2me.opts.natives_math.common.BindingsTemplate;
import com.ishland.c2me.opts.natives_math.common.ducks.INativePointer;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.lang.foreign.Arena;
import java.lang.foreign.MemorySegment;
import net.minecraft.SharedConstants;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.synth.NoiseStack;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(targets = "net.minecraft.world.level.levelgen.synth.NoiseStack$SmearedPerlin")
public abstract class MixinInterpolatedNoiseSampler extends NoiseStack implements INativePointer {
   @Shadow @Final private byte[][] perms;
   @Shadow @Final private double[] offsetX;
   @Shadow @Final private double[] offsetY;
   @Shadow @Final private double[] offsetZ;
   @Shadow @Final private double[] fudgeYScales;
   @Shadow @Final private double[] frequencies;
   @Shadow @Final private float[] amplitudes;
   @Shadow @Final private boolean allSimdValid;
   @Unique private Arena c2me$arena;
   @Unique private MemorySegment c2me$samplerData;
   @Unique private long c2me$samplerDataPtr;

   @Inject(method = "<init>", at = @At("RETURN"))
   private void postInit(CallbackInfo ci) {
      Arena arena = Arena.ofAuto();
      this.c2me$samplerData = BindingsTemplate.noise_stack_263$create(
         arena, this.perms, this.offsetX, this.offsetY, this.offsetZ, this.frequencies, this.amplitudes, this.fudgeYScales,
         BindingsTemplate.NOISE_STACK_263_KIND_SMEARED, SharedConstants.DEBUG_ENABLE_FARLANDS
      );
      this.c2me$arena = arena;
      this.c2me$samplerDataPtr = this.c2me$samplerData.address();
   }
   /**
    * @author ishland (C2ME), ported to 26.3 by C12
    * @reason native float smeared noise stack (26.2: BlendedNoise.compute)
    */
   @Overwrite
   public float get(final double x, final double y, final double z) {
      long ptr = this.c2me$samplerDataPtr;
      if (ptr != 0L) {
         return Bindings.c2me_natives_noise_stack_263_get(ptr, x, y, z);
      } else {
         float value = 0.0F;

         for (NoiseStack.Layer layer : this.layers) {
            double frequency = layer.frequency();
            value += layer.amplitude() * layer.noise().get(x * frequency, y * frequency, z * frequency);
         }

         return value;
      }
   }

   // No SIMD hook installed, or a layer the hook cannot take (port: allSimdValid false): 26.3 would run its Java layer loop; run the native kernel instead.
   @Inject(method = "addToVolume", at = @At("HEAD"), cancellable = true)
   private void c2me$nativeVolumeWithoutSimd(DensityBuffer buffer, DensityVolume volume, double xzScale, double yScale, float amplitude, CallbackInfo ci) {
      if ((NoiseStack.simdSmearedPerlinStackHook == null || !this.allSimdValid) && this.c2me$samplerDataPtr != 0L) {
         this.c2me$volume(buffer, volume, xzScale, yScale, amplitude, false);
         ci.cancel();
      }
   }

   // Webcraft's SIMD hook first; if it declines, the native kernel instead of 26.3's Java loop.
   @WrapOperation(
      method = {"addToVolume", "fillVolumeSimd"},
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/level/levelgen/synth/NoiseStack$SimdSmearedPerlinStackHook;evalVolume([[B[D[D[D[D[D[FLnet/minecraft/world/level/levelgen/densityfunction/DensityBuffer;Lnet/minecraft/world/level/levelgen/densityfunction/DensityVolume;DDFZ)Z"
      )
   )
   private boolean c2me$nativeVolumeAfterSimd(
      NoiseStack.SimdSmearedPerlinStackHook hook, byte[][] perms, double[] offsetX, double[] offsetY, double[] offsetZ, double[] fudgeYScales, double[] frequencies,
      float[] amplitudes, DensityBuffer buffer, DensityVolume volume, double xzScale, double yScale, float amplitude, boolean overwrite,
      Operation<Boolean> original
   ) {
      if (original.call(hook, perms, offsetX, offsetY, offsetZ, fudgeYScales, frequencies, amplitudes, buffer, volume, xzScale, yScale, amplitude, overwrite)) {
         return true;
      } else if (this.c2me$samplerDataPtr != 0L) {
         this.c2me$volume(buffer, volume, xzScale, yScale, amplitude, overwrite);
         return true;
      } else {
         return false;
      }
   }

   // overwrite = NoiseFunction.Sampler's fill(0.0F) + addToVolume, which is what 26.3 runs when fillVolumeSimd is false
   @Unique
   private void c2me$volume(DensityBuffer buffer, DensityVolume volume, double xzScale, double yScale, float amplitude, boolean overwrite) {
      if (overwrite) {
         buffer.fill(0.0F);
      }
      int total = volume.sizeX() * volume.sizeY() * volume.sizeZ();
      Bindings.c2me_natives_noise_stack_263_add_to_volume(
         this.c2me$samplerDataPtr, MemorySegment.ofArray(SamplerContext.web263RawValues(buffer)).asSlice(0L, total * 4L),
         volume.minBlockX(), volume.minBlockY(), volume.minBlockZ(), volume.stepBlockX(), volume.stepBlockY(), volume.stepBlockZ(),
         volume.sizeX(), volume.sizeY(), volume.sizeZ(), xzScale, yScale, amplitude, 0
      );
   }

   @Override
   public long c2me$getPointer() {
      return this.c2me$samplerDataPtr;
   }
}
