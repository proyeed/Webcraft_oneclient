package org.polyfrost.polydium.mixin.client.perf.opengl;

import com.mojang.renderpearl.backend.opengl.GlStateManager;
import org.polyfrost.polydium.client.perf.IrisShaders;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// P6 port (26.3): 26.2 _enableBlend(int)/_disableBlend(int) toggled the global BooleanState (glEnable(GL_BLEND));
// Polydium replaced that with a per-index glEnablei/glDisablei behind its own cache, re-issued once per index
// after an Iris pack used the global state (epoch). 26.3 does the per-index cache itself: BLEND_ENABLE[index]
// is compared, then GlApi.glEnablei/glDisablei(3042, index) runs only on a change. Polydium's handlers now run
// at HEAD of both methods and keep that 26.3 cache honest: under an Iris pack they mark the state global
// (and let 26.3 issue the call); once the pack is gone, the first call per index after it sees a stale epoch
// and flips BLEND_ENABLE[index] so 26.3's own compare issues the GL call once. Otherwise they only read.
@Mixin(GlStateManager.class)
public abstract class MixinGlBlendEnableIndexed {
    @Shadow
    @Final
    private static boolean[] BLEND_ENABLE;

    @Unique
    private static boolean polydium$global;
    @Unique
    private static int polydium$epoch;
    @Unique
    private static final int[] polydium$seenEpoch = new int[8];

    @Inject(method = "_enableBlend(I)V", at = @At("HEAD"))
    private static void polydium$enableIndexed(int index, CallbackInfo ci) {
        if (IrisShaders.packInUse()) {
            polydium$global = true;
            return;
        }
        if (polydium$stale(index)) {
            BLEND_ENABLE[index] = false;
        }
    }

    @Inject(method = "_disableBlend(I)V", at = @At("HEAD"))
    private static void polydium$disableIndexed(int index, CallbackInfo ci) {
        if (IrisShaders.packInUse()) {
            polydium$global = true;
            return;
        }
        if (polydium$stale(index)) {
            BLEND_ENABLE[index] = true;
        }
    }

    @Unique
    private static boolean polydium$stale(int index) {
        if (polydium$global) {
            polydium$global = false;
            polydium$epoch++;
        }
        if (polydium$seenEpoch[index] == polydium$epoch) {
            return false;
        }
        polydium$seenEpoch[index] = polydium$epoch;
        return true;
    }
}
