package net.mehvahdjukaar.polytone.mixins;

import com.mojang.blaze3d.vertex.PoseStack;
import net.mehvahdjukaar.polytone.Polytone;
import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.SubmitNodeStorage;
import net.minecraft.client.renderer.entity.state.EntityRenderState;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.texture.UvMapping;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3: submitModel(model, state, pose, renderType, int, int, int, UvMapping, int) (26.2: ...,
// TextureAtlasSprite, int, CrumblingOverlay). Same HEAD hook into Polytone's entity modifiers.
@Mixin(SubmitNodeStorage.class)
public class SubmitNodeStorageMixin {
   @SuppressWarnings({"rawtypes", "unchecked"})
   @Inject(method = "submitModel", at = @At("HEAD"))
   private <S> void polytone$onSubmitModel(Model<? super S> model, S object, PoseStack poseStack, RenderType renderType, int i, int j, int k, UvMapping uvMapping, int l, CallbackInfo ci) {
      if (object instanceof EntityRenderState state) {
         Polytone.ENTITY_MODIFIERS.onEntityRender((Model) model, poseStack, state);
      }
   }
}
