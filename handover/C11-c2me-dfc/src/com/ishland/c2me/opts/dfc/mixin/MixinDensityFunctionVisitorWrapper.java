package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinDensityFunctionVisitorWrapper. 26.2 target:
// DensityFunction$1RecursiveVisitor, the wrapper visitor that DensityFunction.mapAll applied recursively; the mixin
// passed C2ME's blending flag and compiled-entry dedupe through it to the visitor it wrapped. 26.3 target:
// DensityFunctionCompiler$1, the recursive rewrite rule 26.3 runs over every function it compiles (inline references,
// dedupe each CacheFunction into one PreparedCache per input, rewrite the children). Blending: this rule runs once per
// RandomState, for every chunk, and 26.3 applies blending per chunk through SamplerContext fields (Blender.CONTEXT_KEY),
// so the rule itself never blends. c2me$visitIfAbsent: the function this rule resolves a requested one to, through the
// compiler's own dedupe (the rule's rewrite).
import com.ishland.c2me.opts.dfc.common.ducks.IBlendingAwareVisitor;
import com.ishland.c2me.opts.dfc.common.ducks.ICompiledCachingAwareVisitor;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DfRewriteRule;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(targets = "net/minecraft/world/level/levelgen/densityfunction/DensityFunctionCompiler$1")
public abstract class MixinDensityFunctionVisitorWrapper implements IBlendingAwareVisitor, ICompiledCachingAwareVisitor {
   @Override
   public boolean c2me$isBlendingEnabled() {
      return false;
   }

   @Override
   public DensityFunction c2me$visitIfAbsent(DensityFunction function) {
      return ((DfRewriteRule) (Object) this).rewrite(function);
   }
}
