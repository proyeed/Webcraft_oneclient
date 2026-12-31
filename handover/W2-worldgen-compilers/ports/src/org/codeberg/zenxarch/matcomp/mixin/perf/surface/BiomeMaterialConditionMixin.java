package org.codeberg.zenxarch.matcomp.mixin.perf.surface;

// W2 port (26.2 -> 26.3): SurfaceRules$BiomeConditionSource.apply(Context) -> material BiomeCondition.compile(MaterialRuleContext).
// 26.3 Webcraft compiles BiomeCondition itself inside MaterialSystem.compileOptimizedCondition (covered by the
// perf.compiler port); this overwrite is what every other compile path (rules nested in mod rules) gets.
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.BiomeCondition;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import org.codeberg.zenxarch.matcomp.rules.BiomePredicate;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;

@Mixin(BiomeCondition.class)
public abstract class BiomeMaterialConditionMixin {
   /** @author zenxarch (W2 port) @reason zmatcomp perf.surface: constant / single-biome predicates */
   @Overwrite
   public ConditionEvaluator compile(final MaterialRuleContext context) {
      return BiomePredicate.getSupplier(((BiomeCondition)(Object)this).biomes(), context);
   }
}
