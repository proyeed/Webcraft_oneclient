package org.embeddedt.modernfix.common.mixin.perf.worldgen_allocation;

// W2 port (26.2 -> 26.3), supersedes W entry modernfix-NoiseChunkMixin.
// 26.2: NoiseChunk.wrap() memoised every wrapped DensityFunction in a java.util.HashMap (`wrapped`); ModernFix swapped
// that map for a fastutil Object2ObjectOpenHashMap (field initializer on the @Shadow @Mutable field) and replaced
// computeIfAbsent with get/put. 26.3: the memo is DensityFunctionCompiler.preparedCaches (filled with get/put by
// reuseOrPrepareCache), so ModernFix's map swap applies to that field.
// W2 change: the swap is done in an @Inject at the end of each constructor instead of a field initializer. In the W2
// browser runs Webcraft did not run a mixin's instance-field initializer (zmatcomp's MaterialSystem cache field stayed
// null, logs\drive-c.out.console), so with an initializer the map could silently stay a HashMap.
import it.unimi.dsi.fastutil.objects.Object2ObjectOpenHashMap;
import java.util.Map;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunction;
import net.minecraft.world.level.levelgen.densityfunction.DensityFunctionCompiler;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = DensityFunctionCompiler.class, priority = 100)
public abstract class NoiseChunkMixin {
   @Shadow
   @Final
   @Mutable
   private Map<DensityFunction, Object> preparedCaches;

   @Inject(method = "<init>", at = @At("RETURN"))
   private void modernfix$fastutilPreparedCaches(CallbackInfo ci) {
      this.preparedCaches = new Object2ObjectOpenHashMap<>(this.preparedCaches);
   }
}
