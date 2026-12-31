package org.polyfrost.overflowanimations.util;

import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel.ArmPose;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.entity.state.ArmedEntityRenderState;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.client.renderer.entity.state.LivingEntityRenderState;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.handler.server_features.ServerFeatureManager;
import org.polyfrost.overflowanimations.handler.server_features.ServerFeatures;

// Task B4 port to 26.3 of the Kotlin file facade EntityUtil.kt (same class, same methods and descriptors). Two 26.2
// members are gone: Player.swingingArm (26.3 keeps the running swing in LivingEntity$SwingDescription, so the hand is
// getCurrentSwing().hand(), main hand when no swing runs, as before via firstNonNull), and
// ClientLevel.addBreakingBlockEffect(pos, direction), now addBreakingBlockEffects(pos, direction, playSound): false,
// because 26.2's method only spawned the particles.
public final class EntityUtilKt {
   public static final int getHandMultiplier(Player player) {
      LivingEntity.SwingDescription swing = player.getCurrentSwing();
      InteractionHand hand = swing != null && swing.hand() != null ? swing.hand() : InteractionHand.MAIN_HAND;
      int direction = Minecraft.getInstance().options.getCameraType().isFirstPerson() ? 1 : -1;
      return direction * getHandMultiplier(player, hand);
   }

   public static final int getHandMultiplier(Player player, InteractionHand hand) {
      HumanoidArm arm = hand == InteractionHand.MAIN_HAND ? player.getMainArm() : player.getMainArm().getOpposite();
      return getArmMultiplier(arm);
   }

   public static final int getHandMultiplier(AvatarRenderState state, InteractionHand hand) {
      HumanoidArm arm = hand == InteractionHand.MAIN_HAND ? state.mainArm : state.mainArm.getOpposite();
      return getArmMultiplier(arm);
   }

   public static final int getArmMultiplier(HumanoidArm arm) {
      return arm == HumanoidArm.RIGHT ? 1 : -1;
   }

   public static final Vec3 getPosWithEyeHeight(Player player, float tickDelta, double eyeHeight) {
      return player.getPosition(tickDelta).add(0.0, eyeHeight, 0.0);
   }

   public static final boolean isBlockingArm(HumanoidArm arm, ArmedEntityRenderState armedEntityState) {
      return arm == HumanoidArm.LEFT && armedEntityState.leftArmPose == ArmPose.BLOCK
         || arm == HumanoidArm.RIGHT && armedEntityState.rightArmPose == ArmPose.BLOCK;
   }

   public static final void applySwingWhilstMining(ClientLevel level, Player player, HitResult hitResult) {
      InteractionHand activeHand = player.getUsedItemHand();
      InteractionHand hand = OverflowAnimationsConfig.instance().items.offhandUsageSwinging ? activeHand : InteractionHand.MAIN_HAND;
      if (activeHand == hand) {
         if (hitResult != null && hitResult.getType() == HitResult.Type.BLOCK) {
            BlockHitResult blockHitResult = (BlockHitResult) hitResult;
            if (OverflowAnimationsConfig.instance().items.punchingDuringUsageParticles.isOld()
               && level != null
               && !level.getBlockState(blockHitResult.getBlockPos()).isAir()
               && !ServerFeatureManager.isPresent(ServerFeatures.MINING_ITEM_USAGE)) {
               level.addBreakingBlockEffects(blockHitResult.getBlockPos(), blockHitResult.getDirection(), false);
            }
         } else if (!OverflowAnimationsConfig.instance().items.alwaysUsageSwing) {
            return;
         }

         SwingUtilKt.fakeHandSwing(player, hand);
      }
   }

   public static final boolean isSelf(LivingEntityRenderState state) {
      LocalPlayer player = Minecraft.getInstance().player;
      return player != null && state instanceof AvatarRenderState && ((AvatarRenderState) state).id == player.getId();
   }

   public static final boolean isSelf(Entity entity) {
      LocalPlayer player = Minecraft.getInstance().player;
      return player != null && entity != null && entity.getId() == player.getId();
   }

   public static final float getScale(Entity entity) {
      return entity instanceof LivingEntity ? ((LivingEntity) entity).getScale() : 1.0F;
   }
}
