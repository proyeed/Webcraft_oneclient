package com.ishland.c2me.base.mixin.access;

// C11 port (26.2 -> 26.3) of C2ME base access.IDensityFunctionTypesEndIslands. 26.2 target:
// DensityFunctions$EndIslandDensityFunction.islandNoise. 26.3: the SimplexNoise is built in
// EndIslandFunction.compileSampler and held by EndIslandFunction$Sampler.islandNoise (same type). Same method.
import net.minecraft.world.level.levelgen.synth.SimplexNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(targets = "net/minecraft/world/level/levelgen/densityfunction/generator/EndIslandFunction$Sampler")
public interface IDensityFunctionTypesEndIslands {
   @Accessor("islandNoise")
   SimplexNoise getSampler();
}
