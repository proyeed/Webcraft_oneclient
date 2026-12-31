package org.codeberg.zenxarch.fastsurface.mixin.perf.surface;

// W2 port (26.2 -> 26.3) of zfastsurface "perf.surface: replace buildSurface with optimized implementation".
// Supersedes W entry zfastsurface-NoiseChunkGeneratorMixin (which ported only the trivial-rule skip, on the
// NoiseBasedChunkGenerator call site).
//
// 26.2: zfastsurface wrapped SurfaceSystem.buildSurface. For a usable chunk (not upgrading, <= 64 possible biomes, no
// eroded badlands / frozen ocean) it (a) skipped the pass when the rule is the default block (perf.surface.trivial) and
// (b) walked each column with FastColumnIterator: before the loop it read every section's palette indices once and
// built per-column air / liquid / solid run masks, so the column walk works on palette indices and run lengths instead
// of calling getBlockState and isAir()/getFluidState() for every block; the rule was then tried on the solid blocks.
//
// 26.3: SurfaceSystem is MaterialSystem; Webcraft's MaterialSystem.buildSurface walks each column top-down with
// cachedSection.getBlockState(x, y & 15, z), old.isAir(), old.getFluidState().isEmpty() per block and a per-run look-ahead
// for the stone run's floor. This port injects at the head of MaterialSystem.buildSurface (so the default block,
// compileOptimizedRule and the package-private MaterialRuleContext are in reach) and, for the chunks zfastsurface
// handled (real ProtoChunk, not upgrading, possibleBiomes known and <= 64, no eroded badlands / frozen ocean):
//   (a) returns at once for a trivial rule (block rule == default block), as zfastsurface did;
//   (b) otherwise runs 26.3's own loop with zfastsurface's column scheme: each non-empty section's palette and index
//       storage are read once (PalettedContainer.web263UnpackPalette), every palette entry is classed once (air /
//       fluid / solid), and the column walk, the stone-run look-ahead and `old` come from those arrays.
// Everything else is 26.3's code in 26.3's order: heightmap reads for start height and gradients (live, they see the
// writes of earlier columns), context.updateXZ / updateY with the same depth values, rule.tryApply, and the same three
// write paths. Only positions not yet visited are read from the arrays, and the loop never writes a position before it
// has read it, so the arrays always equal the live chunk where they are read: the output is the same chunk.
// Chunks outside those conditions run Webcraft's method unchanged.
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Set;
import net.minecraft.core.BlockPos.MutableBlockPos;
import net.minecraft.core.Holder;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.ProtoChunk;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.NoiseChunk;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.WorldGenerationContext;
import net.minecraft.world.level.levelgen.densityfunction.DensitySamplerSet;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.MaterialSystem;
import net.minecraft.world.level.levelgen.material.rule.BlockRule;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import org.codeberg.zenxarch.fastsurface.config.FastSurfaceConfig;
import org.codeberg.zenxarch.fastsurface.surface.FastPosToBiomeBindings;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(MaterialSystem.class)
public abstract class NoiseChunkGeneratorMixin {
   @Shadow
   @Final
   private BlockState defaultBlock;

   @Shadow
   private RuleEvaluator compileOptimizedRule(MaterialRule rawRule, MaterialRuleContext context, DensitySamplerSet cachingSamplers,
                                              DensityVolume narrowedVolume, Set<Holder<Biome>> possibleBiomes, int minEvalY, int maxEvalY,
                                              WorldGenerationContext generationContext, List<ScopedDensityBuffer> pooledBuffers) {
      throw new AbstractMethodError();
   }

