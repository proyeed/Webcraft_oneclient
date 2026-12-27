package org.codeberg.zenxarch.matcomp.compiler;

// W3 TEST ONLY probe (never shipped): W2's port plus [W3-PROBE] lines (config value, use counts per shape).
// W2 port (26.2 -> 26.3): one cache entry per program shape (26.2: per biome key of one height context). Counts uses
// and compiles the shape into a class once it was used more than MAX_INVOCATIONS_BEFORE_COMPILE times (zmatcomp's
// BlockStateRuleCacheKey.access).
import java.lang.invoke.MethodHandle;
import org.codeberg.zenxarch.matcomp.MaterialRuleCompilerConstants;
import org.codeberg.zenxarch.matcomp.compiler.cw.MaterialRuleClassWriter;
import org.codeberg.zenxarch.matcomp.compiler.ir.FlattenedMaterialRule;
import org.codeberg.zenxarch.matcomp.config.MaterialRuleCompilerConfig;

public final class MaterialRuleCompilerCacheHeightContextSpecific {
   private final int[] program;
   private int accessCount;
   private boolean failed;
   private static long PROBE_ACCESSES;
   volatile MethodHandle compiled;

   MaterialRuleCompilerCacheHeightContextSpecific(int[] program) {
      this.program = program;
   }

   /** @return the compiled constructor, or null while the shape still runs in the interpreter */
   synchronized MethodHandle access(MaterialRuleCompilerCache cache) {
      this.accessCount++;
      PROBE_ACCESSES++;
      if (PROBE_ACCESSES == 1 || (PROBE_ACCESSES & (PROBE_ACCESSES - 1)) == 0 || (this.accessCount & (this.accessCount - 1)) == 0) {
         System.out.println("[W3-PROBE] zmatcomp access #" + PROBE_ACCESSES + ": shape length " + this.program.length + " hash " + java.util.Arrays.hashCode(this.program)
            + " use " + this.accessCount + ", MAX_INVOCATIONS_BEFORE_COMPILE=" + MaterialRuleCompilerConfig.MAX_INVOCATIONS_BEFORE_COMPILE + ", compiled=" + (this.compiled != null) + ", failed=" + this.failed);
      }
      if (this.compiled == null && !this.failed && this.accessCount > MaterialRuleCompilerConfig.MAX_INVOCATIONS_BEFORE_COMPILE) {
         try {
            this.compiled = FlattenedMaterialRule.define(MaterialRuleClassWriter.compile(this.program));
            cache.compiledOne(this);
         } catch (Throwable t) {
            // zmatcomp logs and rethrows when a compiled rule fails; a class that cannot be defined keeps the program
            // in the interpreter (same results), and the error is logged so the run shows it.
            this.failed = true;
            MaterialRuleCompilerConstants.LOGGER.error("Could not compile surface rule program of length {}", this.program.length, t);
         }
      }
      return this.compiled;
   }

   synchronized void evict() {
      this.compiled = null;
      this.accessCount = 0;
   }
}
