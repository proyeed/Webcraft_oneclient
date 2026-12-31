package org.codeberg.zenxarch.matcomp.mixin.perf.surface;

// W2 port (26.2 -> 26.3): SurfaceRules$YConditionSource.apply(Context) -> material YCondition.compile(MaterialRuleContext).
// The anchor is resolved once at compile time (zmatcomp) instead of on every test (26.3's lazy condition).
import net.minecraft.world.level.levelgen.VerticalAnchor;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.condition.YCondition;
import org.codeberg.zenxarch.matcomp.rules.AboveYPredicate;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(YCondition.class)
public abstract class AboveYMaterialConditionMixin {
   @Shadow @Final private VerticalAnchor anchor;
   @Shadow @Final private int surfaceDepthMultiplier;
   @Shadow @Final private boolean addStoneDepth;

   /** @author zenxarch (W2 port) @reason zmatcomp perf.surface: AboveYPredicate */
   @Overwrite
   public ConditionEvaluator compile(final MaterialRuleContext context) {
      return new AboveYPredicate(context.resolveAnchorY(this.anchor), this.surfaceDepthMultiplier, this.addStoneDepth, context);
   }
}
