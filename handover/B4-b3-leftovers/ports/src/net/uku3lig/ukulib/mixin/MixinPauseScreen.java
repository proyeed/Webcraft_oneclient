package net.uku3lig.ukulib.mixin;

import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.layouts.GridLayout;
import net.minecraft.client.gui.screens.PauseScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.uku3lig.ukulib.config.impl.UkulibConfig;
import net.uku3lig.ukulib.utils.PlatformUkutils;
import net.uku3lig.ukulib.utils.UkuButtonRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to Webcraft's pause screen (same approach as B3's MixinTitleScreen port). Vanilla 26.2 adds ukulib's
// 20x20 head button to the pause menu's icon row (LinearLayout iconButtonRow, right where createPauseMenu calls
// Minecraft.getSingleplayerServer()). Webcraft's PauseScreen.createPauseMenu builds one GridLayout (locals gridLayout,
// helper, additions, hasLan, hasMods) with no icon row and no getSingleplayerServer call, so the button goes left of
// the grid's first row (Back to Game): x = grid x - 24 (20 px button + 4 px gap), y = grid y, after the grid is
// arranged and placed (TAIL). Same button, same config checks, same head icon.
@Mixin(PauseScreen.class)
public class MixinPauseScreen extends Screen {
   @Unique
   private Button ukulibButton = null;

   @Inject(method = "createPauseMenu", at = @At("TAIL"))
   public void addUkuButton(CallbackInfo ci, @Local(name = "gridLayout") GridLayout gridLayout) {
      this.ukulibButton = null;
      if (!PlatformUkutils.INSTANCE.getConfigMods().isEmpty()) {
         if (UkulibConfig.get().isButtonInOptions()) {
            this.ukulibButton = (Button)this.addRenderableWidget(UkuButtonRenderer.fetchSkinAndBuild(this));
            this.ukulibButton.setPosition(gridLayout.getX() - 24, gridLayout.getY());
         }
      }
   }

   @Inject(method = "extractRenderState", at = @At("TAIL"))
   public void extractRenderState(GuiGraphicsExtractor graphics, int mouseX, int mouseY, float a, CallbackInfo ci) {
      UkuButtonRenderer.extract(graphics, this.ukulibButton);
   }

   protected MixinPauseScreen(Component title) {
      super(title);
   }
}