   @Inject(method = "buildSurface", at = @At("HEAD"), cancellable = true)
   private void zenxarch$buildSurface(RandomState randomState, BiomeManager biomeManager, WorldGenerationContext generationContext,
                                      ChunkAccess protoChunk, NoiseChunk noiseChunk, MaterialRule ruleSource, Set<Holder<Biome>> possibleBiomes,
                                      CallbackInfo ci) {
      if (possibleBiomes == null || possibleBiomes.size() > 64 || protoChunk.isUpgrading() || protoChunk.getClass() != ProtoChunk.class) return;
      for (Holder<Biome> biome : possibleBiomes) {
         if (biome.is(Biomes.ERODED_BADLANDS) || biome.is(Biomes.FROZEN_OCEAN) || biome.is(Biomes.DEEP_FROZEN_OCEAN)) return;
      }
      MaterialRule unwrapped = ruleSource;
      while (unwrapped instanceof MaterialRule.HolderHolder hh) unwrapped = hh.holder().value();
      if (FastSurfaceConfig.SKIP_TRIVIAL_SURFACE_BUILDER && unwrapped instanceof BlockRule block && block.resultState() == this.defaultBlock) {
         ci.cancel();
         return;
      }
      this.zenxarch$fastBuildSurface(randomState, biomeManager, generationContext, protoChunk, noiseChunk, ruleSource, possibleBiomes);
      ci.cancel();
   }

   private static byte zenxarch$classOf(BlockState s) {
      return s.isAir() ? (byte)0 : !s.getFluidState().isEmpty() ? (byte)1 : (byte)2;
   }

