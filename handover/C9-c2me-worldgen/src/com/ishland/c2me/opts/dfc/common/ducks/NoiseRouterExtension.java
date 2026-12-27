package com.ishland.c2me.opts.dfc.common.ducks;

// C9 port (26.2 -> 26.3): the density function type moved to net.minecraft.world.level.levelgen.densityfunction
// in 26.3 (26.2: net.minecraft.world.level.levelgen.DensityFunction). Same four methods.
import net.minecraft.world.level.levelgen.NoiseRouter;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;

public interface NoiseRouterExtension {
   DensityFunction c2me$getFinalFinalDensity();

   void c2me$setFinalFinalDensity(DensityFunction densityFunction);

   void c2me$setOriginalNoiseRouter(NoiseRouter originalNoiseRouter);

   NoiseRouter c2me$getOriginalNoiseRouter();
}