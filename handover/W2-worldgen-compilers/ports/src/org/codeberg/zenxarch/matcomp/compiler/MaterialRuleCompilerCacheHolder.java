package org.codeberg.zenxarch.matcomp.compiler;

// W2 port (26.2 -> 26.3). Implemented by MaterialSystem through mixin.perf.compiler.SurfaceBuilderMixin. Besides the
// compiler cache it hands the flattener (compiler.ir.FlattenedMaterialRule) Webcraft's own private MaterialSystem
// steps, so the compiled program folds, narrows and compiles leaves exactly as MaterialSystem.compileOptimizedRule does.
import java.util.List;
import java.util.Set;
import net.minecraft.core.Holder;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.WorldGenerationContext;
import net.minecraft.world.level.levelgen.densityfunction.DensitySamplerSet;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.ScopedDensityBuffer;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.condition.MaterialCondition;
import net.minecraft.world.level.levelgen.material.rule.MaterialRule;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;

public interface MaterialRuleCompilerCacheHolder {
   MaterialRuleCompilerCache zenxarch$getCache();

   /** MaterialSystem.evalStaticCondition: -1 never, 1 always, 0 unknown over [minY, maxY] and the possible biomes. */
   int zenxarch$evalStatic(MaterialCondition condition, Set<Holder<Biome>> possibleBiomes, int minY, int maxY, WorldGenerationContext generationContext);

   /** MaterialSystem.compileOptimizedCondition. */
   ConditionEvaluator zenxarch$compileCondition(MaterialCondition condition, MaterialRuleContext context, WorldGenerationContext generationContext);

   /** MaterialSystem.compileOptimizedRule itself (Webcraft's code) for a rule the program calls as a leaf. */
   RuleEvaluator zenxarch$compileLeaf(MaterialRule rule, MaterialRuleContext context, DensitySamplerSet cachingSamplers, DensityVolume narrowedVolume,
                                      Set<Holder<Biome>> possibleBiomes, int minY, int maxY, WorldGenerationContext generationContext,
                                      List<ScopedDensityBuffer> pooledBuffers);
}
