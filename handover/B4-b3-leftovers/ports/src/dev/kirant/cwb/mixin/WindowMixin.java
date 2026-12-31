package dev.kirant.cwb.mixin;

import com.mojang.blaze3d.platform.Window;
import dev.kirant.cwb.CWB;
import dev.kirant.cwb.CWBConfig;
import dev.kirant.cwb.FullscreenManager;
import dev.kirant.cwb.FullscreenMode;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Task B3 port of Cubes Without Borders' window mixin to 26.3 and the browser.
 *
 * 26.2 (GLFW): Window kept 'fullscreen' (requested) and 'actuallyFullscreen' (applied); cwb replaced setMode() with its own
 * FullscreenTypes (borderless / windowed / exclusive), which move and decorate the GLFW window itself.
 * 26.3 (SDL): Window keeps 'fullscreenRequested' (requested) and 'fullscreen' (applied) and has borderless and exclusive
 * fullscreen built in: setMode() enters exclusive fullscreen when 'exclusiveFullscreen' is set, else borderless desktop
 * fullscreen, through SDL_SetWindowFullscreen / SDL_SetWindowFullscreenMode. There is no GLFW in 26.3.
 * In Webcraft those SDL calls are the browser's Fullscreen API (recipe b3-cwb-sdl-fullscreen in js_bridge): the page
 * goes fullscreen with requestFullscreen(), which is borderless by nature, and leaves it with exitFullscreen().
 *
 * So cwb's FullscreenManager drives 26.3's own window modes: OFF = windowed, EXCLUSIVE = 26.3 exclusive fullscreen
 * (the browser has no display modes, so 26.3 resolves it to borderless itself and logs that), BORDERLESS and WINDOWED =
 * 26.3 borderless desktop fullscreen (the browser's only fullscreen; a browser page has no separate maximised window).
 * The mod's start-up mode, delayed fullscreen (GuiMixin), video-settings option (VideoSettingsScreenMixin) and the
 * config save on close work as in the mod.
 */
@Mixin(value = Window.class, priority = 0)
abstract class WindowMixin implements FullscreenManager {
   @Shadow private boolean fullscreenRequested;
   @Shadow private boolean fullscreen;
   @Shadow private boolean exclusiveFullscreen;

   @Shadow public abstract void setExclusiveFullscreen(boolean exclusive);
   @Shadow protected abstract void refreshFramebufferSize();

   @Unique private FullscreenMode preferredFullscreenMode;

   @Override
   public FullscreenMode getFullscreenMode() {
      return this.fullscreenRequested ? this.cwb$preferred() : FullscreenMode.OFF;
   }

   @Override
   public void setFullscreenMode(FullscreenMode fullscreenMode) {
      boolean wantFullscreen = fullscreenMode != FullscreenMode.OFF;
      if (wantFullscreen) {
         this.preferredFullscreenMode = fullscreenMode;
      }
      if (wantFullscreen && this.fullscreenRequested) {
         // already fullscreen, other mode: 26.3 re-applies setMode() when the exclusive flag changes
         this.setExclusiveFullscreen(this.cwb$preferred() == FullscreenMode.EXCLUSIVE);
      } else {
         this.exclusiveFullscreen = this.cwb$preferred() == FullscreenMode.EXCLUSIVE;
      }
      Minecraft.getInstance().options.fullscreen().set(wantFullscreen);
   }

   @Unique
   private FullscreenMode cwb$preferred() {
      if (this.preferredFullscreenMode == null) {
         CWBConfig config = CWB.CONFIG;
         this.preferredFullscreenMode = config.getFullscreenMode() == FullscreenMode.OFF ? config.getPreferredFullscreenMode() : config.getFullscreenMode();
         if (this.preferredFullscreenMode == null || this.preferredFullscreenMode == FullscreenMode.OFF) this.preferredFullscreenMode = FullscreenMode.BORDERLESS;
      }
      return this.preferredFullscreenMode;
   }

   // 26.2: the setMode() call at the end of the constructor, wrapped to apply the saved mode first.
   @Inject(method = "<init>(Lcom/mojang/blaze3d/platform/WindowEventHandler;Lcom/mojang/blaze3d/platform/DisplayData;Ljava/lang/String;ZLjava/lang/String;Lcom/mojang/blaze3d/platform/MonitorManager;Lcom/mojang/renderpearl/api/device/GpuBackend;I)V",
           at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/platform/Window;setMode()V"))
   private void init(CallbackInfo ci) {
      CWBConfig config = CWB.CONFIG;
      this.fullscreenRequested = !config.getUseDelayedFullscreen() && config.getFullscreenMode() != FullscreenMode.OFF;
      this.preferredFullscreenMode = null;
      this.exclusiveFullscreen = this.cwb$preferred() == FullscreenMode.EXCLUSIVE;
      Minecraft.getInstance().options.fullscreen().set(this.fullscreenRequested);
   }

   // Before 26.3 applies a mode, pick exclusive or borderless from cwb's preferred mode (26.2: cwb's FullscreenType choice).
   @Inject(method = "setMode", at = @At("HEAD"))
   private void enableFullscreen(CallbackInfo ci) {
      if (this.fullscreenRequested) {
         this.exclusiveFullscreen = this.cwb$preferred() == FullscreenMode.EXCLUSIVE;
      }
   }

   @Inject(
      method = {"updateFullscreenIfChanged", "changeFullscreenVideoMode"},
      at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/platform/Window;setMode()V", shift = Shift.AFTER)
   )
   private void onChangeFullscreenVideoMode(CallbackInfo ci) {
      this.refreshFramebufferSize();
   }

   @Inject(method = "close", at = @At("HEAD"))
   private void save(CallbackInfo ci) {
      CWBConfig config = CWB.CONFIG;
      config.setFullscreenMode(this.getFullscreenMode());
      config.setPreferredFullscreenMode(this.cwb$preferred());
      config.save();
   }
}
