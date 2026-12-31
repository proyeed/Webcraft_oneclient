package org.embeddedt.modernfix.util;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;
import net.minecraft.server.packs.resources.PreparableReloadListener;

// DEBUG ONLY (B4 diagnosis, never delivered): ModernFix's wrapper with prints around reload().
public class NamedPreparableResourceListener implements PreparableReloadListener {
   private final PreparableReloadListener delegate;

   public NamedPreparableResourceListener(PreparableReloadListener delegate) {
      this.delegate = delegate;
      System.err.println("[mods] [b4-diag] wrap " + delegate.getClass().getName());
   }

   public CompletableFuture<Void> reload(PreparableReloadListener.SharedState sharedState, Executor executor, PreparableReloadListener.PreparationBarrier barrier, Executor applyExecutor) {
      String n = delegate.getClass().getName();
      System.err.println("[mods] [b4-diag] reload start " + n);
      CompletableFuture<Void> f = this.delegate.reload(sharedState, executor, barrier, applyExecutor);
      System.err.println("[mods] [b4-diag] reload returned " + n + " done=" + (f == null ? "null" : String.valueOf(f.isDone())));
      if (f != null) f.whenComplete((v, t) -> System.err.println("[mods] [b4-diag] reload complete " + n + (t != null ? " error " + t : "")));
      return f;
   }

   public void prepareSharedState(PreparableReloadListener.SharedState sharedState) {
      this.delegate.prepareSharedState(sharedState);
   }

   public String getName() {
      return this.delegate.getName() + " [" + this.delegate.getClass().getName() + "]";
   }
}
