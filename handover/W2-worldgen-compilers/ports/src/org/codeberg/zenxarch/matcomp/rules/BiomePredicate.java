package org.codeberg.zenxarch.matcomp.rules;

// W2 port (26.2 -> 26.3) of zmatcomp's BiomePredicate: SurfaceRules$Condition / $SurfaceRule / $Context became
// 26.3's material ConditionEvaluator / RuleEvaluator / MaterialRuleContext. Logic unchanged: a biome condition is
// constant false / true when no / every possible biome of the chunk matches, a reference compare when exactly one
// possible biome matches, else HolderSet.contains.
import java.util.Objects;
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;

public final class BiomePredicate {
   public static final ConditionEvaluator ALWAYS_TRUE = new BiomePredicate.ConstantBooleanSupplier(true);
   public static final ConditionEvaluator ALWAYS_FALSE = new BiomePredicate.ConstantBooleanSupplier(false);
   public static final RuleEvaluator ALWAYS_NULL = new BiomePredicate.NullBlockStateRule();

   public static ConditionEvaluator getSupplier(HolderSet<Biome> entryList, MaterialRuleContext context) {
      Set<Holder<Biome>> includedBiomes = context.possibleBiomes();
      if (includedBiomes != null) {
         int count = 0;
         Holder<Biome> lastValid = null;
         for (Holder<Biome> entry : includedBiomes) {
            if (entryList.contains(entry)) {
               count++;
               lastValid = entry;
            }
         }
         if (count == 0) return ALWAYS_FALSE;
         if (count == includedBiomes.size()) return ALWAYS_TRUE;
         if (count == 1) return new BiomePredicate.SingleBiomePredicate(Objects.requireNonNull(lastValid), context);
      }
      return new VanillaBiomePredicate(entryList, context);
   }

   public record ConstantBooleanSupplier(boolean result) implements ConditionEvaluator {
      public boolean test() {
         return this.result;
      }
   }

   public record NullBlockStateRule() implements RuleEvaluator {
      public BlockState tryApply(int x, int y, int z) {
         return null;
      }
   }

   public record SingleBiomePredicate(Holder<Biome> biome, MaterialRuleContext context) implements ConditionEvaluator {
      public boolean test() {
         return this.context.getBiome() == this.biome;
      }
   }
}
