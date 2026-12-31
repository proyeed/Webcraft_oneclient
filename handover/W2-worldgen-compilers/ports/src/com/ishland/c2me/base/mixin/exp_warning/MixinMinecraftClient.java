package com.ishland.c2me.base.mixin.exp_warning;

// W2 port (26.2 -> 26.3): Minecraft.createInitScreens(List<Function<Runnable, Screen>>) moved to
// Gui.addInitialScreens(List<Function<Runnable, Screen>>) (same list, same boolean return; Minecraft.onGameLoadFinished
// calls gui.buildInitialScreens, which calls it). C2ME's experimental-version warning and screen are added there;
// the logger is Gui's (26.2: Minecraft's).
import com.ishland.c2me.base.common.client_warning.ModExperimentalWarningScreen;
import java.util.List;
import java.util.function.Function;
import net.minecraft.client.gui.Gui;
import net.minecraft.client.gui.screens.Screen;
import org.slf4j.Logger;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Gui.class)
public class MixinMinecraftClient {
   @Shadow
   @Final
   private static Logger LOGGER;

   @Inject(method = "addInitialScreens", at = @At("RETURN"))
   private void appendInitScreen(List<Function<Runnable, Screen>> list, CallbackInfoReturnable<Boolean> cir) {
      LOGGER.warn("Be careful! You are running a experimental version of C2ME");
      LOGGER.warn("This version include features that are still under development. Your world might crash, break. Use at your own risk!");
      list.add(ModExperimentalWarningScreen::new);
   }
}
