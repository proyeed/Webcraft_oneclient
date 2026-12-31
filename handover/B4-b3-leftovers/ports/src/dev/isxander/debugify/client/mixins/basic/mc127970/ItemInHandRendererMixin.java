package dev.isxander.debugify.client.mixins.basic.mc127970;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import dev.isxander.debugify.fixes.BugFix;
import dev.isxander.debugify.fixes.FixCategory;
import net.minecraft.client.renderer.FirstPersonHandsAndItemsRenderer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3: ItemInHandRenderer is FirstPersonHandsAndItemsRenderer, and submitArmWithItem reads the
// riptide state from the render state (AvatarRenderState.isAutoSpinAttack) instead of calling
// AbstractClientPlayer.isAutoSpinAttack(). Same condition: the riptide pose only for the hand that holds the trident.
@BugFix(
   id = "MC-127970",
   category = FixCategory.BASIC,
   env = BugFix.Env.CLIENT,
   description = "Using Riptide on a trident with an item in your off-hand causes visual glitch with said item"
)
@Mixin(FirstPersonHandsAndItemsRenderer.class)
public class ItemInHandRendererMixin {
   @ModifyExpressionValue(
      method = "submitArmWithItem",
      at = @At(value = "FIELD", target = "Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;isAutoSpinAttack:Z", opcode = 180)
   )
   private boolean isUsingRiptideHand(boolean original, @Local(argsOnly = true, name = "itemStack") ItemStack itemStack) {
      return original && itemStack.is(Items.TRIDENT);
   }
}
