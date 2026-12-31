package org.codeberg.zenxarch.fastnoise.mixin.perf.biome;

// W port (26.2 -> 26.3) of zfastnoise "perf.biome: replace populateBiomes with optimized implementation".
// 26.2: ChunkAccess.fillBiomesFromNoise(BiomeResolver, Climate.Sampler); zfastnoise's FastBiomeGen sampled the 4x4x4
// quart biomes of each section and packed them straight into the section's biome container: a FixedBiomeSource
// (single-biome worlds) got a single-value container without any resolver calls, and every other section got a
// palette built from the distinct sampled biomes (one entry when the whole section is one biome) instead of growing
// the vanilla container entry by entry from its default biome.
// 26.3: fillBiomesFromNoise(BiomeResolver) (the Climate.Sampler is inside the resolver), LevelChunkSection
// .fillBiomesFromNoise does recreate() + 64 getAndSetUnchecked. This port keeps zfastnoise's algorithm on 26.3's API:
//  - FixedBiomeSource resolver (OPTIMIZE_FIXED_BIOMES): every section gets new PalettedContainer(biome, strategy).
//  - otherwise each section's 64 quart biomes are sampled in vanilla's x/y/z order into an array; a section whose
//    biomes are all the same gets a single-value container directly; a mixed section is written into a recreated
//    container from the array (vanilla's own write path, so 26.3's palette rules decide the storage).
// Biome values per quart are identical to vanilla (same resolver, same coordinates). The End fast path of 26.2
// (resolver instanceof TheEndBiomeSource) cannot trigger in 26.3 because TheEndBiomeSource.createResolver returns a
// lambda; End sections are still covered by the single-biome packing above.
import com.llamalad7.mixinextras.injector.wrapmethod.WrapMethod;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeResolver;
import net.minecraft.world.level.biome.FixedBiomeSource;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.chunk.PalettedContainer;
import org.codeberg.zenxarch.fastnoise.config.FastNoiseConfig;
import org.spongepowered.asm.mixin.Mixin;

@Mixin(ChunkAccess.class)
public abstract class ChunkMixin {
   @WrapMethod(method = "fillBiomesFromNoise")
   private void zenxarch$populateBiomes(BiomeResolver biomeResolver, Operation<Void> op) {
      ChunkAccess chunk = (ChunkAccess)(Object)this;
      ChunkPos pos = chunk.getPos();
      int quartMinX = QuartPos.fromBlock(pos.getMinBlockX());
      int quartMinZ = QuartPos.fromBlock(pos.getMinBlockZ());
      LevelHeightAccessor heightAccessor = chunk.getHeightAccessorForGeneration();
      Holder<Biome> fixed = FastNoiseConfig.OPTIMIZE_FIXED_BIOMES && biomeResolver instanceof FixedBiomeSource source ? source.biome : null;
      @SuppressWarnings("unchecked")
      Holder<Biome>[] biomes = new Holder[64];
      for (int sectionY = heightAccessor.getMinSectionY(); sectionY <= heightAccessor.getMaxSectionY(); sectionY++) {
         LevelChunkSection section = chunk.getSection(chunk.getSectionIndexFromSectionY(sectionY));
         @SuppressWarnings("unchecked")
         PalettedContainer<Holder<Biome>> current = (PalettedContainer<Holder<Biome>>)section.biomes;
         if (fixed != null) {
            section.biomes = new PalettedContainer<>(fixed, current.strategy);
            continue;
         }
         int quartMinY = QuartPos.fromSection(sectionY);
         boolean single = true;
         int i = 0;
         for (int x = 0; x < 4; x++) {
            for (int y = 0; y < 4; y++) {
               for (int z = 0; z < 4; z++) {
                  Holder<Biome> biome = biomeResolver.getNoiseBiome(quartMinX + x, quartMinY + y, quartMinZ + z);
                  biomes[i] = biome;
                  single &= biome == biomes[0];
                  i++;
               }
            }
         }
         if (single) {
            section.biomes = new PalettedContainer<>(biomes[0], current.strategy);
         } else {
            PalettedContainer<Holder<Biome>> container = current.recreate();
            i = 0;
            for (int x = 0; x < 4; x++) {
               for (int y = 0; y < 4; y++) {
                  for (int z = 0; z < 4; z++) {
                     container.getAndSetUnchecked(x, y, z, biomes[i++]);
                  }
               }
            }
            section.biomes = container;
         }
      }
   }
}
