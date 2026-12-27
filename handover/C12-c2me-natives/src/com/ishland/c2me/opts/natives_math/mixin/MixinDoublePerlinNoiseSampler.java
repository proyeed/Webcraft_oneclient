package com.ishland.c2me.opts.natives_math.mixin;

// C12 port (26.2 -> 26.3) of C2ME's natives-math MixinDoublePerlinNoiseSampler.
// 26.2: @Overwrite NormalNoise.getValue(DDD)D; after 65536 samples (TrackingVH counter) it builds the native data of
// the two octave PerlinNoise samplers and from then on samples through c2me_natives_noise_perlin_double.
// 26.3: NormalNoise is only the definition; NormalNoise.create returns a NoiseStack.Perlin whose layers are each
// octave twice (frequency f and f * 1.0181268882175227, amplitude normalizationFactor * octave amplitude), float
// math. This mixin does the same job on that stack:
//  - point sampling, @Overwrite NoiseStack.Perlin.get(DDD)F: same profile counter (TrackingVH.VH_DoublePerlinNoiseSampler,
//    now on NoiseStack.Perlin), then the native 26.3 float kernel c2me_natives_noise_stack_263_get; before the native
//    data exists, the 26.3 Java body as it is.
//  - volume sampling (26.3 fills whole DensityVolumes; 26.2 called getValue per point): Webcraft's own SIMD hook
//    (NoiseStack.simdPerlinStackHook, wasm SIMD128) runs first, unchanged. Where 26.3 would fall back to its Java
//    layer loop (no hook installed, or the hook declines a volume, e.g. under 16 cells), the native kernel
//    c2me_natives_noise_stack_263_add_to_volume runs instead. Both kernels match 26.3 Java bit for bit
//    (C12\test results), so every path gives the same terrain.
import com.ishland.c2me.opts.natives_math.common.Bindings;
import com.ishland.c2me.opts.natives_math.common.BindingsTemplate;
import com.ishland.c2me.opts.natives_math.common.TrackingVH;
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

@Mixin(targets = "net.minecraft.world.level.levelgen.synth.NoiseStack$Perlin")
public abstract class MixinDoublePerlinNoiseSampler extends NoiseStack implements INativePointer {
   @Shadow @Final private byte[][] perms;
   @Shadow @Final private double[] offsetX;
   @Shadow @Final private double[] offsetY;
   @Shadow @Final private double[] offsetZ;
   @Shadow @Final private double[] frequencies;
   @Shadow @Final private float[] amplitudes;
   @Unique private Arena c2me$arena;
   @Unique private MemorySegment c2me$samplerData;
   @Unique private long c2me$samplerDataPtr;
   @Unique public int c2me$sampledCount;

   @Inject(method = "<init>", at = @At("RETURN"))
   private void postInit(CallbackInfo ci) {
      this.c2me$sampledCount = 0;
   }

   @Unique
   private void c2me$profileInitPointers() {
      if (this.c2me$arena == null
         && (int)TrackingVH.VH_DoublePerlinNoiseSampler.get((Object)this) <= 65536
         && (int)TrackingVH.VH_DoublePerlinNoiseSampler.getAndAdd((Object)this, (int)1) == 65536) {
         Arena arena = Arena.ofAuto();
         this.c2me$samplerData = BindingsTemplate.noise_stack_263$create(
            arena, this.perms, this.offsetX, this.offsetY, this.offsetZ, this.frequencies, this.amplitudes, null,
            BindingsTemplate.NOISE_STACK_263_KIND_PERLIN, SharedConstants.DEBUG_ENABLE_FARLANDS
         );
         this.c2me$arena = arena;
         this.c2me$samplerDataPtr = this.c2me$samplerData.address();
      }
   }

   /**
    * @author ishland (C2ME), ported to 26.3 by C12
    * @reason native float noise stack (26.2: NormalNoise.getValue)
    */
   @Overwrite
   public float get(final double x, final double y, final double z) {
      long ptr = this.c2me$samplerDataPtr;
      if (ptr != 0L) {
         return Bindings.c2me_natives_noise_stack_263_get(ptr, x, y, z);
      } else {
         this.c2me$profileInitPointers();
         float value = 0.0F;

         for (NoiseStack.Layer layer : this.layers) {
            double frequency = layer.frequency();
            value += layer.amplitude() * layer.noise().get(x * frequency, y * frequency, z * frequency);
         }

         return value;
      }
   }

   // No SIMD hook installed: 26.3 would run its Java layer loop; run the native kernel instead.
   @Inject(method = "addToVolume", at = @At("HEAD"), cancellable = true)
   private void c2me$nativeVolumeWithoutSimd(DensityBuffer buffer, DensityVolume volume, double xzScale, double yScale, float amplitude, CallbackInfo ci) {
      if (NoiseStack.simdPerlinStackHook == null && this.c2me$samplerDataPtr != 0L) {
         this.c2me$volume(buffer, volume, xzScale, yScale, amplitude, false);
         ci.cancel();
      }
   }

   // Webcraft's SIMD hook first; if it declines, the native kernel instead of 26.3's Java loop.
   @WrapOperation(
      method = {"addToVolume", "fillVolumeSimd"},
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/level/levelgen/synth/NoiseStack$SimdPerlinStackHook;evalVolume([[B[D[D[D[D[FLnet/minecraft/world/level/levelgen/densityfunction/DensityBuffer;Lnet/minecraft/world/level/levelgen/densityfunction/DensityVolume;DDFZ)Z"
      )
   )
   private boolean c2me$nativeVolumeAfterSimd(
      NoiseStack.SimdPerlinStackHook hook, byte[][] perms, double[] offsetX, double[] offsetY, double[] offsetZ, double[] frequencies,
      float[] amplitudes, DensityBuffer buffer, DensityVolume volume, double xzScale, double yScale, float amplitude, boolean overwrite,
      Operation<Boolean> original
   ) {
      if (original.call(hook, perms, offsetX, offsetY, offsetZ, frequencies, amplitudes, buffer, volume, xzScale, yScale, amplitude, overwrite)) {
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