   /** 26.3/Webcraft MaterialSystem.buildSurface for a real ProtoChunk without badlands/frozen-ocean extensions,
    *  with zfastsurface's palette-array column walk. */
   private void zenxarch$fastBuildSurface(RandomState randomState, BiomeManager biomeManager, WorldGenerationContext generationContext,
                                          ChunkAccess protoChunk, NoiseChunk noiseChunk, MaterialRule ruleSource, Set<Holder<Biome>> possibleBiomes) {
      final MutableBlockPos columnPos = new MutableBlockPos();
      final ChunkPos chunkPos = protoChunk.getPos();
      int minBlockX = chunkPos.getMinBlockX();
      int minBlockZ = chunkPos.getMinBlockZ();
      LevelHeightAccessor heightAccessor = protoChunk.getHeightAccessorForGeneration();
      final int minY = heightAccessor.getMinY();
      final int maxY = heightAccessor.getMaxY();
      int chunkMinY = protoChunk.getMinY();
      int chunkMaxY = protoChunk.getMaxY();
      int highestFilledSectionIndex = protoChunk.getHighestFilledSectionIndex();
      int maxBlockY = protoChunk.getSectionYFromSectionIndex(highestFilledSectionIndex) * 16 + 15;
      DensityVolume fullVolume = noiseChunk.volume();
      DensityVolume narrowedVolume = new DensityVolume(
         fullVolume.sizeX(), Math.max(maxBlockY - fullVolume.minBlockY() + 1, 1), fullVolume.sizeZ(),
         fullVolume.minBlockX(), fullVolume.minBlockY(), fullVolume.minBlockZ());
      DensitySamplerSet cachingSamplers = noiseChunk.cachingSamplers();
      MaterialRuleContext context = new MaterialRuleContext(
         (MaterialSystem)(Object)this, randomState, narrowedVolume, cachingSamplers,
         // as zfastsurface's FastSurfaceGen: zmatcomp's FastPosToBiome getter when zmatcomp is loaded, else biomeManager::getBiome
         FastPosToBiomeBindings.call_FastPosToBiome$createPosToBiome(biomeManager, protoChunk, possibleBiomes), generationContext, possibleBiomes);
      int minEvalY = Math.max(minY, chunkMinY);
      int maxEvalY = Math.min(Math.min(maxY, chunkMaxY), maxBlockY);
      List<ScopedDensityBuffer> pooledBuffers = new ArrayList<>(4);
      try {
         RuleEvaluator rule = minEvalY <= maxEvalY
            ? this.compileOptimizedRule(ruleSource, context, cachingSamplers, narrowedVolume, possibleBiomes, minEvalY, maxEvalY, generationContext, pooledBuffers)
            : null;
         if (rule == null) {
            return;
         }
         LevelChunkSection[] sections = protoChunk.getSections();
         int chunkMinSectionY = protoChunk.getMinSectionY();
         protoChunk.getHeight(Heightmap.Types.WORLD_SURFACE_WG, 0, 0);
         Heightmap worldSurfaceWg = protoChunk.getOrCreateHeightmapUnprimed(Heightmap.Types.WORLD_SURFACE_WG);
         ChunkStatus persistedStatus = protoChunk.getPersistedStatus();
         boolean beforeLight = !persistedStatus.isOrAfter(ChunkStatus.INITIALIZE_LIGHT);
         EnumSet<Heightmap.Types> heightmapsAfter = persistedStatus.heightmapsAfter();
         boolean onlyWgHeightmaps = heightmapsAfter.size() == 2
            && heightmapsAfter.contains(Heightmap.Types.WORLD_SURFACE_WG)
            && heightmapsAfter.contains(Heightmap.Types.OCEAN_FLOOR_WG);
         boolean oceanFloorPresent = protoChunk.hasPrimedHeightmap(Heightmap.Types.OCEAN_FLOOR_WG);
         Heightmap oceanFloorWg = oceanFloorPresent ? protoChunk.getOrCreateHeightmapUnprimed(Heightmap.Types.OCEAN_FLOOR_WG) : null;
         boolean fastProtoWrite = beforeLight && onlyWgHeightmaps && oceanFloorPresent;

         // zfastsurface's prefetch: each section's palette and indices once, each palette entry classed once
         int n = sections.length;
         boolean[] empty = new boolean[n];
         int[][] indices = new int[n][];
         Object[][] palettes = new Object[n][];
         byte[][] classes = new byte[n][]; // 0 air, 1 fluid, 2 solid
         for (int i = 0; i < n; i++) {
            LevelChunkSection section = sections[i];
            empty[i] = section.hasOnlyAir();
            if (empty[i]) continue;
            int[] idx = new int[4096];
            Object[] pal = new Object[4096];
            int size = section.getStates().web263UnpackPalette(idx, pal);
            if (size < 1) continue; // global palette (more states than the array): this section is read live, block by block
            byte[] cls = new byte[size];
            for (int p = 0; p < size; p++) {
               BlockState s = (BlockState)pal[p];
               cls[p] = s.isAir() ? (byte)0 : !s.getFluidState().isEmpty() ? (byte)1 : (byte)2;
            }
            indices[i] = size > 1 ? idx : null; // a single-entry container leaves idx untouched: every index is 0
            palettes[i] = pal;
            classes[i] = cls;
         }

         for (int x = 0; x < 16; x++) {
            int blockX = minBlockX + x;
            int xPlus = Math.min(x + 1, 15);
            int xMinus = Math.max(x - 1, 0);
            for (int z = 0; z < 16; z++) {
               int blockZ = minBlockZ + z;
               int startingHeight = worldSurfaceWg.getFirstAvailable(x, z);
               columnPos.setX(blockX).setZ(blockZ);
               int height = startingHeight;
               int gradientX = worldSurfaceWg.getFirstAvailable(xPlus, z) - worldSurfaceWg.getFirstAvailable(xMinus, z);
               int gradientZ = worldSurfaceWg.getFirstAvailable(x, Math.min(z + 1, 15)) - worldSurfaceWg.getFirstAvailable(x, Math.max(z - 1, 0));
               context.updateXZ(blockX, blockZ, gradientX, gradientZ);
               int stoneAboveDepth = 0;
               int waterHeight = Integer.MIN_VALUE;
               int nextCeilingStoneY = Integer.MAX_VALUE;
               int startY = Math.min(height, chunkMaxY);
               int column = z << 4 | x;
               int safeBelowHeightmapY = fastProtoWrite ? Math.min(height, oceanFloorWg.getFirstAvailable(x, z)) - 2 : Integer.MIN_VALUE;
               for (int y = startY; y >= chunkMinY; y--) {
                  int sy = y >> 4;
                  int si = sy - chunkMinSectionY;
                  if (empty[si]) {
                     stoneAboveDepth = 0;
                     waterHeight = Integer.MIN_VALUE;
                     y = sy << 4;
                     continue;
                  }
                  BlockState live = null;
                  int pi = 0;
                  byte c;
                  if (classes[si] == null) {
                     live = sections[si].getBlockState(x, y & 15, z);
                     c = zenxarch$classOf(live);
                  } else {
                     int[] idx = indices[si];
                     pi = idx == null ? 0 : idx[(y & 15) << 8 | column];
                     c = classes[si][pi];
                  }
                  if (c == 0) {
                     stoneAboveDepth = 0;
                     waterHeight = Integer.MIN_VALUE;
                  } else if (c == 1) {
                     if (waterHeight == Integer.MIN_VALUE) {
                        waterHeight = y + 1;
                     }
                  } else {
                     BlockState old = live != null ? live : (BlockState)palettes[si][pi];
                     if (nextCeilingStoneY >= y) {
                        nextCeilingStoneY = chunkMinY;
                        for (int lookaheadY = y - 1; lookaheadY >= chunkMinY; lookaheadY--) {
                           int lsi = (lookaheadY >> 4) - chunkMinSectionY;
                           if (empty[lsi]) {
                              nextCeilingStoneY = lookaheadY + 1;
                              break;
                           }
                           int[] lidx = indices[lsi];
                           byte lc = classes[lsi] == null
                              ? zenxarch$classOf(sections[lsi].getBlockState(x, lookaheadY & 15, z))
                              : classes[lsi][lidx == null ? 0 : lidx[(lookaheadY & 15) << 8 | column]];
                           if (lc != 2) {
                              nextCeilingStoneY = lookaheadY + 1;
                              break;
                           }
                        }
                     }
                     stoneAboveDepth++;
                     int stoneBelowDepth = y - nextCeilingStoneY + 1;
                     context.updateY(stoneAboveDepth, stoneBelowDepth, waterHeight, y);
                     if (y >= minY && y <= maxY) {
                        BlockState state = rule.tryApply(blockX, y, blockZ);
                        if (state != null) {
                           if (fastProtoWrite) {
                              if (state != old) {
                                 if (state.isAir()
                                    || !state.getFluidState().isEmpty()
                                    || old.hasBlockEntity()
                                    || state.hasBlockEntity()
                                    || old.getLightEmission() != 0
                                    || state.getLightEmission() != 0
                                    || y > safeBelowHeightmapY && old.is(BlockTags.BLOCKS_MOTION_IN_HEIGHTMAP) != state.is(BlockTags.BLOCKS_MOTION_IN_HEIGHTMAP)) {
                                    protoChunk.setBlockState(columnPos.setY(y), state);
                                    if (!state.getFluidState().isEmpty()) {
                                       protoChunk.markPosForPostProcessing(columnPos);
                                    }
                                    safeBelowHeightmapY = Math.min(worldSurfaceWg.getFirstAvailable(x, z), oceanFloorWg.getFirstAvailable(x, z)) - 2;
                                 } else {
                                    sections[si].setBlockState(x, y & 15, z, state, false);
                                 }
                              }
                           } else {
                              protoChunk.setBlockState(columnPos.setY(y), state);
                              if (!state.getFluidState().isEmpty()) {
                                 protoChunk.markPosForPostProcessing(columnPos);
                              }
                           }
                        }
                     }
                  }
               }
            }
         }
      } finally {
         for (int i = 0, k = pooledBuffers.size(); i < k; i++) {
            pooledBuffers.get(i).close();
         }
      }
   }
}
