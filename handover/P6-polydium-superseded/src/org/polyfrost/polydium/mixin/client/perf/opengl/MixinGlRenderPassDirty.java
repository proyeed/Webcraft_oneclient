package org.polyfrost.polydium.mixin.client.perf.opengl;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import it.unimi.dsi.fastutil.booleans.BooleanList;
import org.polyfrost.polydium.client.perf.GlPassDirty;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// P6 port (26.3): 26.2 GlRenderPass.drawMultipleIndexed uploaded each draw's uniforms itself, bypassing the
// pass's name-keyed uniforms/dirtyUniforms, so Polydium re-marked every held uniform dirty at its RETURN.
// 26.3 moved drawMultipleIndexed to FrontendRenderPass: each draw's uploader goes through
// GlRenderPass.setUniform(int,Object), which stores the value and marks its slot in the per-slot BooleanList
// dirtyUniforms; setupDraw() then uploads exactly the dirty slots. Polydium's invalidation now is that mark:
// it wraps dirtyUniforms.set(index, true) in setUniform (one write per changed binding, no bulk re-mark that
// would upload unchanged slots a second time). markDrawing publishes the 26.3 per-slot list.
@Mixin(targets = "com.mojang.renderpearl.backend.opengl.GlRenderPass")
public abstract class MixinGlRenderPassDirty {
    @Shadow
    @Final
    protected BooleanList dirtyUniforms;

    @WrapOperation(
        method = "setUniform(ILjava/lang/Object;)V",
        at = @At(value = "INVOKE", target = "Lit/unimi/dsi/fastutil/booleans/BooleanList;set(IZ)Z")
    )
    private boolean polydium$invalidateBindings(BooleanList dirty, int index, boolean value, Operation<Boolean> original) {
        return original.call(dirty, index, value);
    }

    @Inject(
        method = {"draw", "drawIndexed", "drawIndirect", "drawIndexedIndirect", "multiDraw*", "multiDrawIndexed*"},
        at = @At("HEAD")
    )
    private void polydium$markDrawing(CallbackInfo ci) {
        GlPassDirty.drawing = this.dirtyUniforms;
    }
}
