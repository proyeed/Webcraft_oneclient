package com.ishland.c2me.opts.allocs.mixin.predicates;

// W port (26.2 -> 26.3): StateTestingPredicate.test now takes LevelAccessor instead of WorldGenLevel.
// Body is C2ME's own: offset a MutableBlockPos in place instead of allocating BlockPos.offset().
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.core.BlockPos.MutableBlockPos;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.blockpredicates.StateTestingPredicate;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(StateTestingPredicate.class)
public abstract class MixinOffsetPredicate {
   @Shadow
   @Final
   protected Vec3i offset;

   @Shadow
   protected abstract boolean test(BlockState state);

   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason avoid BlockPos allocation */
   @Overwrite
   public final boolean test(LevelAccessor level, BlockPos blockPos) {
      if (blockPos instanceof MutableBlockPos mutable) {
         int savedX = mutable.getX();
         int savedY = mutable.getY();
         int savedZ = mutable.getZ();
         boolean res = this.test(level.getBlockState(mutable.set(savedX + this.offset.getX(), savedY + this.offset.getY(), savedZ + this.offset.getZ())));
         mutable.set(savedX, savedY, savedZ);
         return res;
      } else {
         return this.test(level.getBlockState(blockPos.offset(this.offset)));
      }
   }
}
