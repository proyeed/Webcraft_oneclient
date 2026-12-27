package org.embeddedt.modernfix.common.mixin.perf.dedicated_reload_executor;

import java.util.concurrent.Executor;
import net.minecraft.client.gui.screens.worldselection.CreateWorldScreen;
import org.embeddedt.modernfix.ModernFix;
import org.embeddedt.modernfix.annotation.ClientOnlyMixin;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Webcraft port (26.2 -> Webcraft 26.3): Webcraft's CreateWorldScreen moved both WorldLoader.load calls into
 *  guarded lambdas (applyNewPackConfig -> lambda$applyNewPackConfig$0$port, openCreateWorldScreen(7 args) ->
 *  loadWorldContext -> lambda$loadWorldContext$0) and wraps the background executor in worldLoadExecutor(future, e).
 *  The handlers now swap the background executor fed into that wrapper, so ModernFix's reload executor is used and
 *  Webcraft's failure guard stays in place. */
@ClientOnlyMixin
@Mixin(CreateWorldScreen.class)
public class CreateWorldScreenMixin {
    @ModifyArg(method = "lambda$applyNewPackConfig$0$port", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/gui/screens/worldselection/CreateWorldScreen;worldLoadExecutor(Ljava/util/concurrent/CompletableFuture;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/Executor;",
            ordinal = 1), index = 1)
    private Executor getReloadExecutorService(Executor e) {
        return ModernFix.resourceReloadExecutor();
    }

    @ModifyArg(method = "lambda$loadWorldContext$0", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/gui/screens/worldselection/CreateWorldScreen;worldLoadExecutor(Ljava/util/concurrent/CompletableFuture;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/Executor;",
            ordinal = 0), index = 1)
    private static Executor getCreationExecutorService(Executor e) {
        return ModernFix.resourceReloadExecutor();
    }
}
