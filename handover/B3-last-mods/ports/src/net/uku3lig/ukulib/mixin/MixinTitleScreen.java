package net.uku3lig.ukulib.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.ARGB;
import net.uku3lig.ukulib.config.impl.UkulibConfig;
import net.uku3lig.ukulib.utils.PlatformUkutils;
import net.uku3lig.ukulib.utils.UkuButtonRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B3 port to Webcraft's title screen. Vanilla 26.2 puts ukulib's 20x20 head button into the icon row
// (friends / language / accessibility) and widens that row by one through the numberOfButtons/currentButton locals.
// Webcraft's TitleScreen.init has its own layout without that icon row (rows of 98- and 200-wide text buttons;
// locals copyrightWidth, copyrightX, spacing, topPos only), so the button goes into the free slot left of the
// Options row: x = width/2 - 124 (a 20 px button plus 4 px gap before the Options button at width/2 - 100),
// y = topPos, which at the end of init holds the Options row. Same button, same config checks, same head icon.
@Mixin(TitleScreen.class)
public abstract class MixinTitleScreen extends Screen {
   @Unique
   private Button ukulibButton = null;

   @Inject(method = "init", at = @At("TAIL"))
   public void addUkuButton(CallbackInfo ci, @Local(name = "topPos") int topPos) {
      this.ukulibButton = null;
      if (!PlatformUkutils.INSTANCE.getConfigMods().isEmpty()) {
         if (UkulibConfig.get().isButtonInOptions()) {
            this.ukulibButton = (Button)this.addRenderableWidget(UkuButtonRenderer.fetchSkinAndBuild(this));
            this.ukulibButton.setPosition(this.width / 2 - 124, topPos);
         }
      }
   }

   @Inject(method = "extractRenderState", at = @At("TAIL"))
   public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a, CallbackInfo ci, @Local(name = "widgetFade") float widgetFade) {
      UkuButtonRenderer.extract(graphics, this.ukulibButton, ARGB.white(widgetFade));
   }

   protected MixinTitleScreen(Component title) {
      super(title);
   }
}
