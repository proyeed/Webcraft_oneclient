package org.polyfrost.polyplus.mixin.client;

import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.Minecraft;
import net.minecraft.client.server.IntegratedServer;
import org.spongepowered.asm.mixin.Mixin;

/** Webcraft port (26.2 -> 26.3): 26.2 IntegratedServer.updatePermissionAndChatAbilities(LocalPlayer) is gone;
 *  26.3 IntegratedServer.updatePermissions() is the method that pushes the new permission level to the players
 *  (called from setWorldAllowCommands / setGuestCommandAccess). Same handler logic: run on the render thread,
 *  otherwise hand it to Minecraft.execute. */
@Mixin(IntegratedServer.class)
public class MixinIntegratedServer {
    @WrapMethod(method = "updatePermissions")
    private void polyplus$deferToRenderThread(Operation<Void> original) {
        if (RenderSystem.isOnRenderThread()) {
            original.call();
        } else {
            Minecraft.getInstance().execute(() -> original.call());
        }
    }
}
