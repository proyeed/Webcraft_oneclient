package org.polyfrost.polydium.mixin.client.perf.vulkan;

// Task C port of Polydium 1.4.25 MixinAutoVulkan for Webcraft (26.3): render types are the 26.3 renderpearl ones and
// polydium$markVulkanStart is a @Redirect (see its note). Everything else is the mod's code unchanged.

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.renderpearl.api.device.GpuBackend;
import com.mojang.renderpearl.api.device.GpuDevice;
import com.mojang.blaze3d.systems.RenderSystem;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.CrashReport;
import net.minecraft.client.Minecraft;
import net.minecraft.client.OptionInstance;
import net.minecraft.client.Options;
import net.minecraft.client.PreferredGraphicsApi;
import net.minecraft.client.main.GameConfig;
import org.polyfrost.polydium.early.EarlyVulkan;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.Slice;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Minecraft.class)
public abstract class MixinAutoVulkan {
   @Shadow
   @Final
   public Options options;
   @Shadow
   private boolean gameLoadFinished;
   @Unique
   private static boolean polydium$openGlOnce;

   @ModifyArg(method = "<init>", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/systems/RenderSystem;initRenderer"))
   private GpuDevice polydium$undoFailedVulkan(GpuDevice device, @Local(argsOnly = true) GameConfig config) {
      if (config.game.forcedGraphicsApi == null && !polydium$openGlOnce && EarlyVulkan.switchPending()) {
         if (this.options.preferredGraphicsBackend().get() == PreferredGraphicsApi.VULKAN && !"Vulkan".equalsIgnoreCase(device.getDeviceInfo().backendName())) {
            EarlyVulkan.markFailed("automatic Vulkan switch failed, started on " + device.getDeviceInfo().backendName());
            this.options.preferredGraphicsBackend().set(PreferredGraphicsApi.DEFAULT);
            this.options.save();
            return device;
         }

         if (this.options.preferredGraphicsBackend().get() == PreferredGraphicsApi.VULKAN) {
            EarlyVulkan.setGraphicsApi("vulkan");
         }

         EarlyVulkan.finishSwitch();
         return device;
      } else {
         return device;
      }
   }

   @Inject(method = "<init>", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/systems/RenderSystem;initRenderer", shift = Shift.AFTER))
   private void polydium$refuseStreamproof(CallbackInfo ci) {
      if (FabricLoader.getInstance().isModLoaded("streamproof") && "Vulkan".equalsIgnoreCase(RenderSystem.getDevice().getDeviceInfo().backendName())) {
         this.options.startedCleanly = true;
         this.options.save();
         EarlyVulkan.markVulkanStart(false);
         throw new IllegalStateException(EarlyVulkan.streamproofOnVulkan());
      }
   }

   @WrapOperation(
      method = "<init>",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/OptionInstance;set(Ljava/lang/Object;)V", ordinal = 0),
      slice = @Slice(
         from = @At(
            value = "CONSTANT",
            args = "stringValue=Detected unexpected shutdown during last game startup: resetting preferred graphics API to Default"
         )
      )
   )
   private void polydium$markVanillaReset(OptionInstance<Object> option, Object value, Operation<Void> original) {
      if (!EarlyVulkan.vulkanStartUnfinished()) {
         LoggerFactory.getLogger("polydium/vulkan").info("Keeping Vulkan: the unfinished startup was not a Vulkan start");
      } else if (EarlyVulkan.consumeVulkanWorked()) {
         LoggerFactory.getLogger("polydium/vulkan").warn("Last Vulkan startup did not finish: starting on OpenGL once, keeping Vulkan selected");
         polydium$openGlOnce = true;
      } else {
         EarlyVulkan.markFailed("last game startup did not finish");
         original.call(new Object[]{option, value});
      }
   }

   // Task C: 26.2 @WrapOperation -> @Redirect on the same call. In Webcraft the MixinExtras bridge for this
   // constructor-time WrapOperation received a null PreferredGraphicsApi ("Cannot invoke getBackendsToTry() on null
   // at Minecraft.mixinextras$bridge$getBackendsToTry$327"), which failed the whole Minecraft construction and with it
   // every Polydium Minecraft mixin. The redirect makes the same choice and the same mark and calls getBackendsToTry().
   @Redirect(
      method = "<init>",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/PreferredGraphicsApi;getBackendsToTry()[Lcom/mojang/renderpearl/api/device/GpuBackend;")
   )
   private GpuBackend[] polydium$markVulkanStart(PreferredGraphicsApi api) {
      if (polydium$openGlOnce) {
         api = PreferredGraphicsApi.OPENGL;
      }

      EarlyVulkan.markVulkanStart(api == PreferredGraphicsApi.VULKAN);
      return api.getBackendsToTry();
   }

   @Inject(method = "onGameLoadFinished", at = @At("TAIL"))
   private void polydium$finishVulkanStart(CallbackInfo ci) {
      EarlyVulkan.markVulkanStart(false);
      if ("Vulkan".equalsIgnoreCase(RenderSystem.getDevice().getDeviceInfo().backendName())) {
         EarlyVulkan.markVulkanWorked();
      }
   }

   @Inject(method = "onGameLoadFinished", at = @At("HEAD"))
   private void polydium$restoreDefaultAfterForcedOpenGl(CallbackInfo ci) {
      if (EarlyVulkan.vanillaOpenGl && this.options.preferredGraphicsBackend().get() == PreferredGraphicsApi.OPENGL) {
         this.options.preferredGraphicsBackend().set(PreferredGraphicsApi.DEFAULT);
      }
   }

   @Inject(
      method = "<init>",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/OptionInstance;set(Ljava/lang/Object;)V", ordinal = 0),
      slice = @Slice(
         from = @At(value = "CONSTANT", args = "stringValue=Detected unexpected shutdown during last game startup: forcing preferred graphics API to OpenGL")
      )
   )
   private void polydium$markVanillaOpenGl(CallbackInfo ci) {
      EarlyVulkan.vanillaOpenGl = true;
   }

   @Inject(method = "saveReport(Ljava/io/File;Lnet/minecraft/CrashReport;I)I", at = @At("HEAD"))
   private static void polydium$keepVulkanOnJavaCrash(CallbackInfoReturnable<Integer> cir, @Local(argsOnly = true) CrashReport crash) {
      if (!EarlyVulkan.renderCrash(crash.getException())) {
         Minecraft mc = Minecraft.getInstance();
         if (mc != null && mc.options != null) {
            mc.options.startedCleanly = true;
         }

         EarlyVulkan.markStartClean();
      }
   }

   @Inject(method = "stop", at = @At("HEAD"))
   private void polydium$keepVulkanOnLoadingClose(CallbackInfo ci) {
      if (!this.gameLoadFinished && this.options != null) {
         this.options.startedCleanly = true;
         this.options.save();
         EarlyVulkan.markVulkanStart(false);
      }
   }
}
