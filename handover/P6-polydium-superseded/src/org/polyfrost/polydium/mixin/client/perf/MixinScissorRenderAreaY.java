package org.polyfrost.polydium.mixin.client.perf;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.renderpearl.api.commands.RenderPass;
import com.mojang.renderpearl.frontend.FrontendRenderPass;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

// P6 port (26.3): 26.2 RenderPass.enableScissor checked y + height <= renderArea.height(); Polydium made the
// bound renderArea.y() + renderArea.height(). 26.3 moved the class to FrontendRenderPass and its check reads
// renderArea.y() (2nd y() call, @76) + renderArea.height() (@83). Polydium's offsetByAreaY now supplies the
// whole bound on height(), and the 2nd y() read is handed to it (wrapped to 0, without calling y() again),
// so the check compares against 0 + (y + height) = 26.3's y + height, and y() runs once there.
@Mixin(FrontendRenderPass.class)
public abstract class MixinScissorRenderAreaY {
    @Shadow
    @Final
    private RenderPass.RenderArea renderArea;

    @ModifyExpressionValue(
        method = "enableScissor",
        at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass$RenderArea;height()I")
    )
    private int polydium$offsetByAreaY(int height) {
        return this.renderArea.y() + height;
    }

    @WrapOperation(
        method = "enableScissor",
        at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/api/commands/RenderPass$RenderArea;y()I", ordinal = 1)
    )
    private int polydium$areaYInBound(RenderPass.RenderArea area, Operation<Integer> original) {
        return 0;
    }
}
