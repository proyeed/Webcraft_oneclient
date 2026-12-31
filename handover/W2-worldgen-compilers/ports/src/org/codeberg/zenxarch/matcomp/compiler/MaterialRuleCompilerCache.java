package org.codeberg.zenxarch.matcomp.compiler;

// W2 port (26.2 -> 26.3): the compiler cache, keyed by program shape (the flat int[] program; the per-chunk
// evaluators and constants are passed to the instance). Holds at most MAX_CACHE_SIZE compiled classes, least
// recently compiled first out, as zmatcomp's compileCache.
import it.unimi.dsi.fastutil.Hash.Strategy;
import it.unimi.dsi.fastutil.objects.Object2ObjectOpenCustomHashMap;
import java.lang.invoke.MethodHandle;
import java.util.ArrayDeque;
import java.util.Arrays;
import net.minecraft.world.level.levelgen.material.MaterialRuleContext;
import net.minecraft.world.level.levelgen.material.condition.ConditionEvaluator;
import net.minecraft.world.level.levelgen.material.rule.RuleEvaluator;
import org.codeberg.zenxarch.matcomp.MaterialRuleCompilerConstants;
import org.codeberg.zenxarch.matcomp.config.MaterialRuleCompilerConfig;

public final class MaterialRuleCompilerCache {
   private static final Strategy<MaterialRuleCompilerCache.CacheKey> PROGRAM_STRATEGY = new Strategy<MaterialRuleCompilerCache.CacheKey>() {
      public boolean equals(MaterialRuleCompilerCache.CacheKey a, MaterialRuleCompilerCache.CacheKey b) {
         if (a == b) return true;
         return a != null && b != null && Arrays.equals(a.program(), b.program());
      }

      public int hashCode(MaterialRuleCompilerCache.CacheKey key) {
         return Arrays.hashCode(key.program());
      }
   };
   /** used by SequenceRule.compile (no MaterialSystem at hand) */
   public static final MaterialRuleCompilerCache SHARED = new MaterialRuleCompilerCache();
   private final Object2ObjectOpenCustomHashMap<MaterialRuleCompilerCache.CacheKey, MaterialRuleCompilerCacheHeightContextSpecific> cache =
      new Object2ObjectOpenCustomHashMap<>(PROGRAM_STRATEGY);
   private final ArrayDeque<MaterialRuleCompilerCacheHeightContextSpecific> compiledOrder = new ArrayDeque<>();
   private int compiledCount;

   private MaterialRuleCompilerCache() {
   }

   public static MaterialRuleCompilerCache create() {
      return new MaterialRuleCompilerCache();
   }

   private synchronized MaterialRuleCompilerCacheHeightContextSpecific get(int[] program) {
      MaterialRuleCompilerCache.CacheKey key = new MaterialRuleCompilerCache.CacheKey(program);
      MaterialRuleCompilerCacheHeightContextSpecific entry = this.cache.get(key);
      if (entry == null) {
         entry = new MaterialRuleCompilerCacheHeightContextSpecific(program);
         this.cache.put(key, entry);
      }
      return entry;
   }

   synchronized void compiledOne(MaterialRuleCompilerCacheHeightContextSpecific entry) {
      this.compiledOrder.addLast(entry);
      this.compiledCount++;
      if (this.compiledCount == 1 || (this.compiledCount & (this.compiledCount - 1)) == 0) {
         MaterialRuleCompilerConstants.LOGGER.info("Compiled {} surface rule programs (cache size {})", this.compiledCount, MaterialRuleCompilerConfig.MAX_CACHE_SIZE);
      }
      // shortcut: at least 1 compiled class is kept even when MAX_CACHE_SIZE scales to 0 on a small heap; revisit if the browser heap reports < 1 GB.
      while (this.compiledOrder.size() > Math.max(MaterialRuleCompilerConfig.MAX_CACHE_SIZE, 1)) {
         MaterialRuleCompilerCacheHeightContextSpecific old = this.compiledOrder.pollFirst();
         if (old != entry) old.evict();
      }
   }

   /** The evaluator for one chunk: the compiled class once the shape is hot, the interpreter before. */
   public RuleEvaluator create(int[] program, ConditionEvaluator[] conditions, RuleEvaluator[] rules, Object[] constants, MaterialRuleContext ctx) {
      MethodHandle ctor = this.get(program).access(this);
      if (ctor != null) {
         try {
            return (RuleEvaluator)ctor.invokeExact(conditions, rules, constants, ctx);
         } catch (Throwable t) {
            MaterialRuleCompilerConstants.LOGGER.error("Compiled surface rule failed", t);
            throw new IllegalStateException(t);
         }
      }
      return new PreCompileBlockStateRule(program, conditions, rules, constants, ctx);
   }

   private record CacheKey(int[] program) {
   }
}
