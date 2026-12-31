package org.codeberg.zenxarch.matcomp.compiler;

// W2 port (26.2 -> 26.3). zmatcomp ran a program shape through a generic pre-compiled method until the shape had
// been used MAX_INVOCATIONS_BEFORE_COMPILE times, then through its own generated class. In 26.3 this is that first
// stage: it runs the flat program (compiler.ir.FlattenedMaterialRule opcodes) directly.
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;

public final class PreCompileBlockStateRule implements RuleEvaluator {
   private final int[] program;
   private final ConditionEvaluator[] conditions;
   private final RuleEvaluator[] rules;
   private final Object[] constants;
   private final MaterialRuleContext ctx;

   public PreCompileBlockStateRule(int[] program, ConditionEvaluator[] conditions, RuleEvaluator[] rules, Object[] constants, MaterialRuleContext ctx) {
      this.program = program;
      this.conditions = conditions;
      this.rules = rules;
      this.constants = constants;
      this.ctx = ctx;
   }

   @SuppressWarnings("unchecked")
   public BlockState tryApply(int x, int y, int z) {
      int[] p = this.program;
      int pc = 0;
      int n = p.length;
      while (pc < n) {
         int op = p[pc];
         switch (op) {
            case 0: { // MATERIAL_RULE
               BlockState state = this.rules[p[pc + 1]].tryApply(x, y, z);
               if (state != null) return state;
               pc += 2;
               break;
            }
            case 1: // STATE_RULE
               return (BlockState)this.constants[p[pc + 1]];
            case 3: // CONDITION
               pc = this.conditions[p[pc + 1]].test() ? pc + 3 : p[pc + 2];
               break;
            case 6: // NOT_CONDITION
               pc = this.conditions[p[pc + 1]].test() ? p[pc + 2] : pc + 3;
               break;
            case 4: // BIOME_CONDITION
               pc = ((HolderSet<Biome>)this.constants[p[pc + 1]]).contains(this.ctx.getBiome()) ? pc + 3 : p[pc + 2];
               break;
            case 7: // NOT_BIOME_CONDITION
               pc = ((HolderSet<Biome>)this.constants[p[pc + 1]]).contains(this.ctx.getBiome()) ? p[pc + 2] : pc + 3;
               break;
            case 5: // SINGLE_BIOME_CONDITION
               pc = this.ctx.getBiome() == (Holder<Biome>)this.constants[p[pc + 1]] ? pc + 3 : p[pc + 2];
               break;
            case 8: // NOT_SINGLE_BIOME_CONDITION
               pc = this.ctx.getBiome() == (Holder<Biome>)this.constants[p[pc + 1]] ? p[pc + 2] : pc + 3;
               break;
            default:
               throw new IllegalStateException("Bad material rule opcode " + op + " at " + pc);
         }
      }
      return null;
   }
}
