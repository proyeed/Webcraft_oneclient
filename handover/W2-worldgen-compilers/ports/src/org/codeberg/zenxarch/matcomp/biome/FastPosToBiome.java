package org.codeberg.zenxarch.matcomp.biome;

// W2 port (26.2 -> 26.3) of zmatcomp's FastPosToBiome.
// - BiomeManager.noiseBiomeSource is a BiomeResolver in 26.3 (26.2: BiomeManager$NoiseBiomeSource), so zmatcomp.ct's
//   access widener no longer matches it; it is read through a private lookup getter made once.
// - getBiomes is zmatcomp's code unchanged (LevelChunkSection.biomes / PalettedContainer.data are widened by zmatcomp.ct
//   and have the same types in 26.3).
// - collectChunks returning null (a neighbour before BIOMES) now gives the vanilla getter instead of a
//   NullPointerException in FastBiomeCache.
import it.unimi.dsi.fastutil.objects.ReferenceArraySet;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.Set;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.server.level.WorldGenRegion;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.biome.BiomeResolver;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.util.BitStorage;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.Palette;
import net.minecraft.world.level.chunk.PalettedContainer;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import org.codeberg.zenxarch.matcomp.MaterialRuleCompilerConstants;
import org.codeberg.zenxarch.matcomp.config.MaterialRuleCompilerConfig;

public final class FastPosToBiome {
   private static final MethodHandle NOISE_BIOME_SOURCE = noiseBiomeSourceGetter();

   private static MethodHandle noiseBiomeSourceGetter() {
      try {
         return MethodHandles.privateLookupIn(BiomeManager.class, MethodHandles.lookup())
            .findGetter(BiomeManager.class, "noiseBiomeSource", BiomeResolver.class)
            .asType(MethodType.methodType(Object.class, BiomeManager.class));
      } catch (Throwable t) {
         MaterialRuleCompilerConstants.LOGGER.error("zmatcomp: cannot read BiomeManager.noiseBiomeSource, surface biome lookups use BiomeManager", t);
         return null;
      }
   }

   private static Object noiseBiomeSource(BiomeManager biomeAccess) {
      if (NOISE_BIOME_SOURCE == null) return null;
      try {
         return (Object)NOISE_BIOME_SOURCE.invokeExact(biomeAccess);
      } catch (Throwable t) {
         throw new IllegalStateException(t);
      }
   }

   public static Function<BlockPos, Holder<Biome>> createPosToBiome(BiomeManager biomeAccess, ChunkAccess chunk, Set<Holder<Biome>> includedBiomes) {
      if (includedBiomes == null) {
         return new FastPosToBiome.VanillaGetter(biomeAccess);
      }
      @SuppressWarnings("unchecked")
      Holder<Biome>[] biomes = includedBiomes.toArray(Holder[]::new);
      if (biomes.length == 1) {
         return new FastPosToBiome.SingleBiomeGetter(biomes[0]);
      }
      if (MaterialRuleCompilerConfig.OPTIMIZE_BIOME_ACCESS && noiseBiomeSource(biomeAccess) instanceof WorldGenRegion region) {
         ChunkAccess[] chunks;
         try {
            chunks = collectChunks(region, chunk.getPos());
         } catch (RuntimeException e) {
            MaterialRuleCompilerConstants.LOGGER.error("zmatcomp: collectChunks failed for {}", chunk.getPos(), e);
            throw e;
         }
         if (chunks != null) {
            return new FastPosToBiome.OptimizedGetter(new FastBiomeCache(biomes, chunks), biomeAccess);
         }
      }
      return new FastPosToBiome.VanillaGetter(biomeAccess);
   }

   public static ChunkAccess[] collectChunks(WorldGenRegion chunkRegion, ChunkPos centerPos) {
      int cx = centerPos.x();
      int cz = centerPos.z();
      ChunkAccess[] chunks = new ChunkAccess[9];
      for (int z = -1; z <= 1; z++) {
         for (int x = -1; x <= 1; x++) {
            int idx = (z + 1) * 3 + x + 1;
            if ((chunks[idx] = chunkRegion.getChunk(cx + x, cz + z)).getPersistedStatus().isBefore(ChunkStatus.BIOMES)) {
               return null;
            }
         }
      }
      return chunks;
   }

   public static Set<Holder<Biome>> getBiomes(WorldGenRegion chunkRegion, ChunkPos centerPos, int rangeChunks) {
      ReferenceArraySet<Holder<Biome>> result = new ReferenceArraySet<>();
      int cx = centerPos.x();
      int cz = centerPos.z();
      for (int z = -rangeChunks; z <= rangeChunks; z++) {
         for (int x = -rangeChunks; x <= rangeChunks; x++) {
            LevelChunkSection[] chunkSections = chunkRegion.getChunk(cx + x, cz + z).getSections();
            for (int i = 0; i < chunkSections.length; i++) {
               getBiomes(result, (PalettedContainer<Holder<Biome>>)chunkSections[i].biomes);
            }
         }
      }
      return result;
   }

   private static void getBiomes(Set<Holder<Biome>> biomes, PalettedContainer<Holder<Biome>> container) {
      PalettedContainer.Data<Holder<Biome>> data = container.data;
      Palette<Holder<Biome>> palette = data.palette();
      if (palette.getSize() == 1) {
         biomes.add(palette.valueFor(0));
      } else if (palette.getSize() == 2) {
         long val = data.storage().getRaw()[0];
         if (val != 0L) biomes.add(palette.valueFor(1));
         if (val != -1L) biomes.add(palette.valueFor(0));
      } else {
         BitStorage storage = data.storage();
         int ssize = storage.getSize();
         int last = -1;
         for (int i = 0; i < ssize; i++) {
            int c = storage.get(i);
            if (c != last) {
               biomes.add(palette.valueFor(c));
               last = c;
            }
         }
      }
   }

   private record OptimizedGetter(FastBiomeCache cache, BiomeManager fallback) implements Function<BlockPos, Holder<Biome>> {
      public Holder<Biome> apply(BlockPos pos) {
         Holder<Biome> cached;
         try {
            cached = this.cache.getBiomeOrNull(pos.getX(), pos.getY(), pos.getZ());
         } catch (RuntimeException e) {
            MaterialRuleCompilerConstants.LOGGER.error("zmatcomp: FastBiomeCache lookup failed at {}", pos, e);
            throw e;
         }
         return cached == null ? this.fallback.getBiome(pos) : cached;
      }
   }

   private record SingleBiomeGetter(Holder<Biome> biome) implements Function<BlockPos, Holder<Biome>> {
      public Holder<Biome> apply(BlockPos pos) {
         return this.biome;
      }
   }

   private record VanillaGetter(BiomeManager biomeAccess) implements Function<BlockPos, Holder<Biome>> {
      public Holder<Biome> apply(BlockPos pos) {
         return this.biomeAccess.getBiome(pos);
      }
   }
}
