package org.codeberg.zenxarch.matcomp.compiler.ir;

// W2 port (26.2 -> 26.3) of zmatcomp's FlattenedMaterialRule: flattens a material rule tree into one flat program
// (condition jumps, block results, leaf rules), which MaterialRuleCompilerCache runs in the interpreter
// (PreCompileBlockStateRule) and, once a program shape is hot, as a generated class (cw.MaterialRuleClassWriter).
//
// 26.2 zmatcomp flattened SurfaceRules$RuleSource trees once and specialised the biome tests per chunk. In 26.3,
// Webcraft's MaterialSystem.compileOptimizedRule already specialises per chunk (static folding against the chunk's
// possible biomes and the evaluated Y range, Y-range narrowing below conditions, flattened sequences). To keep its
// evaluation order and results the flattener walks the tree exactly as compileOptimizedRule / collectSequenceRules
// do, in the same order, using Webcraft's own steps through MaterialRuleCompilerCacheHolder (static fold, condition
// compiler, leaf compiler for ore veins / bandlands / mod rules). zmatcomp's own biome specialisation is kept:
// a biome test that only one possible biome can pass becomes a reference compare.
// Without a holder (SequenceRule.compile reached from a mod rule) leaves use their own compile() and only the biome
// fold applies, as in zmatcomp's 26.2 SequenceRuleSource.apply path.
import it.unimi.dsi.fastutil.ints.IntArrayList;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.WorldGenerationContext;
import net.minecraft.world.level.levelgen.densityfunction.DensitySamplerSet;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.BiomeCondition;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.condition.MaterialCondition;
import net.minecraft.world.level.levelgen.material.condition.NotCondition;
import net.minecraft.world.level.levelgen.material.condition.VerticalGradientCondition;
import net.minecraft.world.level.levelgen.material.condition.YCondition;
import net.minecraft.world.level.levelgen.material.rule.BandlandsRule;
import net.minecraft.world.level.levelgen.material.rule.BlockRule;
import net.minecraft.world.level.levelgen.material.rule.ConditionRule;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import net.minecraft.world.level.levelgen.material.rule.SequenceRule;
import org.codeberg.zenxarch.matcomp.compiler.MaterialRuleCompilerCache;
import org.codeberg.zenxarch.matcomp.compiler.MaterialRuleCompilerCacheHolder;
import org.codeberg.zenxarch.matcomp.rules.VerticalGradientPredicate;

public final class FlattenedMaterialRule {
   /** r[i].tryApply(x, y, z); return it when not null */
   public static final int MATERIAL_RULE = 0;
   /** return (BlockState) k[i] */
   public static final int STATE_RULE = 1;
   /** OP i end: when the test fails, continue at end */
   public static final int CONDITION = 3;
   public static final int BIOME_CONDITION = 4;
   public static final int SINGLE_BIOME_CONDITION = 5;
   public static final int NOT_CONDITION = 6;
   public static final int NOT_BIOME_CONDITION = 7;
   public static final int NOT_SINGLE_BIOME_CONDITION = 8;

   private final MaterialRuleCompilerCacheHolder system;
   private final MaterialRuleContext context;
   private final DensitySamplerSet cachingSamplers;
   private final DensityVolume narrowedVolume;
   private final Set<Holder<Biome>> possibleBiomes;
   private final WorldGenerationContext generationContext;
   private final List<ScopedDensityBuffer> pooledBuffers;
   public final IntArrayList program = new IntArrayList(64);
   public final List<ConditionEvaluator> conditions = new ArrayList<>();
   public final List<RuleEvaluator> rules = new ArrayList<>();
   public final List<Object> constants = new ArrayList<>();
   private RuleEvaluator onlyEvaluator;

   public FlattenedMaterialRule(MaterialRuleCompilerCacheHolder system, MaterialRuleContext context, DensitySamplerSet cachingSamplers,
                                DensityVolume narrowedVolume, Set<Holder<Biome>> possibleBiomes, WorldGenerationContext generationContext,
                                List<ScopedDensityBuffer> pooledBuffers) {
      this.system = system;
      this.context = context;
      this.cachingSamplers = cachingSamplers;
      this.narrowedVolume = narrowedVolume;
      this.possibleBiomes = possibleBiomes;
      this.generationContext = generationContext;
      this.pooledBuffers = pooledBuffers;
   }

   public static int invertOpcode(int opcode) {
      switch (opcode) {
         case CONDITION: return NOT_CONDITION;
         case BIOME_CONDITION: return NOT_BIOME_CONDITION;
         case SINGLE_BIOME_CONDITION: return NOT_SINGLE_BIOME_CONDITION;
         case NOT_CONDITION: return CONDITION;
         case NOT_BIOME_CONDITION: return BIOME_CONDITION;
         case NOT_SINGLE_BIOME_CONDITION: return SINGLE_BIOME_CONDITION;
         default: throw new IllegalStateException("Not a jump opcode");
      }
   }

