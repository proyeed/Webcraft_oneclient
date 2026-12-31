package org.codeberg.zenxarch.fastsurface.mixin.perf.surface;

// W port (26.2 -> 26.3) of zfastsurface "perf.surface: replace buildSurface with optimized implementation".
// 26.2: NoiseBasedChunkGenerator.buildSurface(ChunkAccess, WorldGenerationContext, RandomState, StructureManager,
// BiomeManager, Blender, Set) called SurfaceSystem.buildSurface(...); zfastsurface wrapped that call. When the chunk
// was usable (not upgrading, <= 64 possible biomes, no eroded badlands / frozen ocean, whose extensions need the
// vanilla column code) FastSurfaceGen ran instead: it skipped the whole surface pass when the rule is a plain block
// rule equal to the default block (perf.surface.trivial, e.g. the End), and otherwise iterated columns over palette
// indices and wrote blocks into the palettes directly.
// 26.3: the call is MaterialSystem.buildSurface(RandomState, BiomeManager, WorldGenerationContext, ChunkAccess,
// NoiseChunk, MaterialRule, Set) from buildSurface(ChunkAccess, NoiseChunk, RandomState, BiomeManager, Set,
// MaterialRule). Webcraft's MaterialSystem already does the per-column part zfastsurface did (cached sections, empty
// section skip, direct section writes when heightmaps cannot change, compiled rules), so this port carries over the
// part 26.3 does not do: the trivial-rule skip, with zfastsurface's own usability checks. With a block rule equal to
// the default block every stone block would be rewritten with itself (noise fill only produces the default block,
// fluids and air), so skipping gives the same chunk.
// shortcut: zfastsurface's palette-index column iterator is not re-done on top of Webcraft's column loop; port it
// when Webcraft's MaterialSystem loop is profiled as the surface hot spot.
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.NoiseBasedChunkGenerator;
import net.minecraft.world.level.levelgen.NoiseChunk;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.WorldGenerationContext;
import net.minecraft.world.level.levelgen.material.MaterialSystem;
import net.minecraft.world.level.levelgen.material.rule.BlockRule;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import org.codeberg.zenxarch.fastsurface.config.FastSurfaceConfig;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(NoiseBasedChunkGenerator.class)
public abstract class NoiseChunkGeneratorMixin {
   // MaterialSystem.defaultBlock is private in 26.3 (zfastsurface's class tweaker widened the 26.2 SurfaceSystem field);
   // RandomState builds the MaterialSystem from this same NoiseGeneratorSettings.defaultBlock().
   @Shadow
   @Final
   private Holder<NoiseGeneratorSettings> settings;

   @WrapOperation(
      method = "buildSurface(Lnet/minecraft/world/level/chunk/ChunkAccess;Lnet/minecraft/world/level/levelgen/NoiseChunk;Lnet/minecraft/world/level/levelgen/RandomState;Lnet/minecraft/world/level/biome/BiomeManager;Ljava/util/Set;Lnet/minecraft/world/level/levelgen/material/rule/MaterialRule;)V",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/level/levelgen/material/MaterialSystem;buildSurface(Lnet/minecraft/world/level/levelgen/RandomState;Lnet/minecraft/world/level/biome/BiomeManager;Lnet/minecraft/world/level/levelgen/WorldGenerationContext;Lnet/minecraft/world/level/chunk/ChunkAccess;Lnet/minecraft/world/level/levelgen/NoiseChunk;Lnet/minecraft/world/level/levelgen/material/rule/MaterialRule;Ljava/util/Set;)V"
      )
   )
   private void zenxarch$buildSurface(MaterialSystem surfaceBuilder, RandomState randomState, BiomeManager biomeManager,
                                      WorldGenerationContext context, ChunkAccess chunk, NoiseChunk noiseChunk, MaterialRule rule,
                                      Set<Holder<Biome>> possibleBiomes, Operation<Void> op) {
      if (FastSurfaceConfig.SKIP_TRIVIAL_SURFACE_BUILDER && zenxarch$canUseSurfaceBuilder(chunk, possibleBiomes)
            && zenxarch$unwrap(rule) instanceof BlockRule block && block.resultState() == this.settings.value().defaultBlock()) {
         return;
      }
      op.call(surfaceBuilder, randomState, biomeManager, context, chunk, noiseChunk, rule, possibleBiomes);
   }

   private static MaterialRule zenxarch$unwrap(MaterialRule rule) {
      while (rule instanceof MaterialRule.HolderHolder hh) rule = hh.holder().value();
      return rule;
   }

   /** zfastsurface FastSurfaceGen.canUseSurfaceBuilder (the palette sanity check only guarded its palette writes). */
   private static boolean zenxarch$canUseSurfaceBuilder(ChunkAccess chunk, Set<Holder<Biome>> possibleBiomes) {
      if (chunk.isUpgrading() || possibleBiomes == null || possibleBiomes.size() > 64) return false;
      for (Holder<Biome> biome : possibleBiomes) {
         if (biome.is(Biomes.ERODED_BADLANDS) || biome.is(Biomes.FROZEN_OCEAN) || biome.is(Biomes.DEEP_FROZEN_OCEAN)) return false;
      }
      return true;
   }
}
