package org.codeberg.zenxarch.fastnoise.mixin.perf.noise;

// W port (26.2 -> 26.3) of zfastnoise "perf.noise: replace populateNoise with optimized implementation".
// 26.2 (zfastnoise): in NoiseBasedChunkGenerator.fillFromNoise's lambda the per-section acquire() and the Set.add
// of the sections to release were cancelled, and doFill was wrapped: for a fresh (all single-value) chunk of the
// plain NoiseBasedChunkGenerator with a non-air default block, FastNoiseGen walked the noise and wrote each section
// as raw 4-bit palette indices (FastChunkSection/BlockCountingPalettedContainer), then fixed block counts and the
// WG heightmaps once at the end, instead of LevelChunkSection.setBlockState per block.
// 26.3: the lambda is lambda$buildTerrain$0 (same acquire()/Set.add calls), doFill(NoiseChunk, ChunkAccess) samples
// the whole final-density volume into a buffer (DensityVolume) and walks it top-down per column, calling the aquifer
// (with Webcraft's strip Voronoi prepare) and setBlockState(x, y&15, z, state, false) per non-air block.
// This port: the two redirects are the same as zfastnoise's (the sections are never acquired, so nothing is released).
// The doFill wrap keeps 26.3/Webcraft's exact sampling, aquifer, fluid picker, heightmap and post-processing code in
// the same order, and replaces only the block writes with zfastnoise's scheme: each section collects palette indices
// in an int[4096] with a small linear palette (index 0 = air), then the section's container data is built in one step
// (PalettedContainer.unpack of a 4-bit packed storage, the same path chunk loading uses) and recalcBlockCounts() runs
// once. A section with more than 16 distinct states (or a 26.3 strategy that rejects the 4-bit layout) is written with
// vanilla setBlockState from the collected indices, so the blocks are the same in every case.
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import java.util.Arrays;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.function.Supplier;
import java.util.stream.LongStream;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos.MutableBlockPos;
import net.minecraft.core.Holder;
import net.minecraft.util.SimpleBitStorage;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.PalettedContainer;
import net.minecraft.world.level.chunk.PalettedContainerRO;
import net.minecraft.world.level.levelgen.Aquifer;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseChunk;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(NoiseBasedChunkGenerator.class)
public abstract class NoiseChunkGeneratorMixin {
   private static final String LAMBDA = "lambda$buildTerrain$0(Lnet/minecraft/world/level/chunk/ChunkAccess;Lnet/minecraft/world/level/StructureManager;Lnet/minecraft/world/level/levelgen/blending/Blender;Lnet/minecraft/world/level/levelgen/RandomState;Lnet/minecraft/world/level/levelgen/NoiseSettings;Lnet/minecraft/world/level/biome/BiomeManager;Ljava/util/Set;Lnet/minecraft/server/level/WorldGenRegion;)Lnet/minecraft/world/level/chunk/ChunkAccess;";

   @Shadow
   @Final
   private Holder<NoiseGeneratorSettings> settings;
   @Shadow
   @Final
   private Supplier<Aquifer.FluidPicker> globalFluidPicker;

   @Redirect(method = LAMBDA, at = @At(target = "Lnet/minecraft/world/level/chunk/LevelChunkSection;acquire()V", value = "INVOKE"))
   private void zenxarch$cancelLocking(LevelChunkSection section) {
   }

   @Redirect(method = LAMBDA, at = @At(target = "Ljava/util/Set;add(Ljava/lang/Object;)Z", value = "INVOKE"))
   private boolean zenxarch$cancelSetAdd(Set<?> set, Object unused) {
      return false;
   }

   @WrapMethod(method = "doFill(Lnet/minecraft/world/level/levelgen/NoiseChunk;Lnet/minecraft/world/level/chunk/ChunkAccess;)V")
   private void zenxarch$populateNoise(NoiseChunk noiseChunk, ChunkAccess chunk, Operation<Void> op) {
      BlockState defaultBlock = this.settings.value().defaultBlock();
      if (!SharedConstants.DEBUG_AQUIFERS && !defaultBlock.isAir() && !chunk.isUpgrading() && zenxarch$isEmpty(chunk)) {
         this.zenxarch$fastFill(noiseChunk, chunk, defaultBlock);
      } else {
         op.call(noiseChunk, chunk);
      }
   }

   private static boolean zenxarch$isEmpty(ChunkAccess chunk) {
      for (LevelChunkSection section : chunk.getSections()) {
         if (section.getStates().bitsPerEntry() != 0 || !section.hasOnlyAir()) return false;
      }
      return true;
   }

