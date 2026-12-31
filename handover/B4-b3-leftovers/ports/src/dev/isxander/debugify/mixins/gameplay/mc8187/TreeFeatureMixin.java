package dev.isxander.debugify.mixins.gameplay.mc8187;

import com.llamalad7.mixinextras.expression.Definition;
import com.llamalad7.mixinextras.expression.Definitions;
import com.llamalad7.mixinextras.expression.Expression;
import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.llamalad7.mixinextras.sugar.Local;
import dev.isxander.debugify.Debugify;
import dev.isxander.debugify.fixes.BugFix;
import dev.isxander.debugify.fixes.FixCategory;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import net.minecraft.world.level.levelgen.feature.featuresize.FeatureSize;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

// Task B3 port to 26.3: getMaxFreeTreeHeight(WorldGenLevel, int maxTreeHeight, BlockPos) no longer takes the
// TreeConfiguration; TreeFeature holds the config's minimumSize itself. Same expression, same condition.
@BugFix(
   id = "MC-8187",
   category = FixCategory.GAMEPLAY,
   env = BugFix.Env.SERVER,
   modConflicts = "flwr-8187",
   description = "Two-by-two arrangements of jungle or spruce saplings cannot grow when there are adjacent blocks located north or west of the sapling formation"
)
@Mixin(TreeFeature.class)
public class TreeFeatureMixin {
   @Shadow @Final private FeatureSize minimumSize;

   @ModifyExpressionValue(method = "getMaxFreeTreeHeight", at = @At("MIXINEXTRAS:EXPRESSION"))
   @Definitions(
      {
            @Definition(id = "x", local = @Local(type = int.class, name = "x")),
            @Definition(id = "z", local = @Local(type = int.class, name = "z")),
            @Definition(id = "r", local = @Local(type = int.class, name = "r"))
      }
   )
   @Expression({"x = @(-r)", "z = @(-r)"})
   private int fixOffsetNew(int start, @Local(argsOnly = true, name = "maxTreeHeight") int maxTreeHeight) {
      return Debugify.isGameplayFixesEnabled() && start == -1 && this.minimumSize.getSizeAtHeight(maxTreeHeight, 0) == 1 ? 0 : start;
   }
}
