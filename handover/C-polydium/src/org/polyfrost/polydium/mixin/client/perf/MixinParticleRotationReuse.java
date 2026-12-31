package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinParticleRotationReuse for Webcraft (26.3).
// 26.2 SingleQuadParticle.extract(state, camera, partialTick) made `new Quaternionf()` per particle; Polydium
// swapped the NEW for one reused rotation. Webcraft's port of extract has no NEW: it resets a static scratch
// with Quaternionf.identity() and passes it on. Same job: wrap that identity() and hand back Polydium's rotation.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.particle.SingleQuadParticle;
import org.joml.Quaternionf;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(SingleQuadParticle.class)
public class MixinParticleRotationReuse {
   @Unique
   private static final Quaternionf polydium$ROTATION = new Quaternionf();

   @WrapOperation(
      method = "extract(Lnet/minecraft/client/renderer/state/level/QuadParticleRenderState;Lnet/minecraft/client/Camera;F)V",
      at = @At(value = "INVOKE", target = "Lorg/joml/Quaternionf;identity()Lorg/joml/Quaternionf;")
   )
   private Quaternionf polydium$reuseRotation(Quaternionf instance, Operation<Quaternionf> original) {
      return polydium$ROTATION.identity();
   }
}
