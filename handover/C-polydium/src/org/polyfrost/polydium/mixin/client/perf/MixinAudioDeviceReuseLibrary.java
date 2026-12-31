package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinAudioDeviceReuseLibrary for Webcraft (26.3, browser).
// 26.2 target: com.mojang.blaze3d.audio.Library (OpenAL). cleanup() destroyed the ALC context
// (ALC10.alcDestroyContext) and closed the device (ALC10.alcCloseDevice); Polydium skipped both
// during a resource reload so the device stays open, and init() then returned early.
// 26.3 target in Webcraft: the port Library drives the browser's WebAudio. init() opens it with
// WebAudioFast.initAudio(), cleanup() destroys the live channels and then closes it with
// WebAudioFast.closeAudio(). That single call is the device + context close, so the keep-device
// wrap moves onto it; the init() reuse check is unchanged. When the device must really change,
// the kept device is closed through cleanup() itself (26.2 called the two ALC closes directly;
// in Webcraft cleanup() is the only mod-reachable path to WebAudioFast.closeAudio()).
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.blaze3d.audio.DeviceList;
import com.mojang.blaze3d.audio.Library;
import java.util.Objects;
import org.polyfrost.polydium.client.perf.AudioDeviceReuse;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(Library.class)
public abstract class MixinAudioDeviceReuseLibrary {
   @Unique
   private boolean polydium$deviceKept;
   @Unique
   private boolean polydium$opened;
   @Unique
   private String polydium$openedPreferredDevice;
   @Unique
   private DeviceList polydium$openedDevices;
   @Unique
   private boolean polydium$openedHrtf;

   @Shadow
   public abstract boolean isCurrentDeviceDisconnected();

   @Shadow
   public abstract void cleanup();

   @WrapMethod(method = "cleanup")
   private void polydium$keepDevice(Operation<Void> original) {
      this.polydium$deviceKept = AudioDeviceReuse.reloading && this.polydium$opened && !this.isCurrentDeviceDisconnected();
      original.call(new Object[0]);
   }

   @WrapOperation(method = "cleanup", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/audio/WebAudioFast;closeAudio()V"))
   private void polydium$keepOpenDevice(Operation<Void> original) {
      if (!this.polydium$deviceKept) {
         original.call(new Object[0]);
      }
   }

   @WrapMethod(method = "init")
   private void polydium$reuseDevice(String preferredDevice, DeviceList currentDevices, boolean useHrtf, Operation<Void> original) {
      if (this.polydium$deviceKept) {
         this.polydium$deviceKept = false;
         if (Objects.equals(preferredDevice, this.polydium$openedPreferredDevice)
            && Objects.equals(currentDevices, this.polydium$openedDevices)
            && useHrtf == this.polydium$openedHrtf) {
            return;
         }

         // the kept device has to go: run the full close (opened=false makes cleanup() not keep it)
         this.polydium$opened = false;
         this.cleanup();
      }

      this.polydium$opened = false;
      original.call(new Object[]{preferredDevice, currentDevices, useHrtf});
      this.polydium$opened = true;
      this.polydium$openedPreferredDevice = preferredDevice;
      this.polydium$openedDevices = currentDevices;
      this.polydium$openedHrtf = useHrtf;
   }
}
