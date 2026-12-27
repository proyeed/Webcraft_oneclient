package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinDFTWrapping. 26.2 target: DensityFunctions$Marker, the definition-level
// cache / interpolation marker (type + wrapped function); the mixin made it IFastCacheLike and overwrote mapAll so the
// copy is rebuilt through c2me$withDelegate. 26.3 target: CacheFunction, the definition-level cache marker ("cache"
// replaces 26.2's cache_2d / cache_once / flat_cache / cache_all_in_cell markers), and 26.3's mapAll is
// rewriteChildren(DfRewriteRule). The overwrite rebuilds through c2me$withDelegate as 26.2 did (unchanged input ->
// the same instance, as 26.3's own body).
import com.ishland.c2me.opts.dfc.common.ducks.IFastCacheLike;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DfRewriteRule;
import net.minecraft.world.level.levelgen.densityfunction.op.CacheFunction;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(CacheFunction.class)
public abstract class MixinDFTWrapping implements IFastCacheLike {
   @Shadow
   @Final
   private DensityFunction input;

   @Override
   public boolean c2me$isActualCache() {
      return true;
   }

   @Override
   public String c2me$describeCacheLike() {
      return "wrapping, cache";
   }

   @Override
   public Object c2me$getDelegate() {
      return this.input;
   }

   @Override
   public Object c2me$withDelegate(Object delegate) {
      return new CacheFunction((DensityFunction) delegate);
   }

   /**
    * @author ishland (C2ME), C11 26.3 port
    * @reason rebuild through C2ME's withDelegate (26.2: mapAll)
    */
   @Overwrite
   public DensityFunction rewriteChildren(DfRewriteRule rule) {
      DensityFunction rewritten = rule.rewrite(this.input);
      return rewritten == this.input ? (DensityFunction) (Object) this : (DensityFunction) this.c2me$withDelegate(rewritten);
   }
}
