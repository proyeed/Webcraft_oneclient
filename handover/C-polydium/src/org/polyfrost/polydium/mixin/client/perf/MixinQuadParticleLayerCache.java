package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinQuadParticleLayerCache for Webcraft (26.3).
// 26.2 QuadParticleRenderState.add looked the layer's storage up with particles.computeIfAbsent(layer, factory);
// Polydium kept the first 8 layer -> storage pairs in arrays and skipped the map lookup. Webcraft's port of add does
// `particles.get(layer)` and, when null, puts a new Storage. The same small layer cache now wraps that get: a hit
// returns the cached storage, a miss asks the map and caches a non-null result (the new Storage is cached on the
// next add, after Webcraft has put it). clear() only clears each Storage, so cached storages stay valid.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.Map;
import net.minecraft.client.renderer.state.level.QuadParticleRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(QuadParticleRenderState.class)
public class MixinQuadParticleLayerCache {
   @Unique
   private static final int POLYDIUM_CACHED_LAYERS = 8;
   @Unique
   private final Object[] polydium$layers = new Object[8];
   @Unique
   private final Object[] polydium$storages = new Object[8];
   @Unique
   private int polydium$cachedLayers;

   @WrapOperation(method = "add", at = @At(value = "INVOKE", target = "Ljava/util/Map;get(Ljava/lang/Object;)Ljava/lang/Object;"))
   private Object polydium$reuseLayerStorage(Map<Object, Object> particles, Object layer, Operation<Object> original) {
      int count = this.polydium$cachedLayers;

      for (int i = 0; i < count; i++) {
         if (this.polydium$layers[i] == layer) {
            return this.polydium$storages[i];
         }
      }

      Object storage = original.call(new Object[]{particles, layer});
      if (storage != null && count < 8) {
         this.polydium$layers[count] = layer;
         this.polydium$storages[count] = storage;
         this.polydium$cachedLayers = count + 1;
      }

      return storage;
   }
}
