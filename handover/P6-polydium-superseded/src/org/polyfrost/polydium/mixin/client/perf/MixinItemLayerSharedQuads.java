package org.polyfrost.polydium.mixin.client.perf;

import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.resources.model.geometry.ItemQuads;
import org.polyfrost.polydium.client.perf.SharedItemQuads;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// P6 port (26.3): 26.2 field `final List<BakedQuad> quads` + prepareQuadList() -> 26.3 `ItemQuads quads`,
// setQuads(ItemQuads) and clear(). The layer keeps the quads it owned before a share (polydium$ownQuads):
// clear() HEAD puts them back and drops the share (26.3 clear() then resets quads to ItemQuads.EMPTY, as 26.2
// clear() emptied the own list); setQuads() HEAD (26.3's only other writer of quads, the place where 26.2
// callers asked prepareQuadList() for a writable list) drops the share before the caller's value is stored.
@Mixin(ItemStackRenderState.LayerRenderState.class)
public abstract class MixinItemLayerSharedQuads implements SharedItemQuads {
    @Shadow
    private ItemQuads quads;

    @Unique
    private ItemQuads polydium$ownQuads;

    @Override
    public void polydium$shareQuads(ItemQuads shared) {
        if (this.polydium$ownQuads == null) {
            this.polydium$ownQuads = this.quads;
        }
        this.quads = shared;
    }

    @Inject(method = "clear", at = @At("HEAD"))
    private void polydium$dropSharedQuads(CallbackInfo ci) {
        if (this.polydium$ownQuads != null) {
            this.quads = this.polydium$ownQuads;
            this.polydium$ownQuads = null;
        }
    }

    @Inject(method = "setQuads", at = @At("HEAD"))
    private void polydium$copySharedQuads(ItemQuads incoming, CallbackInfo ci) {
        if (this.polydium$ownQuads != null) {
            this.quads = this.polydium$ownQuads;
            this.polydium$ownQuads = null;
        }
    }
}