   private static MaterialRule unwrap(MaterialRule rule) {
      while (rule instanceof MaterialRule.HolderHolder hh) rule = hh.holder().value();
      return rule;
   }

   private static MaterialCondition unwrap(MaterialCondition condition) {
      while (condition instanceof MaterialCondition.HolderHolder hh) condition = hh.holder().value();
      return condition;
   }

   /** compileOptimizedRule(rule, ..., minY, maxY): emits its program; true when the emitted code always returns
    *  (collectSequenceRules' "stop here", which only sequences and statically true conditions pass on). */
   public boolean push(MaterialRule rawRule, int minY, int maxY) {
      if (minY > maxY) return false;
      MaterialRule rule = unwrap(rawRule);
      if (rule instanceof SequenceRule seq) {
         List<MaterialRule> children = seq.sequence();
         for (int i = 0, n = children.size(); i < n; i++) {
            if (this.pushInSequence(children.get(i), minY, maxY)) return true;
         }
         return false;
      } else if (rule instanceof ConditionRule cr) {
         return this.pushCondition(cr, minY, maxY);
      } else if (rule instanceof BlockRule block) {
         this.pushState(block);
         return true;
      } else {
         this.pushLeaf(rule, minY, maxY);
         return false;
      }
   }

   /** collectSequenceRules for one child */
   private boolean pushInSequence(MaterialRule rawRule, int minY, int maxY) {
      MaterialRule rule = unwrap(rawRule);
      if (rule instanceof SequenceRule) {
         return this.push(rule, minY, maxY);
      } else if (rule instanceof ConditionRule cr) {
         int staticResult = this.evalStatic(cr.ifTrue(), minY, maxY);
         if (staticResult == -1) return false;
         if (staticResult == 1) return this.pushInSequence(cr.thenRun(), minY, maxY);
         this.pushCondition(cr, minY, maxY);
         return false;
      } else if (rule instanceof BlockRule block) {
         this.pushState(block);
         return true;
      } else if (rule instanceof BandlandsRule) {
         this.addLeaf(rule.compile(this.context));
         return true;
      } else {
         this.pushLeaf(rule, minY, maxY);
         return false;
      }
   }

   /** compileOptimizedRule for a ConditionRule */
   private boolean pushCondition(ConditionRule cr, int minY, int maxY) {
      if (minY > maxY) return false;
      MaterialCondition cond = unwrap(cr.ifTrue());
      int staticResult = this.evalStatic(cond, minY, maxY);
      if (staticResult == -1) return false;
      if (staticResult == 1) return this.push(cr.thenRun(), minY, maxY);
      int childMinY = minY;
      int childMaxY = maxY;
      if (this.system != null) {
         if (cond instanceof YCondition yc && yc.surfaceDepthMultiplier() == 0 && !yc.addStoneDepth()) {
            childMinY = Math.max(childMinY, yc.anchor().resolveY(this.generationContext));
         } else if (cond instanceof VerticalGradientCondition vgc) {
            int trueAtAndBelow = vgc.trueAtAndBelow().resolveY(this.generationContext);
            int falseAtAndAbove = vgc.falseAtAndAbove().resolveY(this.generationContext);
            childMaxY = Math.min(childMaxY, Math.max(trueAtAndBelow, falseAtAndAbove - 1));
         } else if (cond instanceof NotCondition nc) {
            MaterialCondition inner = unwrap(nc.target());
            if (inner instanceof YCondition yc && yc.surfaceDepthMultiplier() == 0 && !yc.addStoneDepth()) {
               childMaxY = Math.min(childMaxY, yc.anchor().resolveY(this.generationContext) - 1);
            } else if (inner instanceof VerticalGradientCondition vgc) {
               childMinY = Math.max(childMinY, vgc.trueAtAndBelow().resolveY(this.generationContext) + 1);
            }
         }
      }
      if (childMinY > childMaxY) return false;
      // header first, body next, condition compiled last (compileOptimizedRule compiles the body before the condition)
      int header = this.program.size();
      this.program.add(CONDITION);
      this.program.add(0);
      this.program.add(0);
      int bodyStart = this.program.size();
      RuleEvaluator savedOnly = this.onlyEvaluator;
      this.push(cr.thenRun(), childMinY, childMaxY);
      if (this.program.size() == bodyStart) {
         this.program.size(header); // empty body: compileOptimizedRule returns null for the whole rule
         this.onlyEvaluator = savedOnly;
         return false;
      }
      boolean negate = false;
      MaterialCondition test = cond;
      while (test instanceof NotCondition nc) {
         negate = !negate;
         test = unwrap(nc.target());
      }
      int opcode;
      int index;
      if (test instanceof BiomeCondition bc) {
         Holder<Biome> single = this.singlePossibleMatch(bc.biomes());
         if (single != null) {
            opcode = SINGLE_BIOME_CONDITION;
            index = this.constant(single);
         } else {
            opcode = BIOME_CONDITION;
            index = this.constant(bc.biomes());
         }
      } else if (test instanceof VerticalGradientCondition vgc) {
         // zmatcomp's static vertical-gradient condition: allocation-free positional random, same float as at(x,y,z).nextFloat()
         opcode = CONDITION;
         index = this.conditions.size();
         this.conditions.add(VerticalGradientPredicate.create(this.context.resolveAnchorY(vgc.trueAtAndBelow()), this.context.resolveAnchorY(vgc.falseAtAndAbove()),
                                                              this.context.getOrCreateRandomFactory(vgc.randomName()), this.context));
      } else {
         opcode = CONDITION;
         index = this.conditions.size();
         this.conditions.add(this.system != null ? this.system.zenxarch$compileCondition(test, this.context, this.generationContext) : test.compile(this.context));
      }
      this.program.set(header, negate ? invertOpcode(opcode) : opcode);
      this.program.set(header + 1, index);
      this.program.set(header + 2, this.program.size());
      this.onlyEvaluator = null;
      return false;
   }

