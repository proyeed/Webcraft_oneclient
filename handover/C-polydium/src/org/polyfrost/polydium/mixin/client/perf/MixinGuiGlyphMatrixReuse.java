package org.polyfrost.polydium.mixin.client.perf;

// Task C port of Polydium 1.4.25 MixinGuiGlyphMatrixReuse for Webcraft (26.3).
// 26.2 GlyphRenderState.buildVertices built `new Matrix4f().mul(pose)` per glyph; Polydium swapped the NEW
// for a reused scratch matrix. Webcraft's port of buildVertices has no NEW any more: it calls
// `Matrix4f.identity()` on a static scratch matrix and multiplies by the pose. The same job (one reused,
// reset matrix per glyph) is done by wrapping that identity() call and handing back Polydium's scratch.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.minecraft.client.renderer.state.gui.GlyphRenderState;
import org.joml.Matrix4f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(GlyphRenderState.class)
public class MixinGuiGlyphMatrixReuse {
   @Unique
   private static final Matrix4f POLYDIUM_SCRATCH = new Matrix4f();

   @WrapOperation(method = "buildVertices", at = @At(value = "INVOKE", target = "Lorg/joml/Matrix4f;identity()Lorg/joml/Matrix4f;"))
   private Matrix4f polydium$reuseMatrix(Matrix4f instance, Operation<Matrix4f> original) {
      return POLYDIUM_SCRATCH.identity();
   }
}
