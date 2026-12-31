package me.wesley1808.servercore.mixin.optimizations.sync_loads;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.biome.BiomeSource;
import net.minecraft.world.level.biome.Climate;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureCheck;
import net.minecraft.world.level.levelgen.structure.StructureCheckResult;
import net.minecraft.world.level.levelgen.structure.placement.StructurePlacement;
import net.minecraft.world.level.levelgen.structure.structures.BuriedTreasureStructure;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.At.Shift;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Task B source port of ServerCore 1.5.19's StructureCheckMixin for Minecraft 26.3.
 * 26.2: tryLoadFromStorage(ChunkPos, Structure, boolean, long) and
 *       BiomeSource.getNoiseBiome(x, y, z, randomState.sampler()).
 * 26.3: tryLoadFromStorage(ChunkPos, Structure, boolean); RandomState.sampler() and the 4-argument getNoiseBiome are
 *       gone. StructureCheck keeps its own biomeSource and climateSampler (vanilla uses them for the same check), and
 *       BiomeSource.createResolver(sampler).getNoiseBiome(x, y, z) is the 26.3 equivalent of the old call.
 */
@Mixin(StructureCheck.class)
public class StructureCheckMixin {
    @Shadow @Final private ChunkGenerator chunkGenerator;
    @Shadow @Final private BiomeSource biomeSource;
    @Shadow @Final private Climate.Sampler climateSampler;

    @Inject(
        method = "checkStart",
        cancellable = true,
        at = @At(
            value = "INVOKE",
            target = "Lnet/minecraft/world/level/levelgen/structure/StructureCheck;tryLoadFromStorage(Lnet/minecraft/world/level/ChunkPos;Lnet/minecraft/world/level/levelgen/structure/Structure;Z)Lnet/minecraft/world/level/levelgen/structure/StructureCheckResult;",
            shift = Shift.BEFORE
        )
    )
    private void servercore$skipInvalidBiomes(
        ChunkPos pos, Structure structure, StructurePlacement placement, boolean requireUnreferenced, CallbackInfoReturnable<StructureCheckResult> cir
    ) {
        BlockPos blockPos = this.servercore$getRoughStructurePosition(structure, pos);
        if (blockPos != null && !this.servercore$isBiomeValid(structure, blockPos)) {
            cir.setReturnValue(StructureCheckResult.START_NOT_PRESENT);
        }
    }

    @Unique
    private boolean servercore$isBiomeValid(Structure structure, BlockPos pos) {
        return structure.biomes().contains(
            this.biomeSource.createResolver(this.climateSampler).getNoiseBiome(pos.getX() >> 2, pos.getY() >> 2, pos.getZ() >> 2));
    }

    @Unique
    private BlockPos servercore$getRoughStructurePosition(Structure structure, ChunkPos chunkPos) {
        return structure instanceof BuriedTreasureStructure ? chunkPos.getMiddleBlockPosition(this.chunkGenerator.getSeaLevel()) : null;
    }
}
