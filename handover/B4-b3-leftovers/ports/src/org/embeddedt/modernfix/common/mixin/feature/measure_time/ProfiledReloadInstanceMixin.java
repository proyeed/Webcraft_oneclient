package org.embeddedt.modernfix.common.mixin.feature.measure_time;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.server.packs.resources.PreparableReloadListener;
import net.minecraft.server.packs.resources.ProfiledReloadInstance;
import net.minecraft.server.packs.resources.ProfiledReloadInstance.State;
import org.embeddedt.modernfix.util.NamedPreparableResourceListener;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

// Task B4 port to 26.3 (Webcraft). 26.3 ProfiledReloadInstance.of(manager, listeners, ...) does
// `new ProfiledReloadInstance(listeners)` and then `startTasks(..., listeners, ...)` with its own copy of the list.
// The mod wrapped the list at the constructor's HEAD, so SimpleReloadInstance.preparingListeners held the
// NamedPreparableResourceListener wrappers while startTasks ran (and its barriers removed) the unwrapped listeners:
// the set never emptied, allPreparations never completed, and the reload hung on the loading screen. Desktop never
// reaches this path (it is profiled only with debug logging); Webcraft's logger reports debug enabled, so every
// reload is a ProfiledReloadInstance. The same wrapping now happens at the HEAD of `of`, so the constructor and
// startTasks get the same wrapped list, and the profiler shows the listener class names, as the mod intends.
@Mixin(ProfiledReloadInstance.class)
public class ProfiledReloadInstanceMixin {
   @ModifyVariable(method = "of", at = @At("HEAD"), argsOnly = true, ordinal = 0)
   private static List<PreparableReloadListener> getWrappedListeners(List<PreparableReloadListener> listeners) {
      List<PreparableReloadListener> newList = new ArrayList<>(listeners.size());

      for (PreparableReloadListener listener : listeners) {
         String className = listener.getClass().getName();
         if (!className.startsWith("net.minecraftforge.") && !className.startsWith("net.neoforged.") && !className.startsWith("net.fabricmc.")) {
            newList.add(new NamedPreparableResourceListener(listener));
         } else {
            newList.add(listener);
         }
      }

      return newList;
   }

   @ModifyVariable(method = "finish", ordinal = 0, argsOnly = true, at = @At("HEAD"))
   private List<State> sortStates(List<State> datapoints) {
      datapoints = new ArrayList<>(datapoints);
      datapoints.sort(Comparator.<State>comparingLong(s -> s.preparationNanos().get() + s.reloadNanos().get()).reversed());
      return datapoints;
   }
}
