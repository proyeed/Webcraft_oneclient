package com.ishland.c2me.notickvd.mixin;

// W port (26.2 -> 26.3). 26.2: tickChunks(ProfilerFiller, long) called ServerLevel.getAllEntities() and passed the
// result to NaturalSpawner.createState; C2ME wrapped that call so only entities in simulation-distance (tracked)
// chunks count toward the mob caps. 26.3: tickChunks(ProfilerFiller) calls createState(int, ServerLevel, ChunkGetter,
// LocalMobCapCalculator), and createState itself iterates level.getAllEntities() and counts an entity only when
// chunkGetter.query(ChunkPos.pack(entity.blockPosition()), ...) finds its full chunk. Wrapping the ChunkGetter so it
// also requires the chunk to be in the simulation tracker gives exactly C2ME's filter (entity counted iff its chunk
// is tracked, then iff the chunk is full), without touching NaturalSpawner.
// broadcastBorderChunks is unchanged (26.3 broadcastChangedChunks still calls ChunkHolder.getTickingChunk()).
import com.ishland.c2me.base.common.theinterface.IFastChunkHolder;
import com.ishland.c2me.base.mixin.access.IChunkLevelManager;
import com.ishland.c2me.base.mixin.access.ISimulationDistanceLevelPropagator;
import com.ishland.c2me.base.mixin.access.IThreadedAnvilChunkStorage;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import it.unimi.dsi.fastutil.longs.Long2ByteMap;
import net.minecraft.server.level.ChunkHolder;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerChunkCache;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.LocalMobCapCalculator;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(ServerChunkCache.class)
public class MixinServerChunkManager {
   @Shadow
   @Final
   public ChunkMap chunkMap;

   @WrapOperation(
      method = "tickChunks(Lnet/minecraft/util/profiling/ProfilerFiller;)V",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/world/level/NaturalSpawner;createState(ILnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/level/NaturalSpawner$ChunkGetter;Lnet/minecraft/world/level/LocalMobCapCalculator;)Lnet/minecraft/world/level/NaturalSpawner$SpawnState;")
   )
   private NaturalSpawner.SpawnState redirectIterateEntities(int chunkCount, ServerLevel level, NaturalSpawner.ChunkGetter chunkGetter,
                                                            LocalMobCapCalculator capCalculator, Operation<NaturalSpawner.SpawnState> op) {
      Long2ByteMap trackedChunks = ((ISimulationDistanceLevelPropagator)((IChunkLevelManager)((IThreadedAnvilChunkStorage)this.chunkMap).getLevelManager())
            .getSimulationDistanceLevelPropagator())
         .getLevels();
      NaturalSpawner.ChunkGetter tracked = (pos, consumer) -> {
         if (trackedChunks.containsKey(pos)) {
            chunkGetter.query(pos, consumer);
         }
      };
      return op.call(chunkCount, level, tracked, capCalculator);
   }

   @Redirect(
      method = "broadcastChangedChunks",
      at = @At(value = "INVOKE", target = "Lnet/minecraft/server/level/ChunkHolder;getTickingChunk()Lnet/minecraft/world/level/chunk/LevelChunk;")
   )
   private LevelChunk broadcastBorderChunks(ChunkHolder instance) {
      return instance instanceof IFastChunkHolder fastChunkHolder
         ? fastChunkHolder.c2me$immediateWorldChunk()
         : (LevelChunk)instance.getFullChunkFuture().getNow(ChunkHolder.UNLOADED_LEVEL_CHUNK).orElse(null);
   }
}
