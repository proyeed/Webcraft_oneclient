package org.polyfrost.overflowanimations.mixins.v1.rendering.items.flat;

import com.mojang.blaze3d.vertex.PoseStack.Pose;
import com.mojang.math.Axis;
import java.util.List;
import java.util.stream.Collectors;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.item.ItemStackRenderState.FoilType;
import net.minecraft.client.renderer.item.ItemStackRenderState.LayerRenderState;
import net.minecraft.client.resources.model.cuboid.ItemTransform;
import net.minecraft.client.resources.model.geometry.BakedQuad;
import net.minecraft.core.Direction;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Quaternionf;
import org.joml.Vector3fc;
import org.polyfrost.overflowanimations.OverflowAnimations;
import org.polyfrost.overflowanimations.config.OverflowAnimationsConfig;
import org.polyfrost.overflowanimations.util.ItemUtilKt;
import org.polyfrost.overflowanimations.util.enums.FishingRodVersionSetting;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3: SubmitNodeCollector.submitItem's quad argument (index 6) is an ItemQuads (all/solid/translucent)
// instead of a List<BakedQuad>; the same SOUTH-face filter is applied to each of the three lists. Glint (index 7) unchanged.
@Mixin(LayerRenderState.class)
public abstract class MixinItemStackRenderLayerState {
   @Shadow
   private ItemTransform itemTransform;
   @Shadow(aliases = "this$0")
   @Final
   ItemStackRenderState itemStackRenderState;
   @Shadow
   private boolean usesBlockLight;

   @ModifyArg(
      method = "submit",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/SubmitNodeCollector;submitItem(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/item/ItemDisplayContext;III[ILnet/minecraft/client/resources/model/geometry/ItemQuads;Lnet/minecraft/client/renderer/item/ItemStackRenderState$FoilType;)V"
      ),
      index = 6
   )
   private net.minecraft.client.resources.model.geometry.ItemQuads overflowanimations$itemDrops2D(net.minecraft.client.resources.model.geometry.ItemQuads quads) {
      return OverflowAnimations.isEnabled() && this.overflowanimations$isTransformationModeValid() && !this.usesBlockLight
         ? new net.minecraft.client.resources.model.geometry.ItemQuads(overflowanimations$south(quads.all()), overflowanimations$south(quads.solid()), overflowanimations$south(quads.translucent()))
         : quads;
   }

   @Unique
   private static List<BakedQuad> overflowanimations$south(List<BakedQuad> quads) {
      return quads.stream().filter(baked -> baked.direction() == Direction.SOUTH).collect(Collectors.toList());
   }

   @ModifyArg(
      method = "submit",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/client/renderer/SubmitNodeCollector;submitItem(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/item/ItemDisplayContext;III[ILnet/minecraft/client/resources/model/geometry/ItemQuads;Lnet/minecraft/client/renderer/item/ItemStackRenderState$FoilType;)V"
      ),
      index = 7
   )
   private FoilType overflowanimations$disableGlintOn2DItems(FoilType foilType) {
      boolean glintDropped = !OverflowAnimationsConfig.instance().items.glintOnItemDrops2D;
      boolean glintFramed = !OverflowAnimationsConfig.instance().items.glintOnItemFramed2D;
      return !OverflowAnimations.isEnabled()
            || !this.overflowanimations$isTransformationModeValid()
            || (!glintDropped || this.itemStackRenderState.displayContext != ItemDisplayContext.GROUND)
               && (!glintFramed || this.itemStackRenderState.displayContext != ItemDisplayContext.FIXED)
         ? foilType
         : FoilType.NONE;
   }

