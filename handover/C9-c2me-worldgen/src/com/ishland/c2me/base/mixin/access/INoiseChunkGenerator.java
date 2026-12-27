package com.ishland.c2me.base.mixin.access;

// C9 port (26.2 -> 26.3): 26.3 NoiseBasedChunkGenerator.createNoiseChunk takes the chunk's NoiseSettings as a 5th argument.
import java.util.function.Supplier;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.Aquifer.FluidPicker;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseChunk;
import net.minecraft.world.level.levelgen.NoiseSettings;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(NoiseBasedChunkGenerator.class)
public interface INoiseChunkGenerator {
   @Invoker("createNoiseChunk")
   NoiseChunk invokeCreateChunkNoiseSampler(ChunkAccess chunk, StructureManager structures, Blender blender, RandomState randomState, NoiseSettings noiseSettings);

   @Accessor("globalFluidPicker")
   Supplier<FluidPicker> getFluidLevelSampler();
}