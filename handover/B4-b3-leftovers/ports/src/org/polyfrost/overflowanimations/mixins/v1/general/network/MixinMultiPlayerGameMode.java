package org.polyfrost.overflowanimations.mixins.v1.general.network;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.component.SwingAnimation;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.GameType;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.util.SwingUtilKt;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

// Task B4 port: the mod's own two handlers unchanged, plus MixinMinecraft_EquipUseLogic's drop-key swing, which 26.3 moved
// from Minecraft.handleKeybinds (26.2: player.swing(hand) after drop) into MultiPlayerGameMode.dropItem
// (swing(hand, SwingAnimation, boolean)). Same choice: legacy drop swing sends the swing instead of playing it.
@Mixin(MultiPlayerGameMode.class)
public abstract class MixinMultiPlayerGameMode {
   @Shadow private float destroyProgress;
   @Shadow private GameType localPlayerMode;

   @Inject(method = "getDestroyStage", at = @At("RETURN"), cancellable = true)
   private void overflowanimations$blockMiningProgress(CallbackInfoReturnable<Integer> cir) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.blockMiningProgress.isLegacy()) {
         cir.setReturnValue((int)(this.destroyProgress * 10.0F) - 1);
      }
   }

   @WrapOperation(method = "performUseItemOn", at = @At(value = "INVOKE", target = "Lnet/minecraft/world/item/ItemStack;useOn(Lnet/minecraft/world/item/context/UseOnContext;)Lnet/minecraft/world/InteractionResult;"))
   private InteractionResult overflowanimations$fixFireballClientsideVisual(ItemStack instance, UseOnContext context, Operation<InteractionResult> original) {
      return OverflowAnimations.isEnabled()
            && OverflowAnimationsConfig.instance().fixes.fixFireballClientsideVisual
            && !instance.isEmpty()
            && instance.is(Items.FIRE_CHARGE)
            && context.getLevel().isClientSide()
            && !this.localPlayerMode.isCreative()
         ? InteractionResult.SUCCESS
         : original.call(instance, context);
   }

   @WrapOperation(method = "dropItem", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/player/LocalPlayer;swing(Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/item/component/SwingAnimation;Z)Z"))
   private boolean overflowanimations$swingOnDrop(LocalPlayer instance, InteractionHand hand, SwingAnimation animation, boolean send, Operation<Boolean> original) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().items.dropSwing.isLegacy()) {
         SwingUtilKt.sendSwingPacket(instance, hand);
         return false;
      }
      return original.call(instance, hand, animation, send);
   }
}
