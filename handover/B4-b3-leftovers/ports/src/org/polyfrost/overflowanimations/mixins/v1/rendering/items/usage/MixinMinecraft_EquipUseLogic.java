package org.polyfrost.overflowanimations.mixins.v1.rendering.items.usage;

import com.llamalad7.mixinextras.expression.Definition;
import com.llamalad7.mixinextras.expression.Definitions;
import com.llamalad7.mixinextras.expression.Expression;
import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Options;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResult.Fail;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.SwingAnimation;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.HitResult.Type;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.util.EntityUtilKt;
import org.polyfrost.overflowanimations.util.ItemUtilKt;
import org.polyfrost.overflowanimations.util.SwingUtilKt;
import org.polyfrost.overflowanimations.util.enums.EquipAnimationVersionSetting;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3.
//  - swings in startUseItem are LocalPlayer.swing(hand, SwingAnimation, boolean) (26.2: swing(hand)); same ordinals
//    (0 entity interaction, 2 item use). Returning false = no swing started, as when the mod sends the swing instead.
//  - the equip animation trigger ItemInHandRenderer.itemUsed(hand) is LocalPlayer.itemUsed(hand) in 26.3.
//  - the drop-key swing moved from Minecraft.handleKeybinds to MultiPlayerGameMode.dropItem in 26.3; that handler is in
//    the port of v1.general.network.MixinMultiPlayerGameMode, which targets that class.
@Mixin(Minecraft.class)
public abstract class MixinMinecraft_EquipUseLogic {
   @Shadow public LocalPlayer player;
   @Shadow @Final public Options options;
   @Shadow public HitResult hitResult;
   @Shadow public ClientLevel level;
   @Shadow public MultiPlayerGameMode gameMode;
   @Shadow @Final public GameRenderer gameRenderer;

   @ModifyVariable(method = "startUseItem", at = @At("STORE"), name = "heldItem")
   private ItemStack overflowanimations$fixCopyStackUseItem(ItemStack heldItem) {
      return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.equipAnimationVersion != EquipAnimationVersionSetting.VANILLA
         ? heldItem.copy()
         : heldItem;
   }

   @WrapOperation(method = "startUseItem", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;swing(Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/item/component/SwingAnimation;Z)Z", ordinal = 2))
   private boolean overflowanimations$swingOnUse(LocalPlayer instance, InteractionHand hand, SwingAnimation animation, boolean send, Operation<Boolean> original, @Local(name = "heldItem") ItemStack heldItem) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.disableSwingOnUse && ItemUtilKt.isSwingItemBlacklisted(heldItem)) {
         SwingUtilKt.sendSwingPacket(instance, hand);
         return false;
      }
      return original.call(instance, hand, animation, send);
   }

   @WrapOperation(method = "startUseItem", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;swing(Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/item/component/SwingAnimation;Z)Z", ordinal = 0))
   private boolean overflowanimations$swingOnEntityInteract(LocalPlayer instance, InteractionHand hand, SwingAnimation animation, boolean send, Operation<Boolean> original) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.disableSwingOnEntityInteract) {
         SwingUtilKt.sendSwingPacket(instance, hand);
         return false;
      }
      return original.call(instance, hand, animation, send);
   }

   @Inject(method = "tick", at = @At("TAIL"))
   private void overflowanimations$applySwingWhilstMining(CallbackInfo ci) {
      if (OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().items.punchingDuringUsage.isOld()
         && this.player != null
         && !this.player.getItemInHand(this.player.getUsedItemHand()).isEmpty()
         && this.player.isUsingItem()
         && this.options.keyAttack.isDown()) {
         EntityUtilKt.applySwingWhilstMining(this.level, this.player, this.hitResult);
      }
   }

   @WrapWithCondition(method = "startUseItem", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;itemUsed(Lnet/minecraft/world/InteractionHand;)V"))
   private boolean overflowanimations$equipAnimationOnItemUse(LocalPlayer instance, InteractionHand hand) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().fixes.useEquipAnimation.isLegacy()) {
         boolean isAimedAtBlock = this.hitResult != null && this.hitResult.getType() == Type.BLOCK;
         boolean isInCreative = this.gameMode != null && this.gameMode.getPlayerMode().isCreative();
         return isAimedAtBlock && isInCreative;
      }
      return true;
   }

   @Inject(method = "startUseItem", at = @At(value = "MIXINEXTRAS:EXPRESSION", shift = Shift.BEFORE))
   @Definitions({@Definition(id = "useResult", local = @Local(type = InteractionResult.class, name = "useResult")), @Definition(id = "Fail", type = Fail.class)})
   @Expression("useResult instanceof Fail")
   private void overflowanimations$oldEquipUse(CallbackInfo ci, @Local(name = "heldItem") ItemStack heldItem, @Local(name = "oldCount") int oldCount, @Local(name = "hand") InteractionHand hand) {
      if (OverflowAnimations.isEnabled()
         && OverflowAnimationsConfig.instance().items.equipAnimationVersion != EquipAnimationVersionSetting.VANILLA
         && !heldItem.isEmpty()
         && this.player != null
         && (heldItem.getCount() != oldCount || this.player.hasInfiniteMaterials())) {
         this.player.itemUsed(hand);
      }
   }
}
