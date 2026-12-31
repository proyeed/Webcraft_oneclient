package org.codeberg.zenxarch.matcomp.mixin.perf.biome;

// W2 port (26.2 -> 26.3): SurfaceSystem.buildSurface's SurfaceRules$Context constructor -> MaterialSystem.buildSurface's
// MaterialRuleContext constructor; the biome getter argument (index 4, biomeManager::getBiome) becomes zmatcomp's
// FastPosToBiome getter. (zfastsurface's port of buildSurface makes the same swap through its FastPosToBiomeBindings.)
import com.llamalad7.mixinextras.sugar.Local;
import java.util.Set;
import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.BiomeManager;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.levelgen.material.MaterialSystem;
import org.codeberg.zenxarch.matcomp.biome.FastPosToBiome;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(MaterialSystem.class)
public abstract class SurfaceBuilderMixin {
   @ModifyArg(
      method = "buildSurface",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/level/levelgen/material/MaterialRuleContext;<init>(Lnet/minecraft/world/level/levelgen/material/MaterialSystem;Lnet/minecraft/world/level/levelgen/RandomState;Lnet/minecraft/world/level/levelgen/densityfunction/DensityVolume;Lnet/minecraft/world/level/levelgen/densityfunction/DensitySamplerSet;Ljava/util/function/Function;Lnet/minecraft/world/level/levelgen/WorldGenerationContext;Ljava/util/Set;)V"
      ),
      index = 4
   )
   private Function<BlockPos, Holder<Biome>> zenxarch$setPosToBiome(
      Function<BlockPos, Holder<Biome>> posToBiome,
      @Local(argsOnly = true) BiomeManager biomeAccess,
      @Local(argsOnly = true) ChunkAccess chunk,
      @Local(argsOnly = true) Set<Holder<Biome>> includedBiomes
   ) {
      return FastPosToBiome.createPosToBiome(biomeAccess, chunk, includedBiomes);
   }
}
