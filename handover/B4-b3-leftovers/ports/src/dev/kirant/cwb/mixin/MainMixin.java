package dev.kirant.cwb.mixin;

import dev.kirant.cwb.CWB;
import dev.kirant.cwb.FullscreenMode;
import java.util.regex.Pattern;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to Webcraft. On desktop the mod adds two launch flags, --borderless and --windowed, to
// net.minecraft.client.main.Main's option parser and stores the chosen fullscreen mode in its config before the game
// starts. Webcraft has no Main and no command line: its launch options are the page URL's query (?webgpu=0, ?scale=,
// ?touch=1, ?nomods=1, ...). Recipe b4-cwb-launch-query exposes location.search to Java as the system property
// webcraft.location.search, and this mixin reads the same two flags from it (?borderless, ?windowed, a value of 0 means
// off) at the end of the Minecraft constructor: still before the mod's delayed fullscreen (GuiMixin, when the loading
// overlay closes) applies the mode, as on desktop.
@Mixin(Minecraft.class)
abstract class MainMixin {
   private static boolean cwb$flag(String query, String name) {
      return Pattern.compile("(?:^|[?&])" + name + "(?:=(?!0(?:&|$))[^&]*)?(?:&|$)").matcher(query).find();
   }

   @Inject(method = "<init>", at = @At("RETURN"), require = 0)
   private void readBorderlessOption(CallbackInfo ci) {
      String query = System.getProperty("webcraft.location.search", "");
      if (cwb$flag(query, "borderless")) {
         CWB.CONFIG.setFullscreenMode(FullscreenMode.BORDERLESS);
      } else if (cwb$flag(query, "windowed")) {
         CWB.CONFIG.setFullscreenMode(FullscreenMode.WINDOWED);
      }
   }
}