   /** 26.3 doFill with zfastnoise's section writes (see header). Everything but the block write is 26.3's code. */
   private void zenxarch$fastFill(NoiseChunk noiseChunk, ChunkAccess chunk, BlockState defaultBlock) {
      final BlockState AIR = Blocks.AIR.defaultBlockState();
      Heightmap oceanFloor = chunk.getOrCreateHeightmapUnprimed(Heightmap.Types.OCEAN_FLOOR_WG);
      Heightmap worldSurface = chunk.getOrCreateHeightmapUnprimed(Heightmap.Types.WORLD_SURFACE_WG);
      Aquifer aquifer = noiseChunk.aquifer();
      MutableBlockPos blockPos = new MutableBlockPos();
      DensityVolume volume = noiseChunk.volume();
      NoiseGeneratorSettings generatorSettings = this.settings.value();
      int airAboveY = SharedConstants.DEBUG_DISABLE_FLUID_GENERATION ? Integer.MIN_VALUE : Math.max(generatorSettings.seaLevel(), -54);
      Aquifer.FluidPicker fluidPicker = this.globalFluidPicker.get();
      Aquifer.NoiseBasedAquifer nba = aquifer instanceof Aquifer.NoiseBasedAquifer a ? a : null;
      int skipSamplingAboveY = nba != null ? nba.web263SkipSamplingAboveY() : Integer.MIN_VALUE;
      int minSectionY = chunk.getMinSectionY();
      int sizeX = volume.sizeX();
      int sizeY = volume.sizeY();
      int sizeZ = volume.sizeZ();
      int minBlockY = volume.minBlockY();
      int stepBlockY = volume.stepBlockY();
      int topBlockY = minBlockY + (sizeY - 1) * stepBlockY;
      LevelChunkSection[] sections = chunk.getSections();
      int[][] indices = new int[sections.length][];
      BlockState[][] palettes = new BlockState[sections.length][];
      int[] paletteSizes = new int[sections.length];
      DensitySampler.Bound finalDensity = noiseChunk.cachingSamplers().get(generatorSettings.noiseRouter().finalDensity());

      try (ScopedDensityBuffer densityBuffer = finalDensity.sampleVolume(volume)) {
         Aquifer.NoiseBasedAquifer simdAquifer = Aquifer.SimdHooks.voronoiHook != null
               && nba != null && volume.stepBlockX() == 1 && stepBlockY == 1 && volume.stepBlockZ() == 1 && sizeZ > 0
            ? nba : null;
         int zStripEnd = -1;
         try {
            for (int z = 0; z < sizeZ; z++) {
               if (simdAquifer != null && z > zStripEnd) {
                  int zAnchor = Aquifer.NoiseBasedAquifer.web263GridZ(volume.blockZ(z) + -5);
                  int end = z;
                  while (end + 1 < sizeZ && Aquifer.NoiseBasedAquifer.web263GridZ(volume.blockZ(end + 1) + -5) == zAnchor) {
                     end++;
                  }
                  zStripEnd = end;
                  simdAquifer.web263PrepareStripVoronoi(densityBuffer, volume, z, zStripEnd);
               }
               int blockZ = volume.blockZ(z);
               for (int x = 0; x < sizeX; x++) {
                  int blockX = volume.blockX(x);
                  int colBase = volume.indexUnchecked(x, 0, z);
                  boolean oceanFloorDone = false;
                  boolean worldSurfaceDone = false;
                  int y = sizeY - 1;
                  for (int blockY = topBlockY; y >= 0; blockY -= stepBlockY, y--) {
                     float density = densityBuffer.get(colBase + y);
                     BlockState state;
                     boolean scheduleFluid;
                     if (density > 0.0F) {
                        state = defaultBlock;
                        scheduleFluid = false;
                     } else if (nba != null && blockY <= skipSamplingAboveY) {
                        state = aquifer.computeSubstance(blockX, blockY, blockZ, density);
                        if (state == null) {
                           state = defaultBlock;
                           scheduleFluid = false;
                        } else {
                           scheduleFluid = aquifer.shouldScheduleFluidUpdate();
                        }
                     } else {
                        if (blockY >= airAboveY) {
                           continue;
                        }
                        state = fluidPicker.computeFluid(blockX, blockY, blockZ).at(blockY);
                        scheduleFluid = false;
                     }
                     if (state != AIR) {
                        int si = (blockY >> 4) - minSectionY;
                        int[] idx = indices[si];
                        BlockState[] pal = palettes[si];
                        if (idx == null) {
                           idx = indices[si] = new int[4096];
                           pal = palettes[si] = new BlockState[16];
                           pal[0] = AIR;
                           paletteSizes[si] = 1;
                        }
                        int n = paletteSizes[si];
                        int id = 1;
                        while (id < n && pal[id] != state) id++;
                        if (id == n) {
                           if (n == pal.length) pal = palettes[si] = Arrays.copyOf(pal, n * 2);
                           pal[n] = state;
                           paletteSizes[si] = n + 1;
                        }
                        idx[(blockY & 15) << 8 | z << 4 | x] = id;
                        if (!oceanFloorDone && oceanFloor.update(x, blockY, z, state)) {
                           oceanFloorDone = true;
                        }
                        if (!worldSurfaceDone && worldSurface.update(x, blockY, z, state)) {
                           worldSurfaceDone = true;
                        }
                        if (scheduleFluid && !state.getFluidState().isEmpty()) {
                           blockPos.set(blockX, blockY, blockZ);
                           chunk.markPosForPostProcessing(blockPos);
                        }
                     }
                  }
               }
            }
         } finally {
            if (simdAquifer != null) {
               simdAquifer.web263ClearStripVoronoi();
            }
         }
      }
      for (int si = 0; si < sections.length; si++) {
         if (indices[si] != null) zenxarch$writeSection(sections[si], indices[si], palettes[si], paletteSizes[si]);
      }
   }

   @SuppressWarnings("unchecked")
   private static void zenxarch$writeSection(LevelChunkSection section, int[] idx, BlockState[] pal, int size) {
      PalettedContainer<BlockState> states = section.getStates();
      if (size <= 16) {
         List<BlockState> palette = Arrays.asList(Arrays.copyOf(pal, size));
         SimpleBitStorage storage = new SimpleBitStorage(4, 4096, idx);
         var result = PalettedContainer.unpack(states.strategy, new PalettedContainerRO.PackedData<>(palette, Optional.of(LongStream.of(storage.getRaw())), 4));
         if (result.result().isPresent()) {
            states.data = result.result().get().data;
            section.recalcBlockCounts();
            return;
         }
      }
      for (int i = 0; i < 4096; i++) {
         if (idx[i] != 0) section.setBlockState(i & 15, i >> 8, (i >> 4) & 15, pal[idx[i]], false);
      }
   }
}
