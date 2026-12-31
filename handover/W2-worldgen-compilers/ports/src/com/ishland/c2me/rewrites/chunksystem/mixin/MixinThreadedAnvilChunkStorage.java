package com.ishland.c2me.rewrites.chunksystem.mixin;

// W2 port (26.2 -> 26.3): ChunkMap.save(ChunkAccess) became a one-line call to saveIfTime(ChunkAccess, BooleanSupplier,
// boolean), which now holds the body (the supplyAsync(data::write, backgroundExecutor) and the ChunkStatus.getChunkType()
// calls). C2ME's two save handlers (saving executor -> C2ME's positioned executor; chunk type -> always LEVELCHUNK, so
// proto chunks are kept) target saveIfTime. Everything else is C2ME's class as shipped.

import com.ishland.c2me.base.common.scheduler.IVanillaChunkManager;
import com.ishland.c2me.rewrites.chunksystem.common.ChunkLoadingContext;
import com.ishland.c2me.rewrites.chunksystem.common.ChunkState;
import com.ishland.c2me.rewrites.chunksystem.common.NewChunkHolderVanillaInterface;
import com.ishland.c2me.rewrites.chunksystem.common.TheChunkSystem;
import com.ishland.c2me.rewrites.chunksystem.common.ducks.IChunkSystemAccess;
import com.ishland.flowsched.scheduler.ItemHolder;
import com.llamalad7.mixinextras.injector.ModifyReturnValue;
import com.llamalad7.mixinextras.sugar.Local;
import java.util.concurrent.Executor;
import net.minecraft.server.level.ChunkHolder;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkAccess;
import net.minecraft.world.level.chunk.status.ChunkStatus;
import net.minecraft.world.level.chunk.status.ChunkType;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(ChunkMap.class)
public class MixinThreadedAnvilChunkStorage implements IChunkSystemAccess {
   @Shadow
   @Final
   private ServerLevel level;
   private TheChunkSystem newSystem;

   @Inject(method = "<init>", at = @At("RETURN"))
   private void onInit(CallbackInfo ci) {
      this.newSystem = new TheChunkSystem((ChunkMap)(Object)this);
   }

   @Overwrite
   public ChunkHolder updateChunkScheduling(long pos, int level, ChunkHolder holder, int i) {
      return this.newSystem.vanillaIf$setLevel(pos, level);
   }

   @Overwrite
   public ChunkHolder getUpdatingChunkIfPresent(long pos) {
      ItemHolder<ChunkPos, ChunkState, ChunkLoadingContext, NewChunkHolderVanillaInterface> holder = this.newSystem.getHolder(ChunkPos.unpack(pos));
      if (holder != null) {
         synchronized (holder) {
            return !holder.isOpen() ? null : (ChunkHolder)holder.getUserData().get();
         }
      } else {
         return null;
      }
   }

   @ModifyArg(
      method = "saveIfTime",
      at = @At(
         value = "INVOKE",
         target = "Ljava/util/concurrent/CompletableFuture;supplyAsync(Ljava/util/function/Supplier;Ljava/util/concurrent/Executor;)Ljava/util/concurrent/CompletableFuture;"
      ),
      require = 0
   )
   private Executor redirectSavingExecutor(Executor executor, @Local(argsOnly = true) ChunkAccess chunk) {
      return ((IVanillaChunkManager)this).c2me$getSchedulingManager().positionedExecutor(chunk.getPos().pack());
   }

   @Overwrite
   public ChunkHolder getVisibleChunkIfPresent(long pos) {
      return this.getUpdatingChunkIfPresent(pos);
   }

   @Redirect(
      method = "saveIfTime",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/level/chunk/status/ChunkStatus;getChunkType()Lnet/minecraft/world/level/chunk/status/ChunkType;"
      ),
      require = 0
   )
   private ChunkType alwaysSaveChunk(ChunkStatus instance) {
      return ChunkType.LEVELCHUNK;
   }

   @ModifyReturnValue(method = "hasWork", at = @At("RETURN"))
   private boolean delayShutdown(boolean original) {
      return original || this.newSystem.itemCount() != 0;
   }

   @Override
   public TheChunkSystem c2me$getTheChunkSystem() {
      return this.newSystem;
   }
}
