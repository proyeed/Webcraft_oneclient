package dev.isxander.debugify.client.mixins.basic.mc165381;

import dev.isxander.debugify.fixes.BugFix;
import dev.isxander.debugify.fixes.FixCategory;
import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3: the drop-item key moved from LocalPlayer.drop(boolean) to
// MultiPlayerGameMode.dropItem(LocalPlayer, boolean), which does the same Inventory.removeFromSelected(boolean) call.
// Same hook after that call; 26.2's minecraft.gameMode is this MultiPlayerGameMode.
@BugFix(
   id = "MC-165381",
   category = FixCategory.BASIC,
   env = BugFix.Env.CLIENT,
   description = "Block breaking can be delayed by dropping/throwing the tool while breaking a block"
)
@Mixin(MultiPlayerGameMode.class)
public abstract class LocalPlayerMixin {
   @Shadow
   public abstract void stopDestroyBlock();

   @Inject(
      method = "dropItem",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/entity/player/Inventory;removeFromSelected(Z)Lnet/minecraft/world/item/ItemStack;",
         shift = Shift.AFTER
      )
   )
   private void onDropItem(LocalPlayer player, boolean all, CallbackInfo ci) {
      this.stopDestroyBlock();
   }
}
