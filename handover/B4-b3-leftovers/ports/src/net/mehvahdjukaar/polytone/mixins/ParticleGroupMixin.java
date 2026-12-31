package net.mehvahdjukaar.polytone.mixins;

import net.minecraft.client.particle.ParticleGroup;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.ModifyConstant;

// Task B4 port to Webcraft's 26.3 ParticleGroup. 26.2 kept particles in EvictingQueue.create(16384) and the mod made
// that queue 50x bigger. Webcraft's ParticleGroup keeps them in new ArrayDeque(16384) and add() enforces the limit
// itself (MAX_PARTICLES 16384, reservoir sampling from RESERVOIR_START 12288). Same change: the queue and both limits of
// add() 50x, so the group holds 50x as many particles before it starts replacing old ones, in the same proportion.
@Mixin(ParticleGroup.class)
public class ParticleGroupMixin {
   @ModifyArg(method = "<init>", require = 0, at = @At(value = "INVOKE", target = "Ljava/util/ArrayDeque;<init>(I)V"))
   private int polytone$increaseEvictingQueueSize(int size) {
      return size * 50;
   }

   @ModifyConstant(method = "add", require = 0, constant = {@Constant(intValue = 16384), @Constant(intValue = 12288)})
   private int polytone$increaseParticleLimit(int limit) {
      return limit * 50;
   }

   // the soft-limit band width (16384 - 12288) that add() divides by, scaled with the limits
   @ModifyConstant(method = "add", require = 0, constant = @Constant(floatValue = 4096.0F))
   private float polytone$increaseParticleBand(float band) {
      return band * 50.0F;
   }
}
