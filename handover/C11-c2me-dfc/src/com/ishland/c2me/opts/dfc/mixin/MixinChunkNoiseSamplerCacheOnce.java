package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinChunkNoiseSamplerCacheOnce. 26.2 target: NoiseChunk$CacheOnce, the
// per-chunk "cache_once" wrapper; its wrapSample / wrapFill remembered the last position and the last filled array for
// samples that did not come from the NoiseChunk itself. 26.3: every cache is CacheFunction -> CachingDensitySampler,
// and its state is a cache cell of the SamplerContext the sampler runs in (SamplerContext.sampleValueCached /
// sampleVolumeCached). A context built without enableCaches() (cacheCells == null: SamplerContext.EMPTY_UNCACHED and
// every context built without caches) recomputes the cache's input on every call. wrapSample / wrapFill give those
// contexts C2ME's cache_once memory: the last block value (from input.sampleValue) and the last volume (from
// input.sampleVolume, exact same volume) per cache id, per thread (an uncached context may be shared across threads,
// EMPTY_UNCACHED is), reset when the thread switches to another context. Contexts with cache cells run 26.3's own path.
import com.ishland.c2me.opts.dfc.common.gen.DelegatingBlendingCachingAwareVisitor;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(SamplerContext.class)
public abstract class MixinChunkNoiseSamplerCacheOnce {
   @Shadow
   private SamplerContext.CacheCell[] cacheCells;

   @Inject(method = "sampleValueCached", at = @At("HEAD"), cancellable = true)
   private void wrapSample(int cacheId, DensitySampler input, int blockX, int blockY, int blockZ, CallbackInfoReturnable<Float> cir) {
      if (this.cacheCells == null) {
         cir.setReturnValue(DelegatingBlendingCachingAwareVisitor.c2me$cacheOnceValue((SamplerContext) (Object) this, cacheId, input, blockX, blockY, blockZ));
      }
   }

   @Inject(method = "sampleVolumeCached", at = @At("HEAD"), cancellable = true)
   private void wrapFill(int cacheId, DensitySampler input, DensityBuffer outputBuffer, DensityVolume volume, CallbackInfo ci) {
      if (this.cacheCells == null) {
         DelegatingBlendingCachingAwareVisitor.c2me$cacheOnceVolume((SamplerContext) (Object) this, cacheId, input, outputBuffer, volume);
         ci.cancel();
      }
   }
}
