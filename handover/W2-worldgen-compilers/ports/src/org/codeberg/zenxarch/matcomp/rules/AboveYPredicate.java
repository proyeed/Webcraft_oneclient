package org.codeberg.zenxarch.matcomp.rules;

// W2 port (26.2 -> 26.3): reads 26.3 MaterialRuleContext's getters instead of 26.2 SurfaceRules$Context fields.
// Same test as zmatcomp and as 26.3 YCondition.compile (which wraps it in a per-Y lazy cache).
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;

public record AboveYPredicate(int y, int surfaceDepthMultiplier, boolean addStoneDepth, MaterialRuleContext context) implements ConditionEvaluator {
   public boolean test() {
      return this.context.blockY() + (this.addStoneDepth ? this.context.stoneDepthAbove() : 0)
         >= this.y + this.context.surfaceDepth() * this.surfaceDepthMultiplier;
   }
}
