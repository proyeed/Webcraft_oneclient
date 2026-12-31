package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.FirstPersonHandsAndItemsRenderer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.player.AvatarRenderer;
import net.minecraft.client.renderer.state.level.PlayerRenderState;
import net.minecraft.world.entity.HumanoidArm;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B3 port to 26.3: ItemInHandRenderer became FirstPersonHandsAndItemsRenderer, and the part of renderPlayerArm
// that looks up the AvatarRenderer and the skin texture (texturePath(), local avatarRenderer) moved into
// renderPlayerHand(PoseStack, SubmitNodeCollector, int, HumanoidArm, PlayerRenderState). Same hook, same body:
// re-extract the local player's state so MixinAvatarRenderer_HeldItemArmLogic sees it in renderHand.
@Mixin(FirstPersonHandsAndItemsRenderer.class)
public abstract class MixinItemInHandRenderer_HeldItemArmLogic {
   @Inject(
      method = "renderPlayerHand",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/core/ClientAsset$Texture;texturePath()Lnet/minecraft/resources/Identifier;", shift = Shift.AFTER)
   )
   private void overflowanimations$extractArmState(
      PoseStack poseStack,
      SubmitNodeCollector submitNodeCollector,
      int lightCoords,
      HumanoidArm arm,
      PlayerRenderState playerState,
      CallbackInfo ci,
      @Local(name = "avatarRenderer") AvatarRenderer<AbstractClientPlayer> avatarRenderer
   ) {
      Minecraft minecraft = Minecraft.getInstance();
      if (OverflowAnimations.isEnabled()
         && (OverflowAnimationsConfig.instance().other.heldItemArmLogic || OverflowAnimationsConfig.instance().other.damageTintHeldItems.hasFirstPerson())
         && minecraft.player != null) {
         avatarRenderer.extractRenderState(minecraft.player, avatarRenderer.createRenderState(), minecraft.getDeltaTracker().getGameTimeDeltaTicks());
      }
   }
}
