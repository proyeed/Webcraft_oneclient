package net.mehvahdjukaar.polytone.mixins;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import net.mehvahdjukaar.polytone.Polytone;
import net.mehvahdjukaar.polytone.content.block.TickSource;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.RegistryAccess;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.storage.WritableLevelData;
import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// Task B4 port to 26.3 (replaces B2's bytecode retarget, which kept three injectors and left Webcraft to prune the
// sky-flash one). 26.3 renamed addBreakingBlockEffect to addBreakingBlockEffects(pos, direction, boolean), and its
// addEnvironmentAttributeLayers builds the lightning sky-flash colour as new Vector3f(0.8f, 0.8f, 1f) where 26.2
// called ARGB.color(204, 204, 255). The sky-flash hook now swaps that Vector3f for Polytone's colour, same RGB.
@Mixin(value = ClientLevel.class, priority = 1100)
public abstract class ClientLevelMixin extends Level {
   protected ClientLevelMixin(WritableLevelData writableLevelData, ResourceKey<Level> resourceKey, RegistryAccess registryAccess,
                              Holder<DimensionType> holder, boolean bl, boolean bl2, long l, int i) {
      super(writableLevelData, resourceKey, registryAccess, holder, bl, bl2, l, i);
   }

   @WrapOperation(method = "doAnimateTick", at = @At(value = "INVOKE",
      target = "Lnet/minecraft/world/level/block/Block;animateTick(Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/world/level/Level;Lnet/minecraft/core/BlockPos;Lnet/minecraft/util/RandomSource;)V"))
   public void polytone$extraParticles(Block instance, BlockState state, Level level, BlockPos pos, RandomSource random, Operation<Void> original) {
      boolean cancels = Polytone.BLOCK_MODIFIERS.runTickers(state, (ClientLevel) level, pos, TickSource.ANIMATE_TICK);
      if (!cancels) {
         original.call(instance, state, level, pos, random);
      }
   }

   @Inject(method = "addDestroyBlockEffect", at = @At("HEAD"), cancellable = true)
   public void polytone$addExtraDestroyParticles(BlockPos pos, BlockState blockState, CallbackInfo ci) {
      if (!blockState.isAir()) {
         boolean cancels = Polytone.BLOCK_MODIFIERS.runTickers(blockState, (ClientLevel) (Object) this, pos, TickSource.BLOCK_BROKEN);
         if (cancels) {
            ci.cancel();
         }
      }
   }

   @Inject(method = "addBreakingBlockEffects", at = @At("HEAD"), cancellable = true)
   public void polytone$addExtraBreakingParticles(BlockPos pos, Direction direction, boolean bl, CallbackInfo ci) {
      BlockState state = this.getBlockState(pos);
      if (!state.isAir()) {
         boolean cancels = Polytone.BLOCK_MODIFIERS.runTickers(state, (ClientLevel) (Object) this, pos, TickSource.BLOCK_CRACKING);
         if (cancels) {
            ci.cancel();
         }
      }
   }

   @ModifyExpressionValue(method = "addEnvironmentAttributeLayers", at = @At(value = "NEW", target = "org/joml/Vector3f"))
   public Vector3f polytone$modifySkyLightSampler(Vector3f value) {
      Integer c = Polytone.COLORS.getSkyFlash();
      if (c == null) {
         return value;
      }
      int rgb = c;
      return new Vector3f(((rgb >> 16) & 0xFF) / 255.0F, ((rgb >> 8) & 0xFF) / 255.0F, (rgb & 0xFF) / 255.0F);
   }
}