   @Inject(
      method = "applyTransform",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/client/resources/model/cuboid/ItemTransform;apply(ZLcom/mojang/blaze3d/vertex/PoseStack$Pose;)V")
   )
   private void overflowanimations$itemPositions(Pose localPose, CallbackInfo ci) {
      if (OverflowAnimations.isEnabled()) {
         ItemStack stack = ((org.polyfrost.overflowanimations.util.states.ItemUtilityRenderState)this.itemStackRenderState).overflowanimations$getItemStack();
         if (!stack.isEmpty()) {
            ItemDisplayContext itemDisplayContext = this.itemStackRenderState.displayContext;
            boolean isGui = itemDisplayContext == ItemDisplayContext.GUI;
            boolean isFirstPerson = itemDisplayContext == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
               || itemDisplayContext == ItemDisplayContext.FIRST_PERSON_RIGHT_HAND;
            boolean isThirdPerson = itemDisplayContext == ItemDisplayContext.THIRD_PERSON_LEFT_HAND
               || itemDisplayContext == ItemDisplayContext.THIRD_PERSON_RIGHT_HAND;
            ItemTransform transform = this.itemTransform;
            Vector3fc translation = transform.translation();
            Vector3fc rotation = transform.rotation();
            Vector3fc scale = transform.scale();
            float x = translation.x();
            float y = translation.y();
            float z = translation.z();
            if (OverflowAnimationsConfig.instance().items.fishingRodVersion != FishingRodVersionSetting.VANILLA
               && ItemUtilKt.isFishingRodItem(stack)
               && isFirstPerson) {
               int ordinal = OverflowAnimationsConfig.instance().items.fishingRodVersion.ordinal();
               if (ordinal <= FishingRodVersionSetting.V1_8.ordinal()) {
                  localPose.translate(0.070625F, 0.1F, 0.020625F);
               }

               localPose.translate(x, y, z);
               if (ordinal == FishingRodVersionSetting.V1_7.ordinal()) {
                  overflowanimations$rotate(localPose, Axis.YP.rotationDegrees(180.0F));
               }

               localPose.translate(-x, -y, -z);
            }

            if (OverflowAnimationsConfig.instance().items.thinBlockPositions && ItemUtilKt.isThinBlockItem(stack)) {
               if (isFirstPerson) {
                  localPose.translate(0.0F, -0.2625F, 0.0F);
               } else if (isThirdPerson) {
                  localPose.translate(0.0F, 0.0F, -0.125F);
               }
            }

            if (OverflowAnimationsConfig.instance().items.skullPosition && ItemUtilKt.isSkullBlock(stack) && isGui) {
               localPose.translate(x, y, z);
               overflowanimations$rotate(localPose, Axis.XP.rotationDegrees(rotation.z()));
               overflowanimations$rotate(localPose, Axis.YP.rotationDegrees(rotation.y()));
               overflowanimations$rotate(localPose, Axis.ZP.rotationDegrees(rotation.x()));
               localPose.scale(0.9F, 0.9F, 0.9F);
               localPose.scale(scale.x(), scale.y(), scale.z());
               overflowanimations$doInverseTransformations(localPose, translation, rotation, scale);
            }
         }
      }
   }

   @Unique
   private static void overflowanimations$rotate(Pose localPose, Quaternionf rotation) {
      localPose.rotate(rotation);
   }

   @Unique
   private static void overflowanimations$doInverseTransformations(Pose localPose, Vector3fc translation, Vector3fc rotation, Vector3fc scale) {
      localPose.scale(1.0F / scale.x(), 1.0F / scale.y(), 1.0F / scale.z());
      overflowanimations$rotate(localPose, Axis.ZP.rotationDegrees(-rotation.x()));
      overflowanimations$rotate(localPose, Axis.YP.rotationDegrees(-rotation.y()));
      overflowanimations$rotate(localPose, Axis.XP.rotationDegrees(-rotation.z()));
      localPose.translate(-translation.x(), -translation.y(), -translation.z());
   }

   @Unique
   private boolean overflowanimations$isTransformationModeValid() {
      boolean itemDrops2D = OverflowAnimationsConfig.instance().items.droppedItems2D.isOld();
      boolean itemFramed2D = OverflowAnimationsConfig.instance().items.itemFramed2D;
      return itemDrops2D && this.itemStackRenderState.displayContext == ItemDisplayContext.GROUND
         || itemFramed2D && this.itemStackRenderState.displayContext == ItemDisplayContext.FIXED;
   }
}
