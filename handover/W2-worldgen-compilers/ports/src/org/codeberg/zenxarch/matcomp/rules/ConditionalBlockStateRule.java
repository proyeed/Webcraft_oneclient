package org.codeberg.zenxarch.matcomp.rules;

// W2 port (26.2 -> 26.3): SurfaceRules$Condition/$SurfaceRule -> material ConditionEvaluator/RuleEvaluator.
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;

public record ConditionalBlockStateRule(ConditionEvaluator condition, RuleEvaluator rule) implements RuleEvaluator {
   public BlockState tryApply(int x, int y, int z) {
      return this.condition.test() ? this.rule.tryApply(x, y, z) : null;
   }
}
