package org.codeberg.zenxarch.matcomp.mixin.perf.compiler;

// W2 port (26.2 -> 26.3) of zmatcomp perf.compiler: SurfaceSystem -> MaterialSystem.
// 26.2: this mixin gave SurfaceSystem the compiler cache, and SequenceMaterialRuleMixin routed SequenceRuleSource.apply
// into the compiler. 26.3 Webcraft compiles every surface rule tree in MaterialSystem.compileOptimizedRule, so the
// compiler hooks there: the outermost compileOptimizedRule call of a chunk is replaced by zmatcomp's flattened program
// (interpreted, then compiled to a class once its shape is hot). The flattener walks the tree in Webcraft's order with
// Webcraft's own steps, which this mixin exposes through MaterialRuleCompilerCacheHolder; while it runs, the nested
// compileOptimizedRule calls it makes for leaf rules (ore veins, bandlands, mod rules) run Webcraft's code (depth guard).
import java.util.List;
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.WorldGenerationContext;
import net.minecraft.world.level.levelgen.densityfunction.DensitySamplerSet;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.MaterialSystem;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.condition.MaterialCondition;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import org.codeberg.zenxarch.matcomp.compiler.MaterialRuleCompilerCache;
import org.codeberg.zenxarch.matcomp.compiler.MaterialRuleCompilerCacheHolder;
import org.codeberg.zenxarch.matcomp.compiler.ir.FlattenedMaterialRule;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(MaterialSystem.class)
public abstract class SurfaceBuilderMixin implements MaterialRuleCompilerCacheHolder {
   @Unique
   private static final ThreadLocal<int[]> zenxarch$depth = new ThreadLocal<>();

   @Shadow
   private static int evalStaticCondition(MaterialCondition rawCondition, Set<Holder<Biome>> possibleBiomes, int minEvalY, int maxEvalY,
                                          WorldGenerationContext generationContext) {
      throw new AbstractMethodError();
   }

   @Shadow
   private static ConditionEvaluator compileOptimizedCondition(MaterialCondition rawCondition, MaterialRuleContext context,
                                                               WorldGenerationContext generationContext) {
      throw new AbstractMethodError();
   }

   @Shadow
   private RuleEvaluator compileOptimizedRule(MaterialRule rawRule, MaterialRuleContext context, DensitySamplerSet cachingSamplers,
                                              DensityVolume narrowedVolume, Set<Holder<Biome>> possibleBiomes, int minEvalY, int maxEvalY,
                                              WorldGenerationContext generationContext, List<ScopedDensityBuffer> pooledBuffers) {
      throw new AbstractMethodError();
   }

   @Inject(method = "compileOptimizedRule", at = @At("HEAD"), cancellable = true)
   private void zenxarch$compileRule(MaterialRule rawRule, MaterialRuleContext context, DensitySamplerSet cachingSamplers, DensityVolume narrowedVolume,
                                     Set<Holder<Biome>> possibleBiomes, int minEvalY, int maxEvalY, WorldGenerationContext generationContext,
                                     List<ScopedDensityBuffer> pooledBuffers, CallbackInfoReturnable<RuleEvaluator> cir) {
      if (minEvalY > maxEvalY) return; // Webcraft returns null
      int[] depth = zenxarch$depth.get();
      if (depth == null) {
         depth = new int[1];
         zenxarch$depth.set(depth);
      }
      if (depth[0] > 0) return; // a leaf compiled for the flattener: Webcraft's code
      depth[0]++;
      try {
         FlattenedMaterialRule flat = new FlattenedMaterialRule(this, context, cachingSamplers, narrowedVolume, possibleBiomes, generationContext, pooledBuffers);
         flat.push(rawRule, minEvalY, maxEvalY);
         cir.setReturnValue(flat.build());
      } catch (Throwable t) {
         org.codeberg.zenxarch.matcomp.MaterialRuleCompilerConstants.LOGGER.error("zmatcomp: surface rule compile failed", t);
         throw t;
      } finally {
         depth[0]--;
      }
   }

   @Override
   public MaterialRuleCompilerCache zenxarch$getCache() {
      // one cache for all MaterialSystems: a compiled class depends only on the program shape. (26.2 kept one per
      // SurfaceSystem in a field initializer; in Webcraft the initializer of a mixin instance field did not run for
      // MaterialSystem, the field stayed null: browser run c, logs\\drive-c.out.console)
      return MaterialRuleCompilerCache.SHARED;
   }

   @Override
   public int zenxarch$evalStatic(MaterialCondition condition, Set<Holder<Biome>> possibleBiomes, int minY, int maxY, WorldGenerationContext generationContext) {
      return evalStaticCondition(condition, possibleBiomes, minY, maxY, generationContext);
   }

   @Override
   public ConditionEvaluator zenxarch$compileCondition(MaterialCondition condition, MaterialRuleContext context, WorldGenerationContext generationContext) {
      return compileOptimizedCondition(condition, context, generationContext);
   }

   @Override
   public RuleEvaluator zenxarch$compileLeaf(MaterialRule rule, MaterialRuleContext context, DensitySamplerSet cachingSamplers, DensityVolume narrowedVolume,
                                             Set<Holder<Biome>> possibleBiomes, int minY, int maxY, WorldGenerationContext generationContext,
                                             List<ScopedDensityBuffer> pooledBuffers) {
      return this.compileOptimizedRule(rule, context, cachingSamplers, narrowedVolume, possibleBiomes, minY, maxY, generationContext, pooledBuffers);
   }
}
