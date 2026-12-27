package org.polyfrost.polydium.mixin.client.perf;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.renderer.item.CuboidItemModelWrapper;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.resources.model.geometry.ItemQuads;
import org.polyfrost.polydium.client.perf.SharedItemQuads;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// P6 port (26.3): 26.2 update() copied the model quads into the layer with prepareQuadList().addAll(quads);
// 26.3 update() hands the layer the model's prebuilt ItemQuads through LayerRenderState.setQuads(ItemQuads).
// Polydium's share now wraps that call: a fresh layer takes the model's quads by reference via
// SharedItemQuads.polydium$shareQuads (one putfield, no copy); a layer that already holds quads goes through
// the original setQuads, as 26.2 sent a non-fresh layer to the original addAll.
@Mixin(CuboidItemModelWrapper.class)
public abstract class MixinCuboidItemSharedQuads {
    @WrapOperation(
        method = "update",
        at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/item/ItemStackRenderState$LayerRenderState;setQuads(Lnet/minecraft/client/resources/model/geometry/ItemQuads;)V")
    )
    private void polydium$shareQuads(ItemStackRenderState.LayerRenderState layer, ItemQuads quads, Operation<Void> original) {
        if (quads.isEmpty() || !(layer instanceof SharedItemQuads shared)) {
            original.call(layer, quads);
            return;
        }
        shared.polydium$shareQuads(quads);
    }
}
