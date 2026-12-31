package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinInitialScreensProfile for Webcraft (26.3).
// 26.2: Gui.addInitialScreens called minecraft.getProfileResult(), which joined the profile future and so blocked
// the first screen until the session profile was fetched; Polydium wrapped that call and used
// profileFuture.getNow(null) instead (when PolydiumToggles.initialScreensProfile is on).
// Webcraft: (1) any transformed Gui.addInitialScreens is refused at run time ("Minecraft.multiplayerBan is not for
// mods": the method also reads the ban details), which made the whole first resource reload fail and left the
// menus without buttons; (2) Webcraft moved the "profile only if fetched" rule into Minecraft.getProfileResult()
// itself (isDone ? join : null). So the hook now sits on getProfileResult: with the toggle on it answers
// profileFuture.getNow(null) (exceptional completion -> null, as Webcraft's body does), otherwise the original runs.
// addInitialScreens is its only caller during start-up, as in 26.2.
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.mojang.authlib.services.ProfileResult;
import java.util.concurrent.CompletableFuture;
import net.minecraft.client.Minecraft;
import org.polyfrost.polydium.client.PolydiumToggles;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(Minecraft.class)
public abstract class MixinInitialScreensProfile {
   @Shadow
   @Final
   private CompletableFuture<ProfileResult> profileFuture;

   @WrapMethod(method = "getProfileResult")
   private ProfileResult polydium$profileIfFetched(Operation<ProfileResult> original) {
      if (!PolydiumToggles.initialScreensProfile) {
         return (ProfileResult)original.call(new Object[0]);
      }
      try {
         return this.profileFuture.getNow(null);
      } catch (RuntimeException e) {
         return null;
      }
   }
}
