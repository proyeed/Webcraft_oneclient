package traben.entity_texture_features.mixin.mixins;

import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.resources.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import traben.entity_texture_features.utils.ETFUtils2;

// Task B4 port to 26.3 RenderTypes. Same hook (swap the entity texture for its ETF variant at HEAD), on the entity
// render-type factories 26.3 still has. 26.3 removed entitySmoothCutout, entityDecal and entityNoOutline, folded
// entityCutoutNoCullZOffset(id, Z) into entityCutoutZOffset(id, Z) (already listed), dropped the boolean from
// entityTranslucentEmissive, and replaced itemEntityTranslucentCull and entityTranslucentCullItemTarget with
// entityTranslucentCull. The one-argument entityCutout/entityCutoutZOffset/entityTranslucent overloads call the
// (id, Z) ones, so only those are hooked, as in 26.2.
@Mixin(RenderTypes.class)
public abstract class MixinRenderLayer {
   @ModifyVariable(
      method = {
            "entitySolid",
            "eyes",
            "energySwirl",
            "entityCutoutCull",
            "entityCutout(Lnet/minecraft/resources/Identifier;Z)Lnet/minecraft/client/renderer/rendertype/RenderType;",
            "entityTranslucent(Lnet/minecraft/resources/Identifier;Z)Lnet/minecraft/client/renderer/rendertype/RenderType;",
            "entityTranslucentEmissive(Lnet/minecraft/resources/Identifier;)Lnet/minecraft/client/renderer/rendertype/RenderType;",
            "entityTranslucentCull(Lnet/minecraft/resources/Identifier;)Lnet/minecraft/client/renderer/rendertype/RenderType;",
            "armorCutoutNoCull",
            "entityShadow",
            "entityCutoutZOffset(Lnet/minecraft/resources/Identifier;Z)Lnet/minecraft/client/renderer/rendertype/RenderType;",
            "entityCutoutDissolve",
            "entitySolidZOffsetForward"
      },
      at = @At("HEAD"),
      index = 0,
      argsOnly = true
   )
   private static Identifier etf$mixinAllEntityLayers(Identifier value) {
      return ETFUtils2.getETFVariantNotNullForInjector(value);
   }
}
