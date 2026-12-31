package com.ishland.c2me.opts.allocs.mixin.predicates;

// W port (26.2 -> 26.3): BlockPredicate.test now takes LevelAccessor instead of WorldGenLevel.
// Body is C2ME's own: iterate the cached predicate array (no List iterator allocation).
import com.ishland.c2me.opts.allocs.common.ducks.CombinedBlockPredicateExtension;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.levelgen.blockpredicates.AllOfPredicate;
import net.minecraft.world.level.levelgen.blockpredicates.BlockPredicate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;

@Mixin(AllOfPredicate.class)
public abstract class MixinAllOfBlockPredicate implements CombinedBlockPredicateExtension {
   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason avoid iterator allocation */
   @Overwrite
   public boolean test(LevelAccessor level, BlockPos blockPos) {
      for (BlockPredicate blockPredicate : this.c2me$getPredicatesArray()) {
         if (!blockPredicate.test(level, blockPos)) {
            return false;
         }
      }
      return true;
   }
}
