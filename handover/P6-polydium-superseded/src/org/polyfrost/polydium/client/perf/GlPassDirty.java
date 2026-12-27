package org.polyfrost.polydium.client.perf;

import it.unimi.dsi.fastutil.booleans.BooleanList;

// P6 port: 26.2 GlRenderPass.dirtyUniforms was a Set<String>; 26.3 is a per-slot BooleanList.
public final class GlPassDirty {
    public static BooleanList drawing;

    private GlPassDirty() {
    }
}
