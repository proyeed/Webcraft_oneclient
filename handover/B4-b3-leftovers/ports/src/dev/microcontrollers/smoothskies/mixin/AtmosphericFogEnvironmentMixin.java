package dev.microcontrollers.smoothskies.mixin;

import com.llamalad7.mixinextras.expression.Definition;
import com.llamalad7.mixinextras.expression.Definitions;
import com.llamalad7.mixinextras.expression.Expression;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.llamalad7.mixinextras.sugar.Local;
import dev.microcontrollers.smoothskies.config.SmoothConfig;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.fog.environment.AtmosphericFogEnvironment;
import net.minecraft.world.level.dimension.DimensionType.Skybox;
import org.joml.Vector3fc;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

// Task B3 port to 26.3: getBaseColor now works on Vector3fc colours (fogColor, skyColor) and
// ARGB.srgbLerp(F, Vector3fc, Vector3fc); applyWeatherDarken is (Vector3fc, F, F)Vector3fc. Same logic.
@Mixin(AtmosphericFogEnvironment.class)
public class AtmosphericFogEnvironmentMixin {
   @ModifyExpressionValue(method = "getBaseColor", at = @At("MIXINEXTRAS:EXPRESSION"))
   @Definitions(
      {
            @Definition(id = "srgbLerp", method = "Lnet/minecraft/util/ARGB;srgbLerp(FLorg/joml/Vector3fc;Lorg/joml/Vector3fc;)Lorg/joml/Vector3fc;"),
            @Definition(id = "skyColorMixFactor", local = @Local(type = float.class, name = "skyColorMixFactor")),
            @Definition(id = "fogColor", local = @Local(type = Vector3fc.class, name = "fogColor"))
      }
   )
   @Expression("srgbLerp(skyColorMixFactor, @(fogColor), ?)")
   private Vector3fc ignoreFogColor(Vector3fc original, @Local(name = "level", argsOnly = true) ClientLevel level, @Local(name = "skyColor") Vector3fc skyColor) {
      return ((SmoothConfig)SmoothConfig.CONFIG.instance()).clearSkies && level.dimensionType().skybox() == Skybox.OVERWORLD ? skyColor : original;
   }

   @WrapOperation(
      method = "getBaseColor",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/renderer/fog/environment/AtmosphericFogEnvironment;applyWeatherDarken(Lorg/joml/Vector3fc;FF)Lorg/joml/Vector3fc;")
   )
   private Vector3fc preventWeatherDarken(Vector3fc color, float rainLevel, float thunderLevel, Operation<Vector3fc> original) {
      return ((SmoothConfig)SmoothConfig.CONFIG.instance()).clearSkies ? color : original.call(color, rainLevel, thunderLevel);
   }
}
