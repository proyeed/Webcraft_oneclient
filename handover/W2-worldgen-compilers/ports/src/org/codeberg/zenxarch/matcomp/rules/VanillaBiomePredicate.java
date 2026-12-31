package org.codeberg.zenxarch.matcomp.rules;

// W2 port (26.2 -> 26.3): SurfaceRules$Condition/$Context -> material ConditionEvaluator/MaterialRuleContext.
import net.minecraft.core.HolderSet;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;

public record VanillaBiomePredicate(HolderSet<Biome> biomes, MaterialRuleContext context) implements ConditionEvaluator {
   public boolean test() {
      return this.biomes.contains(this.context.getBiome());
   }
}
