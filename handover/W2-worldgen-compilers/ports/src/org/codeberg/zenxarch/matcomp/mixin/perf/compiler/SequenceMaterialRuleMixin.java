package org.codeberg.zenxarch.matcomp.mixin.perf.compiler;

// W2 port (26.2 -> 26.3): SurfaceRules$SequenceRuleSource.apply(Context) -> material SequenceRule.compile(MaterialRuleContext).
// Webcraft's MaterialSystem never calls SequenceRule.compile for its own trees (compileOptimizedRule flattens them, and
// perf.compiler.SurfaceBuilderMixin compiles those); this path is the one sequences nested inside mod rules take, as in
// 26.2 (priority 2000 above C2ME's sequence mixin, as in 26.2). No MaterialSystem is at hand here, so the program
// folds biome conditions against the context's possible biomes and leaves use their own compile().
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import net.minecraft.world.level.levelgen.material.rule.SequenceRule;
import org.codeberg.zenxarch.matcomp.compiler.ir.FlattenedMaterialRule;
import org.codeberg.zenxarch.matcomp.rules.BiomePredicate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;

@Mixin(value = SequenceRule.class, priority = 2000)
public abstract class SequenceMaterialRuleMixin {
   /** @author zenxarch (W2 port) @reason zmatcomp perf.compiler */
   @Overwrite
   public RuleEvaluator compile(final MaterialRuleContext context) {
      FlattenedMaterialRule flat = new FlattenedMaterialRule(null, context, null, null, context.possibleBiomes(), null, null);
      flat.push((SequenceRule)(Object)this, Integer.MIN_VALUE, Integer.MAX_VALUE);
      RuleEvaluator rule = flat.build();
      return rule != null ? rule : BiomePredicate.ALWAYS_NULL;
   }
}
