package dev.isxander.debugify.client.mixins.basic.mc118740;

import com.mojang.authlib.GameProfile;
import dev.isxander.debugify.client.helpers.mc118740.LocalPlayerDuck;
import dev.isxander.debugify.fixes.BugFix;
import dev.isxander.debugify.fixes.FixCategory;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.component.SwingAnimation;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

// Task B4 port to 26.3: 26.2 LocalPlayer overrode swing(InteractionHand) and the fix reset its visual attack ticker at
// that method's HEAD. 26.3 LocalPlayer has no swing of its own (the swing is LivingEntity.swing(hand, SwingAnimation,
// boolean), inherited), so there is no LocalPlayer method to inject into. The mixin adds the override instead: reset the
// ticker, then the inherited swing, the same order as the 26.2 HEAD inject.
@BugFix(
   id = "MC-118740",
   category = FixCategory.BASIC,
   env = BugFix.Env.CLIENT,
   modConflicts = "moulberrystweaks",
   description = "Performing any right-click action silently resets the attack cooldown"
)
@Mixin(LocalPlayer.class)
public abstract class LocalPlayerMixin extends Player implements LocalPlayerDuck {
   @Unique
   private int visualAttackStrengthTicker = 0;

   public LocalPlayerMixin(Level level, GameProfile gameProfile) {
      super(level, gameProfile);
   }

   @Override
   public boolean swing(InteractionHand hand, SwingAnimation animation, boolean force) {
      this.visualAttackStrengthTicker = 0;
      return super.swing(hand, animation, force);
   }

   @Override
   public float debugify$getVisualAttackStrengthScale(float partialTick) {
      return Mth.clamp((this.visualAttackStrengthTicker + partialTick) / this.getCurrentItemAttackStrengthDelay(), 0.0F, 1.0F);
   }

   @Override
   public void debugify$resetVisualAttackStrengthScale() {
      this.visualAttackStrengthTicker = 0;
   }

   @Override
   public void debugify$incrementVisualAttackStrengthScale() {
      this.visualAttackStrengthTicker++;
   }
}
