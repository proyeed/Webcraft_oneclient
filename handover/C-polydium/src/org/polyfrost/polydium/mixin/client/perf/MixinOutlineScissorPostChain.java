package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinOutlineScissorPostChain for Webcraft (26.3).
// 26.2 PostChain.addToFrame built each internal target with new RenderTargetDescriptor(w, h, useDepth=true, clear, format);
// Polydium turned useDepth off for the entity-outline chain. 26.3 (vanilla and Webcraft) builds
// new RenderTargetDescriptor(w, h, TextureProperties color, TextureProperties depth) with depth = DEFAULT_DEPTH, and
// RenderTargetDescriptor.allocate() makes no depth texture when depth is null. So "no depth" is now depth = null
// for the outline chain; every other chain keeps DEFAULT_DEPTH.
import com.mojang.blaze3d.resource.RenderTargetDescriptor.TextureProperties;
import java.util.List;
import net.minecraft.client.renderer.PostChain;
import net.minecraft.client.renderer.PostPass;
import org.polyfrost.polydium.client.perf.OutlineScissor;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(PostChain.class)
public abstract class MixinOutlineScissorPostChain implements OutlineScissor.Passes {
   @Shadow
   @Final
   private List<PostPass> passes;

   @Override
   public List<PostPass> polydium$passes() {
      return this.passes;
   }

   @ModifyArg(
      method = "addToFrame",
      at = @At(
         value = "INVOKE",
         target = "Lcom/mojang/blaze3d/resource/RenderTargetDescriptor;<init>(IILcom/mojang/blaze3d/resource/RenderTargetDescriptor$TextureProperties;Lcom/mojang/blaze3d/resource/RenderTargetDescriptor$TextureProperties;)V"
      ),
      index = 3
   )
   private TextureProperties polydium$dropOutlineDepth(TextureProperties depth) {
      return OutlineScissor.isOutlineChain((PostChain)(Object)this) ? null : depth;
   }
}
