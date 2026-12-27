package com.ishland.c2me.opts.dfc.mixin;

// C9 port (26.2 -> 26.3). 26.2: every chunk mapped the RandomState's router through a visitor (NoiseRouter.mapAll),
// and postApply copied C2ME's two extension values onto the mapped copy: the "final final density"
// (finalDensity + beardifier, which C2ME's RandomState hook compiled) and the router before compilation.
// 26.3: a NoiseRouter is never mapped or copied (there is no mapAll; RandomState keeps the one router and binds
// compiled samplers per chunk through samplersWithContext), so every router is built once, by its record constructor.
// The handler therefore runs at the end of that constructor and gives the router the values postApply gave the 26.2
// copy: 26.3's finalDensity already includes the beardifier term (NoiseRouterData adds DensityFunctions.beardifier()),
// so it is C2ME's final final density, and the router is its own uncompiled original (26.3 compiles on demand in
// DensityFunctionCompiler and never replaces the router). Values a C2ME caller sets later are kept.
import com.ishland.c2me.opts.dfc.common.ducks.NoiseRouterExtension;
import net.minecraft.world.level.levelgen.NoiseRouter;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(NoiseRouter.class)
public class MixinNoiseRouter implements NoiseRouterExtension {
   @Shadow @Final private DensityFunction finalDensity;
   @Unique private DensityFunction c2me$finalFinalDensity;
   @Unique private NoiseRouter c2me$originalNoiseRouter;

   @Override
   public DensityFunction c2me$getFinalFinalDensity() {
      return this.c2me$finalFinalDensity;
   }

   @Override
   public void c2me$setFinalFinalDensity(DensityFunction densityFunction) {
      this.c2me$finalFinalDensity = densityFunction;
   }

   @Unique
   @Override
   public void c2me$setOriginalNoiseRouter(NoiseRouter originalNoiseRouter) {
      this.c2me$originalNoiseRouter = originalNoiseRouter;
   }

   @Unique
   @Override
   public NoiseRouter c2me$getOriginalNoiseRouter() {
      return this.c2me$originalNoiseRouter;
   }

   @Inject(method = "<init>", at = @At("RETURN"))
   private void postApply(DensityFunction temperature, DensityFunction vegetation, DensityFunction continents, DensityFunction erosion,
                          DensityFunction depth, DensityFunction ridges, DensityFunction chunkSurfaceLevel, DensityFunction finalDensity,
                          CallbackInfo ci) {
      if (this.c2me$finalFinalDensity == null) {
         this.c2me$finalFinalDensity = this.finalDensity;
      }
      if (this.c2me$originalNoiseRouter == null) {
         this.c2me$originalNoiseRouter = (NoiseRouter) (Object) this;
      }
   }
}