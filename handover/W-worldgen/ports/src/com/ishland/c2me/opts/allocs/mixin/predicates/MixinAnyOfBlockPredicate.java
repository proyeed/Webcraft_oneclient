package com.ishland.c2me.opts.allocs.mixin.predicates;

// W port (26.2 -> 26.3): BlockPredicate.test now takes LevelAccessor instead of WorldGenLevel.
import com.ishland.c2me.opts.allocs.common.ducks.CombinedBlockPredicateExtension;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.levelgen.blockpredicates.AnyOfPredicate;
import net.minecraft.world.level.levelgen.blockpredicates.BlockPredicate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;

@Mixin(AnyOfPredicate.class)
public abstract class MixinAnyOfBlockPredicate implements CombinedBlockPredicateExtension {
   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason avoid iterator allocation */
   @Overwrite
   public boolean test(LevelAccessor level, BlockPos blockPos) {
      for (BlockPredicate blockPredicate : this.c2me$getPredicatesArray()) {
         if (blockPredicate.test(level, blockPos)) {
            return true;
         }
      }
      return false;
   }
}
