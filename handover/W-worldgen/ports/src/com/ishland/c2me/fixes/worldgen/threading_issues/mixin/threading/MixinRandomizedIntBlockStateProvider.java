package com.ishland.c2me.fixes.worldgen.threading_issues.mixin.threading;

// W port (26.2 -> 26.3): getState takes LevelAccessor instead of WorldGenLevel, and `source` is now a
// Holder<BlockStateProvider> (read with .value()). The fix is C2ME's own: read the lazily-resolved
// `property` field once into a local so a concurrent writer cannot make it null between check and use.
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.util.RandomSource;
import net.minecraft.util.valueproviders.IntProvider;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.levelgen.feature.stateproviders.BlockStateProvider;
import net.minecraft.world.level.levelgen.feature.stateproviders.RandomizedIntStateProvider;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(RandomizedIntStateProvider.class)
public abstract class MixinRandomizedIntBlockStateProvider {
   @Shadow
   private IntegerProperty property;
   @Shadow
   @Final
   private Holder<BlockStateProvider> source;
   @Shadow
   @Final
   private String propertyName;
   @Shadow
   @Final
   private IntProvider values;

   @Shadow
   private static IntegerProperty findProperty(BlockState state, String propertyName) {
      throw new AbstractMethodError();
   }

   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason thread-safe lazy property */
   @Overwrite
   public BlockState getState(LevelAccessor level, RandomSource random, BlockPos pos) {
      BlockState unmodifiedState = this.source.value().getState(level, random, pos);
      IntegerProperty propertyLocal = this.property;
      if (propertyLocal == null || !unmodifiedState.hasProperty(propertyLocal)) {
         IntegerProperty property = findProperty(unmodifiedState, this.propertyName);
         if (property == null) {
            return unmodifiedState;
         }
         propertyLocal = this.property = property;
      }
      return unmodifiedState.setValue(propertyLocal, this.values.sample(random));
   }
}
