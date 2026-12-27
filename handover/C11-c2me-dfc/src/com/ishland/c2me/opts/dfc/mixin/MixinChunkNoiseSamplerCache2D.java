package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinChunkNoiseSamplerCache2D. 26.2 target: NoiseChunk$Cache2D (the
// per-chunk "cache_2d" wrapper; the mixin only gave it IFastCacheLike, no injector). 26.3: a cache is deduplicated once
// per RandomState into DensityFunctionCompiler$PreparedCache (cache id, input range, input domain axes, the compiled
// CachingDensitySampler); that record is the cache as the compiled tree sees it, so it carries the duck. A cache whose
// input does not vary with Y (domainAxes without AXIS_Y) is what 26.2 called cache_2d; any other cache is cache_once.
// delegate = the compiled caching sampler; withDelegate = the same prepared cache around another sampler.
import com.ishland.c2me.opts.dfc.common.ducks.IFastCacheLike;
import net.minecraft.util.Interval;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunctionCompiler;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(targets = "net/minecraft/world/level/levelgen/densityfunction/DensityFunctionCompiler$PreparedCache")
public abstract class MixinChunkNoiseSamplerCache2D implements IFastCacheLike {
   @Shadow
   @Final
   private int id;
   @Shadow
   @Final
   private Interval range;
   @Shadow
   @Final
   private int domainAxes;
   @Shadow
   @Final
   private DensitySampler cachingSampler;

   @Override
   public boolean c2me$isActualCache() {
      return true;
   }

   @Override
   public String c2me$describeCacheLike() {
      return (this.domainAxes & DensityFunction.AXIS_Y) == 0 ? "cache_2d" : "cache_once";
   }

   @Override
   public Object c2me$getDelegate() {
      return this.cachingSampler;
   }

   @Override
   public Object c2me$withDelegate(Object delegate) {
      return new DensityFunctionCompiler.PreparedCache(this.id, this.range, this.domainAxes, (DensitySampler) delegate);
   }
}
