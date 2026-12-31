package org.polyfrost.overflowanimations.mixins.v1.rendering.fog;

import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.llamalad7.mixinextras.sugar.Local;
import net.minecraft.client.Camera;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.fog.environment.WaterFogEnvironment;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import net.minecraft.world.item.enchantment.Enchantments;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B4 port to 26.3: getBaseColor returns a Vector3fc (26.2: packed ARGB int). Same old water colour
// (0.02+v, 0.02+v, 0.2+v; v = respiration * 0.2, *0.9 with water breathing) as an RGB vector.
@Mixin(WaterFogEnvironment.class)
public abstract class MixinWaterFogEnvironment_OldWaterColor {
   @ModifyReturnValue(method = "getBaseColor", at = @At("RETURN"))
   private Vector3fc overflowanimations$oldWaterFogColor(
      Vector3fc original, @Local(argsOnly = true, name = "camera") Camera camera, @Local(argsOnly = true, name = "level") ClientLevel level
   ) {
      if (OverflowAnimations.isEnabled() && OverflowAnimationsConfig.instance().other.oldWaterColorFog) {
         float value = 0.0F;
         if (camera.entity() instanceof LivingEntity livingEntity) {
            value = EnchantmentHelper.getEnchantmentLevel(level.registryAccess().getOrThrow(Enchantments.RESPIRATION), livingEntity) * 0.2F;
            if (livingEntity.hasEffect(MobEffects.WATER_BREATHING)) {
               value *= 0.9F;
            }
         }
         return new Vector3f(0.02F + value, 0.02F + value, 0.2F + value);
      }
      return original;
   }
}
