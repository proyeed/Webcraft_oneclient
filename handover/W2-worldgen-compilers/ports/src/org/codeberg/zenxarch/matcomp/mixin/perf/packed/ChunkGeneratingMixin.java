package org.codeberg.zenxarch.matcomp.mixin.perf.packed;

// W2 port (26.2 -> 26.3): NoiseBasedChunkGenerator.collectPossibleBiomes moved to ChunkStatusTasks.collectPossibleBiomes
// (same signature, same 3x3 range from buildTerrain). zmatcomp's version collects the biomes the 3x3 chunks' biome
// storage actually uses into an identity array set.
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.status.ChunkStatusTasks;
import org.codeberg.zenxarch.matcomp.biome.FastPosToBiome;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;

@Mixin(ChunkStatusTasks.class)
public abstract class ChunkGeneratingMixin {
   /** @author zenxarch (W2 port) @reason zmatcomp perf.packed */
   @Overwrite
   private static Set<Holder<Biome>> collectPossibleBiomes(WorldGenRegion chunkRegion, int rangeChunks) {
      try {
         return FastPosToBiome.getBiomes(chunkRegion, chunkRegion.getCenter(), rangeChunks);
      } catch (Throwable t) {
         org.codeberg.zenxarch.matcomp.MaterialRuleCompilerConstants.LOGGER.error("zmatcomp: collectPossibleBiomes failed", t);
         throw t;
      }
   }
}
