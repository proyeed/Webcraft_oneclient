package org.polyfrost.overflowanimations.util;

import java.util.Map;
import java.util.Objects;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.Holder;
import net.minecraft.network.protocol.game.ClientboundSwingAnimationPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectUtil;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.SwingAnimation;
import net.minecraft.world.item.enchantment.Enchantment;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.Level;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.config.category.ItemsConfigCategory;
import org.polyfrost.overflowanimations.handler.compatibility.ModsKt;
import org.polyfrost.overflowanimations.handler.compatibility.OverflowParticlesCompat;
import org.polyfrost.overflowanimations.util.duck.SwingLockExt;

/**
 * Task B4 port of OverflowAnimations' SwingUtil.kt to 26.3 (same static methods, same behaviour).
 * 26.2 kept a swing in LivingEntity fields (swinging, swingTime, swingingArm); 26.3 keeps it in LivingEntity$SwingState,
 * reached through swing(hand, SwingAnimation, boolean), isSwinging(), getSwingAnimation(partial) and getCurrentSwing().
 *  - fakeHandSwing: 26.2 set swingTime=-1, swinging=true, swingingArm=hand and locked the animation. 26.3 starts the same
 *    local swing with swing(hand, the held item's attack animation, false) (no packet); the lock is taken by
 *    MixinLivingEntity_SwingLock when the swing starts.
 *  - isNotSwinging: 26.2 '!swinging || swingTime >= duration/2 || swingTime < 0' is 26.3 '!isSwinging() || progress >= 0.5'
 *    (progress = ticks/duration, the condition SwingState.startIfAble uses).
 *  - sendSwingPacket: the server-side broadcast is kept (26.3 ClientboundSwingAnimationPacket). 26.3 has no serverbound
 *    swing packet any more: the server swings and broadcasts by itself for the actions the client sends (attack, use, drop),
 *    so there is nothing left to send.
 *  - getItemSwingSpeed: swingingArm is getCurrentSwing().hand(); ItemStack.getSwingAnimation() is getAttackAnimation().
 */
public final class SwingUtilKt {
   private static final Map<ResourceKey<Enchantment>, TagKey<EntityType<?>>> CONDITIONAL_DAMAGE_ENCHANTMENTS = Map.of(
      Enchantments.SMITE, EntityTypeTags.SENSITIVE_TO_SMITE,
      Enchantments.BANE_OF_ARTHROPODS, EntityTypeTags.SENSITIVE_TO_BANE_OF_ARTHROPODS,
      Enchantments.IMPALING, EntityTypeTags.SENSITIVE_TO_IMPALING
   );

   public static void fakeHandSwing(Player player, InteractionHand hand) {
      if (isNotSwinging(player)) {
         player.swing(hand, player.getItemInHand(hand).getAttackAnimation(), false);
      }
   }

   public static boolean isNotSwinging(Player player) {
      return !player.isSwinging() || player.getSwingAnimation(1.0F) >= 0.5F;
   }

   public static void sendSwingPacket(LocalPlayer player, InteractionHand hand) {
      Level level = player.level();
      if (isNotSwinging(player) && level instanceof ServerLevel serverLevel) {
         serverLevel.getChunkSource().sendToTrackingPlayers(player, new ClientboundSwingAnimationPacket(player, hand, player.getItemInHand(hand).getAttackAnimation()));
      }
   }

   public static int getItemSwingSpeed(LivingEntity entity, int fallback) {
      ItemsConfigCategory items = OverflowAnimationsConfig.instance().items;
      if (OverflowAnimations.isEnabled() && items.customSwingSpeed) {
         LivingEntity.SwingDescription current = entity.getCurrentSwing();
         InteractionHand swingingHand = current != null && current.hand() != null ? current.hand() : InteractionHand.MAIN_HAND;
         ItemStack stack = entity.getItemInHand(swingingHand);
         SwingAnimation held = stack.getAttackAnimation();
         int swingDuration = ((SwingLockExt)entity).overflowanimations$swingAnimation(held).duration();
         float itemSwingSpeed = items.itemSwingSpeed;
         float hasteSwingSpeed = items.hasteSwingSpeed;
         float miningFatigueSwingSpeed = items.miningFatigueSwingSpeed;
         if (itemSwingSpeed != 0.0F || hasteSwingSpeed != 0.0F || miningFatigueSwingSpeed != 0.0F) {
            if (MobEffectUtil.hasDigSpeed(entity) && !items.ignoreHasteSpeed) {
               int durationOffset = swingDuration - (1 + MobEffectUtil.getDigSpeedAmplification(entity));
               return Math.max((int)(durationOffset * (float)Math.exp(-hasteSwingSpeed)), 1);
            }
            if (entity.hasEffect(MobEffects.MINING_FATIGUE) && !items.ignoreMiningFatigueSpeed) {
               int durationOffset = swingDuration + (1 + Objects.requireNonNull(entity.getEffect(MobEffects.MINING_FATIGUE)).getAmplifier()) * 2;
               return Math.max((int)(durationOffset * (float)Math.exp(-miningFatigueSwingSpeed)), 1);
            }
            return Math.max((int)(swingDuration * (float)Math.exp(-itemSwingSpeed)), 1);
         }
      }
      return fallback;
   }

   public static void fakeAttackParticles(LocalPlayer player, Entity target) {
      if (!player.isSpectator() && target.isAttackable()) {
         if (player.fallDistance > 0.0 && !player.onGround() && !player.onClimbable() && !player.isInWater()
            && !player.hasEffect(MobEffects.BLINDNESS) && !player.isPassenger() && target instanceof LivingEntity) {
            player.crit(target);
         }
         Holder.Reference<EntityType<?>> type = target.getType().builtInRegistryHolder();
         boolean magic = false;
         for (Holder<Enchantment> enchantment : player.getMainHandItem().getEnchantments().keySet()) {
            if (enchantment.is(Enchantments.SHARPNESS)) { magic = true; break; }
            for (Map.Entry<ResourceKey<Enchantment>, TagKey<EntityType<?>>> e : CONDITIONAL_DAMAGE_ENCHANTMENTS.entrySet()) {
               if (enchantment.is(e.getKey()) && type.is(e.getValue())) { magic = true; break; }
            }
            if (magic) break;
         }
         if (magic) {
            player.magicCrit(target);
         }
         if (ModsKt.HAS_OVERFLOW_PARTICLES) {
            OverflowParticlesCompat.postAttack(player, target);
         }
      }
   }

   private SwingUtilKt() {
   }
}