   private int evalStatic(MaterialCondition condition, int minY, int maxY) {
      if (this.system != null) {
         return this.system.zenxarch$evalStatic(condition, this.possibleBiomes, minY, maxY, this.generationContext);
      }
      // no MaterialSystem (SequenceRule.compile): the biome fold only, as zmatcomp's BiomePredicate
      MaterialCondition cond = unwrap(condition);
      if (cond instanceof NotCondition nc) return -this.evalStatic(nc.target(), minY, maxY);
      if (!(cond instanceof BiomeCondition bc) || this.possibleBiomes == null) return 0;
      int count = 0;
      for (Holder<Biome> biome : this.possibleBiomes) {
         if (bc.biomes().contains(biome)) count++;
      }
      return count == 0 ? -1 : count == this.possibleBiomes.size() ? 1 : 0;
   }

   /** the one possible biome of this chunk that the set contains, or null (zmatcomp's SINGLE biome key) */
   private Holder<Biome> singlePossibleMatch(HolderSet<Biome> biomes) {
      if (this.possibleBiomes == null) return null;
      Holder<Biome> found = null;
      for (Holder<Biome> biome : this.possibleBiomes) {
         if (biomes.contains(biome)) {
            if (found != null) return null;
            found = biome;
         }
      }
      return found;
   }

   private void pushState(BlockRule block) {
      boolean first = this.program.isEmpty();
      this.program.add(STATE_RULE);
      this.program.add(this.constant(block.resultState()));
      this.onlyEvaluator = first ? block.compile(this.context) : null;
   }

   private void pushLeaf(MaterialRule rule, int minY, int maxY) {
      this.addLeaf(this.system != null
         ? this.system.zenxarch$compileLeaf(rule, this.context, this.cachingSamplers, this.narrowedVolume, this.possibleBiomes, minY, maxY,
                                            this.generationContext, this.pooledBuffers)
         : rule.compile(this.context));
   }

   private void addLeaf(RuleEvaluator evaluator) {
      if (evaluator == null) return;
      boolean first = this.program.isEmpty();
      this.program.add(MATERIAL_RULE);
      this.program.add(this.rules.size());
      this.rules.add(evaluator);
      this.onlyEvaluator = first ? evaluator : null;
   }

   private int constant(Object value) {
      for (int i = 0; i < this.constants.size(); i++) {
         if (this.constants.get(i) == value) return i;
      }
      this.constants.add(value);
      return this.constants.size() - 1;
   }

   /** The evaluator compileOptimizedRule would return: null for an empty program, the one leaf / block rule itself
    *  for a one-step program (Webcraft returns those directly too), else the flat program. */
   public RuleEvaluator build() {
      if (this.program.isEmpty()) return null;
      if (this.program.size() == 2 && this.onlyEvaluator != null) return this.onlyEvaluator;
      MaterialRuleCompilerCache cache = this.system != null ? this.system.zenxarch$getCache() : MaterialRuleCompilerCache.SHARED;
      return cache.create(this.program.toIntArray(), this.conditions.toArray(new ConditionEvaluator[0]), this.rules.toArray(new RuleEvaluator[0]),
                          this.constants.toArray(), this.context);
   }

   /** Defines a generated rule class in this package (hidden class) and returns its constructor
    *  (ConditionEvaluator[], RuleEvaluator[], Object[], MaterialRuleContext)RuleEvaluator. */
   public static MethodHandle define(byte[] classBytes) throws ReflectiveOperationException {
      MethodHandles.Lookup lookup = MethodHandles.lookup().defineHiddenClass(classBytes, true);
      return lookup.findConstructor(lookup.lookupClass(),
            MethodType.methodType(void.class, ConditionEvaluator[].class, RuleEvaluator[].class, Object[].class, MaterialRuleContext.class))
         .asType(MethodType.methodType(RuleEvaluator.class, ConditionEvaluator[].class, RuleEvaluator[].class, Object[].class, MaterialRuleContext.class));
   }
}
