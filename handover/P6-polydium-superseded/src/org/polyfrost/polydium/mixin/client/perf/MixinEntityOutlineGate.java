package org.polyfrost.polydium.mixin.client.perf;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import net.minecraft.client.renderer.LevelRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

// P6 port (26.3): 26.2 gated the outline clear (lambda$addMainPass$0) and the blit (doEntityOutline) on
// LevelRenderState.shouldShowEntityOutlines && PreparedFrame.hasAnyOutline(). 26.3 render() computes
// currentFrameRendersEntityOutline = frame.hasAnyOutline() && shouldShowEntityOutlines, and the clear
// (executeOutline(PreparedFrame)) and the blit (blitEntityOutline(), 26.2 doEntityOutline) read that flag.
// Polydium records hasAnyOutline() from 26.3's own call in render() (so the scan runs once per frame, not
// twice) and gates both reads of the flag with it.
@Mixin(LevelRenderer.class)
public abstract class MixinEntityOutlineGate {
    @Unique
    private boolean polydium$anyOutline;

    @ModifyExpressionValue(
        method = "render",
        at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/feature/FeatureRenderDispatcher$PreparedFrame;hasAnyOutline()Z")
    )
    private boolean polydium$recordAnyOutline(boolean anyOutline) {
        this.polydium$anyOutline = anyOutline;
        return anyOutline;
    }

    @ModifyExpressionValue(
        method = "executeOutline",
        at = @At(value = "FIELD", target = "Lnet/minecraft/client/renderer/LevelRenderer;currentFrameRendersEntityOutline:Z", opcode = 180)
    )
    private boolean polydium$clearOnlyWithOutlines(boolean show) {
        return show && this.polydium$anyOutline;
    }

    @ModifyExpressionValue(
        method = "blitEntityOutline",
        at = @At(value = "FIELD", target = "Lnet/minecraft/client/renderer/LevelRenderer;currentFrameRendersEntityOutline:Z", opcode = 180)
    )
    private boolean polydium$blitOnlyWithOutlines(boolean show) {
        return show && this.polydium$anyOutline;
    }
}
