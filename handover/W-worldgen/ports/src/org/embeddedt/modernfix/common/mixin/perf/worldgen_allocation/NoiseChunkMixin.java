package org.embeddedt.modernfix.common.mixin.perf.worldgen_allocation;

// W port (26.2 -> 26.3). 26.2: NoiseChunk.wrap() memoised every wrapped DensityFunction in a java.util.HashMap
// (`wrapped`) via computeIfAbsent; ModernFix swapped that map for a fastutil Object2ObjectOpenHashMap and replaced
// computeIfAbsent with get/put (less allocation, no recursive-computeIfAbsent hazard while wrapNew recurses).
// 26.3: NoiseChunk no longer wraps functions; the memo moved to DensityFunctionCompiler.preparedCaches
// (DensityFunction -> PreparedCache, filled by reuseOrPrepareCache with get/put while prepareCache recurses).
// This port applies ModernFix's change to that map: the same fastutil map replaces the HashMap. The lookup
// semantics (equals/hashCode of the key function) are unchanged, so the compiled samplers are identical.
import it.unimi.dsi.fastutil.objects.Object2ObjectOpenHashMap;
import java.util.Map;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunctionCompiler;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;

@Mixin(value = DensityFunctionCompiler.class, priority = 100)
public abstract class NoiseChunkMixin {
   @Shadow
   @Final
   @Mutable
   private Map<DensityFunction, Object> preparedCaches = new Object2ObjectOpenHashMap<>();
}
