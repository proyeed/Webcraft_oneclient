package org.polyfrost.polydium.client.perf;

import net.minecraft.client.resources.model.geometry.ItemQuads;

// P6 port: 26.2 shared a List<BakedQuad>; 26.3 layers hold an ItemQuads reference (LayerRenderState.quads).
public interface SharedItemQuads {
    void polydium$shareQuads(ItemQuads quads);
}
