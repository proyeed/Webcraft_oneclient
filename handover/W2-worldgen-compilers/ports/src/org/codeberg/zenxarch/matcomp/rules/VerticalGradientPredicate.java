package org.codeberg.zenxarch.matcomp.rules;

// W2 port (26.2 -> 26.3): SurfaceRules$Condition/$Context -> material ConditionEvaluator/MaterialRuleContext.
// zmatcomp's vertical-gradient test with its allocation-free positional random (AllocFreeRandom gives the same float
// as factory.at(x, y, z).nextFloat() for Xoroshiro and Legacy factories); used by the compiler's flattener.
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.PositionalRandomFactory;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import org.codeberg.zenxarch.matcomp.util.AllocFreeRandom;

public record VerticalGradientPredicate(int trueAtAndBelow, int falseAtAndAbove, PositionalRandomFactory splitter, MaterialRuleContext context)
   implements ConditionEvaluator {
   public static ConditionEvaluator create(int trueAtAndBelow, int falseAtAndAbove, PositionalRandomFactory splitter, MaterialRuleContext context) {
      if (splitter instanceof XoroshiroRandomSource.XoroshiroPositionalRandomFactory xoro) {
         return new XoroshiroVerticalGradientPredicate(trueAtAndBelow, falseAtAndAbove, xoro.seedLo, xoro.seedHi, context);
      }
      if (splitter instanceof LegacyRandomSource.LegacyPositionalRandomFactory checked) {
         return new CheckedVerticalGradientPredicate(trueAtAndBelow, falseAtAndAbove, checked.seed, context);
      }
      return new VerticalGradientPredicate(trueAtAndBelow, falseAtAndAbove, splitter, context);
   }

   public boolean test() {
      int blockY = this.context.blockY();
      if (blockY <= this.trueAtAndBelow) return true;
      if (blockY >= this.falseAtAndAbove) return false;
      double probability = map(blockY, this.trueAtAndBelow, this.falseAtAndAbove);
      return this.splitter.at(this.context.blockX(), blockY, this.context.blockZ()).nextFloat() < probability;
   }

   public static double map(double value, double start, double end) {
      double delta = (value - start) / (end - start);
      return 1.0 - delta;
   }

   public record CheckedVerticalGradientPredicate(int trueAtAndBelow, int falseAtAndAbove, long seed, MaterialRuleContext context) implements ConditionEvaluator {
      public boolean test() {
         int blockY = this.context.blockY();
         if (blockY <= this.trueAtAndBelow) return true;
         if (blockY >= this.falseAtAndAbove) return false;
         double probability = VerticalGradientPredicate.map(blockY, this.trueAtAndBelow, this.falseAtAndAbove);
         return AllocFreeRandom.nextFloatChecked(this.seed, this.context.blockX(), blockY, this.context.blockZ()) < probability;
      }
   }

   public record XoroshiroVerticalGradientPredicate(int trueAtAndBelow, int falseAtAndAbove, long seedLo, long seedHi, MaterialRuleContext context)
      implements ConditionEvaluator {
      public boolean test() {
         int blockY = this.context.blockY();
         if (blockY <= this.trueAtAndBelow) return true;
         if (blockY >= this.falseAtAndAbove) return false;
         double probability = VerticalGradientPredicate.map(blockY, this.trueAtAndBelow, this.falseAtAndAbove);
         return AllocFreeRandom.nextFloatXoroshiro(this.seedLo, this.seedHi, this.context.blockX(), blockY, this.context.blockZ()) < probability;
      }
   }
}
