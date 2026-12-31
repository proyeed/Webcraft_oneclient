package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.entity.ClientAvatarEntity;
import net.minecraft.client.model.HumanoidModel.ArmPose;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.player.PlayerModel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider.Context;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.texture.UvMapping;
import net.minecraft.resources.Identifier;
import net.minecraft.world.entity.Avatar;
import net.minecraft.world.entity.HumanoidArm;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B3 port to 26.3: SubmitNodeCollector.submitModelPart's last argument is a UvMapping in 26.3
// (TextureAtlasSprite in 26.2). Everything else is the mod's own code.
@Mixin(AvatarRenderer.class)
public abstract class MixinAvatarRenderer_HeldItemArmLogic<AvatarLikeEntity extends Avatar & ClientAvatarEntity>
   extends LivingEntityRenderer<AvatarLikeEntity, AvatarRenderState, PlayerModel> {
   @Unique
   private final ThreadLocal<AvatarRenderState> overflowanimations$renderState = ThreadLocal.withInitial(() -> null);

   public MixinAvatarRenderer_HeldItemArmLogic(Context context, PlayerModel model, float shadowRadius) {
      super(context, model, shadowRadius);
   }

   @Inject(
      method = "extractRenderState(Lnet/minecraft/world/entity/Avatar;Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;F)V",
      at = @At("TAIL")
   )
   private void overflowanimations$storeAvatarState(AvatarLikeEntity entity, AvatarRenderState state, float tickDelta, CallbackInfo ci) {
      this.overflowanimations$renderState.set(state);
   }

   @Inject(method = "renderHand", at = @At(value = "FIELD", target = "Lnet/minecraft/client/model/geom/ModelPart;visible:Z", ordinal = 2, opcode = 181))
   private void overflowanimations$heldItemArmLogic(
      PoseStack poseStack, SubmitNodeCollector submitNodeCollector, int lightCoords, Identifier skinTexture, ModelPart arm, boolean hasSleeve, CallbackInfo ci
   ) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.heldItemArmLogic) {
         HumanoidArm humanoidArm = arm == ((PlayerModel)this.model).rightArm ? HumanoidArm.RIGHT : HumanoidArm.LEFT;
         AvatarRenderState avatarRenderState = this.overflowanimations$renderState.get();
         if (avatarRenderState != null && (humanoidArm == HumanoidArm.RIGHT ? avatarRenderState.rightArmPose : avatarRenderState.leftArmPose) == ArmPose.ITEM) {
            arm.xRot = arm.xRot * 0.5F - (float) (Math.PI / 10);
            arm.yRot = 0.0F;
         }
      }
   }

   @WrapOperation(
      method = "renderHand",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/SubmitNodeCollector;submitModelPart(Lnet/minecraft/client/model/geom/ModelPart;Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/rendertype/RenderType;IILnet/minecraft/client/renderer/texture/UvMapping;)V"
      )
   )
   private void overflowanimations$damageTintArm(
      SubmitNodeCollector instance,
      ModelPart modelPart,
      PoseStack poseStack,
      RenderType renderType,
      int packedLight,
      int packedOverlay,
      UvMapping uvMapping,
      Operation<Void> original
   ) {
      AvatarRenderState avatarRenderState = this.overflowanimations$renderState.get();
      int overlay = packedOverlay;
      if (OverflowAnimations.isEnabled() && avatarRenderState != null && OverflowAnimationsConfig.instance().other.damageTintHeldItems.hasFirstPerson()) {
         overlay = LivingEntityRenderer.getOverlayCoords(avatarRenderState, 0.0F);
      }

      original.call(instance, modelPart, poseStack, renderType, packedLight, overlay, uvMapping);
   }
}
