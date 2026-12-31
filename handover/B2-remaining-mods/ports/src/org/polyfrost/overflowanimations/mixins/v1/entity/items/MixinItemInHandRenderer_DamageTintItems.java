package org.polyfrost.overflowanimations.mixins.v1.entity.items;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.renderer.FirstPersonHandsAndItemsRenderer;
import net.minecraft.client.renderer.state.level.PlayerRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Task B2 source port of OverflowAnimations 5.1.13's MixinItemInHandRenderer_DamageTintItems for Minecraft 26.3.
 * 26.2: ItemInHandRenderer.renderItem(LivingEntity mob, ...) submitted the held item with OverlayTexture.NO_OVERLAY,
 *       and the mixin tinted it red while mob.hurtTime > 0 || mob.deathTime > 0.
 * 26.3: the first-person item is submitted from FirstPersonHandsAndItemsRenderer.submitArmWithItem (both hands) with
 *       NO_OVERLAY, from render state only. LivingEntityRenderState.hasRedOverlay is vanilla's
 *       "hurtTime > 0 || deathTime > 0" for that player, so the same tint is computed from it.
 */
@Mixin(FirstPersonHandsAndItemsRenderer.class)
public abstract class MixinItemInHandRenderer_DamageTintItems {
    @ModifyExpressionValue(
        method = "submitArmWithItem",
        at = @At(value = "FIELD", target = "Lnet/minecraft/client/renderer/texture/OverlayTexture;NO_OVERLAY:I", opcode = 178)
    )
    private int overflowanimations$damageTintItems(int original, @Local(argsOnly = true) PlayerRenderState state) {
        return OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.damageTintHeldItems.hasFirstPerson()
            ? OverlayTexture.pack(0, OverlayTexture.v(state.avatarRenderState.hasRedOverlay))
            : original;
    }
}
