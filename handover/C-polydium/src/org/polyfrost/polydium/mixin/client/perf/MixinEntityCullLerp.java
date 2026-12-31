package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinEntityCullLerp for Webcraft (26.3).
// 26.2 EntityRenderer.getBoundingBoxForCulling(entity) used entity.getBoundingBox() (the box at the last tick);
// Polydium moved it to the partial-tick position (EntityCullLerp.lerp) through the per-entity memo CullBoxMemo,
// so culling matches the drawn position without allocating a new AABB each frame.
// 26.3 (vanilla and Webcraft) made culling partial-tick aware itself: getBoundingBoxForCulling(entity, partialTick)
// returns entity.getInterpolatedBoundingBox(partialTick) = bb.move(lerp(pt, old, pos) - pos) when the entity moved.
// The port wraps that call and computes the same moved box through Polydium's memo; when the Entity class does not
// carry the CullBoxMemo interface (defined before Webcraft armed the mixins) it keeps 26.3's own result.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import org.polyfrost.polydium.client.perf.CullBoxMemo;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(EntityRenderer.class)
public abstract class MixinEntityCullLerp {
   @WrapOperation(
      method = "getBoundingBoxForCulling(Lnet/minecraft/world/entity/Entity;F)Lnet/minecraft/world/phys/AABB;",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/entity/Entity;getInterpolatedBoundingBox(F)Lnet/minecraft/world/phys/AABB;")
   )
   private AABB polydium$lerpCullBox(Entity entity, float partialTick, Operation<AABB> original) {
      return polydium$memoLerp(entity, partialTick, original);
   }

   @org.spongepowered.asm.mixin.Unique
   private static AABB polydium$memoLerp(Entity entity, float partialTick, Operation<AABB> original) {
      Object self = entity;
      if (self instanceof CullBoxMemo memo && (entity.xOld != entity.getX() || entity.yOld != entity.getY() || entity.zOld != entity.getZ())) {
         return memo.polydium$moveCullBox(
            entity.getBoundingBox(),
            Mth.lerp((double)partialTick, entity.xOld, entity.getX()) - entity.getX(),
            Mth.lerp((double)partialTick, entity.yOld, entity.getY()) - entity.getY(),
            Mth.lerp((double)partialTick, entity.zOld, entity.getZ()) - entity.getZ()
         );
      }
      return (AABB)original.call(new Object[]{entity, partialTick});
   }
}
