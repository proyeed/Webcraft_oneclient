package dev.isxander.debugify.mixins.basic.mc298066;

import dev.isxander.debugify.fixes.BugFix;
import dev.isxander.debugify.fixes.FixCategory;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3: setPosToBed is split in 26.3. setPosToBed(BlockPos) now returns whether the bed has a sleep
// height and calls setPosToBed(double sleepHeight, BlockPos), which does the setPos (26.2 used a fixed 0.6875). The
// fix's teleport goes at the TAIL of the method that places the entity, at the same spot it computes:
// bed + (0.5, sleepHeight, 0.5).
@BugFix(
   id = "MC-298066",
   category = FixCategory.BASIC,
   env = BugFix.Env.SERVER,
   description = "Directly entering a bed from a mount places the player in the wrong place"
)
@Mixin(LivingEntity.class)
public abstract class LivingEntityMixin extends Entity {
   public LivingEntityMixin(EntityType<?> entityType, Level level) {
      super(entityType, level);
   }

   @Inject(method = "setPosToBed(DLnet/minecraft/core/BlockPos;)V", at = @At("TAIL"))
   private void teleportToBed(double sleepHeight, BlockPos bedPosition, CallbackInfo ci) {
      this.teleportTo(bedPosition.getX() + 0.5, bedPosition.getY() + sleepHeight, bedPosition.getZ() + 0.5);
   }
}
