package com.ishland.fabric.rsls.mixin;

import net.minecraft.client.sounds.SoundEngineExecutor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * R010 port of RSLS 1.3.1 MixinSoundExecutor onto Webcraft's sound executor.
 *
 * 26.2/26.3 desktop: SoundEngineExecutor extends BlockableEventLoop and owns a "Sound engine" thread; RSLS overrides
 * pollTask() so queued sound tasks run only inside the executor's own blocking loop, and still run (drain) after
 * shutDown(). Webcraft beta.90 replaces the class (engine port\net\minecraft\client\sounds\SoundEngineExecutor) with a
 * plain java.util.concurrent.Executor whose execute(Runnable) runs the task at once on the calling Java thread unless
 * shutdown is set: Webcraft's whole JVM and its WebAudio OpenAL run on the page's one JS thread, cooperatively.
 *
 * Mapping: RSLS's pollTask job is carried by execute(Runnable), the one place Webcraft runs sound tasks. The executor's
 * thread is the thread that created / started it (the render thread, where SoundEngine is built), stored in the field
 * "thread" that RSLS's access.ISoundExecutor @Accessor("thread") reads (priority 900 merges it before that accessor).
 * After shutDown() RSLS still runs the task, as its pollTask does; Webcraft's own body would drop it.
 */
@Mixin(value = SoundEngineExecutor.class, priority = 900)
public abstract class MixinSoundExecutor {
   @Shadow
   private boolean shutdown;

   /** RSLS's sound-executor thread (26.3 desktop field SoundEngineExecutor.thread); read by ISoundExecutor. */
   private Thread thread;

   @Unique
   private static final Logger rsls$LOGGER = LoggerFactory.getLogger("RSLS");
   @Unique
   private static long rsls$ran;

   @Inject(method = "<init>", at = @At("RETURN"))
   private void rsls$bindThread(CallbackInfo ci) {
      this.thread = Thread.currentThread();
   }

   @Inject(method = "startUp", at = @At("RETURN"))
   private void rsls$rebindThread(CallbackInfo ci) {
      this.thread = Thread.currentThread();
   }

   @Inject(method = "execute", at = @At("HEAD"), cancellable = true)
   private void rsls$pollTask(Runnable task, CallbackInfo ci) {
      long n = ++rsls$ran;
      if (n == 1L || n == 100L || n == 10000L || n % 1000000L == 0L) {
         rsls$LOGGER.info("[R010] RSLS MixinSoundExecutor ran sound task #{} on {} (executor thread {}, shutdown={})",
            n, Thread.currentThread().getName(), this.thread == null ? "none" : this.thread.getName(), this.shutdown);
      }
      if (this.shutdown) {
         ci.cancel();
         task.run();
      }
   }
}
