package org.codeberg.zenxarch.matcomp.mixin.perf.surface;

// W2 port (26.2 -> 26.3): SurfaceRules$TestRuleSource.apply(Context) -> material ConditionRule.compile(MaterialRuleContext).
// Same folding as zmatcomp: an always-false condition makes the rule the shared null rule (its body is not compiled),
// an always-true one returns the body itself.
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.condition.MaterialCondition;
import net.minecraft.world.level.levelgen.material.rule.ConditionRule;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import org.codeberg.zenxarch.matcomp.rules.BiomePredicate;
import org.codeberg.zenxarch.matcomp.rules.ConditionalBlockStateRule;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(ConditionRule.class)
public abstract class ConditionMaterialRuleMixin {
   @Shadow @Final private MaterialCondition ifTrue;
   @Shadow @Final private MaterialRule thenRun;

   /** @author zenxarch (W2 port) @reason zmatcomp perf.surface: constant folding */
   @Overwrite
   public RuleEvaluator compile(final MaterialRuleContext context) {
      ConditionEvaluator condition = this.ifTrue.compile(context);
      if (condition == BiomePredicate.ALWAYS_FALSE) {
         return BiomePredicate.ALWAYS_NULL;
      }
      RuleEvaluator rule = this.thenRun.compile(context);
      if (rule == BiomePredicate.ALWAYS_NULL) {
         return rule;
      }
      return condition == BiomePredicate.ALWAYS_TRUE ? rule : new ConditionalBlockStateRule(condition, rule);
   }
}
