package com.ishland.c2me.opts.dfc.mixin;

// C11 port (26.2 -> 26.3) of C2ME opts-dfc MixinChunkNoiseSampler, target NoiseChunk (Webcraft's port class and
// Mojang's class have the same members this mixin uses).
//
// 26.2 NoiseChunk built a per-chunk copy of the router (7 mapAll call sites in <init> and cachedClimateSampler) and
// stepped a list of NoiseInterpolators per block (updateForY/X/Z, swapSlices). 26.3 NoiseChunk holds one DensityVolume,
// its buffer pool, a SamplerContext and the DensitySamplerSet from RandomState.samplersWithContext; it compiles nothing
// and steps nothing (InterpolatedFunction$Sampler interpolates a whole volume itself).
//
// Injector map, 26.2 -> 26.3:
//   modifyVisitor1 / modifyVisitor2 (wrap the per-chunk Visitor in DelegatingBlendingCachingAwareVisitor: per-chunk
//     dedupe of compiled entries + blending flag)  ->  modifyVisitor1: @WrapOperation on the one 26.3 site that
//     builds the chunk's bound functions, RandomState.samplersWithContext in <init>; the returned set is wrapped in
//     DelegatingBlendingCachingAwareVisitor (one Bound per function per chunk; blending = Blender.CONTEXT_KEY set).
//     26.3 has no second site (the aquifer, the surface system and doFill all receive this same set), so 26.2's
//     modifyVisitor2 sites are covered by the same wrap.
//   wrapFinalFinalDensity0..3 (substitute C2ME's precompiled finalDensity+beardifier for the per-chunk
//     cacheAllInCell(add(finalDensity, beardifier)))  ->  wrapFinalFinalDensity: @Inject <init> RETURN hands the
//     router's finalDensity and its c2me$getFinalFinalDensity() (C9 MixinNoiseRouter) to the set, which answers every
//     request for finalDensity with the final-final density's single binding.
//   protectInterpolationLoop (no new wrapping while the chunk interpolates)  ->  @Inject close() HEAD: after close no
//     new binding may be created (the chunk's buffer pool is back in RandomState).
//   @Overwrite updateForY/X/Z, swapSlices (array loop over the chunk's interpolators)  ->  26.3 has neither the
//     methods nor the list; the per-cell interpolator state C2ME stepped lives on in
//     MixinChunkNoiseSamplerDensityInterpolator (InterpolatedFunction$Sampler).
// Ducks: IDfcObjectCacheCapable (one C2ME DfcObjectCache per chunk, created on first use: Webcraft does not run a
// mixin's field initializers), ICoordinatesFilling / IPreloadedCoordinates (block coordinates of every point of the
// chunk's DensityVolume, in 26.3's index order, filled once: the volume is final).
import com.ishland.c2me.opts.dfc.common.ducks.ICoordinatesFilling;
import com.ishland.c2me.opts.dfc.common.ducks.IDfcObjectCacheCapable;
import com.ishland.c2me.opts.dfc.common.ducks.IPreloadedCoordinates;
import com.ishland.c2me.opts.dfc.common.ducks.NoiseRouterExtension;
import com.ishland.c2me.opts.dfc.common.gen.DelegatingBlendingCachingAwareVisitor;
import com.ishland.c2me.opts.dfc.common.gen.jvm.util.DfcObjectCache;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import it.unimi.dsi.fastutil.objects.Reference2ReferenceOpenHashMap;
import net.minecraft.world.level.levelgen.Aquifer;
import net.minecraft.world.level.levelgen.Beardifier;
import net.minecraft.world.level.levelgen.NoiseChunk;
import net.minecraft.world.level.levelgen.NoiseGeneratorSettings;
import net.minecraft.world.level.levelgen.NoiseRouter;
import net.minecraft.world.level.levelgen.RandomState;
import net.minecraft.world.level.levelgen.blending.Blender;
import net.minecraft.world.level.levelgen.densityfunction.DensitySamplerSet;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(NoiseChunk.class)
public abstract class MixinChunkNoiseSampler implements IDfcObjectCacheCapable, ICoordinatesFilling, IPreloadedCoordinates {
   @Shadow
   @Final
   private DensityVolume volume;
   @Shadow
   @Final
   private DensitySamplerSet cachingSamplers;
   @Unique
   private DfcObjectCache c2Me$dfcObjectCache;
   @Unique
   private int[] c2me$cachedXArray;
   @Unique
   private int[] c2me$cachedYArray;
   @Unique
   private int[] c2me$cachedZArray;

   @Override
   public DfcObjectCache c2me$getDfcObjectCache() {
      DfcObjectCache cache = this.c2Me$dfcObjectCache;
      if (cache == null) {
         cache = this.c2Me$dfcObjectCache = new DfcObjectCache.Impl();
      }
      return cache;
   }

   @Override
   public void c2me$fillCoordinates(int[] x, int[] y, int[] z) {
      ((ICoordinatesFilling) (Object) this.volume).c2me$fillCoordinates(x, y, z);
   }

   @Unique
   private void c2me$reloadCachedArrays() {
      if (this.c2me$cachedXArray == null || this.c2me$cachedYArray == null || this.c2me$cachedZArray == null) {
         int length = this.volume.size();
         DfcObjectCache dfcObjectCache = this.c2me$getDfcObjectCache();
         int[] x = dfcObjectCache.getIntArray(length, false);
         int[] y = dfcObjectCache.getIntArray(length, false);
         int[] z = dfcObjectCache.getIntArray(length, false);
         this.c2me$fillCoordinates(x, y, z);
         this.c2me$cachedXArray = x;
         this.c2me$cachedYArray = y;
         this.c2me$cachedZArray = z;
      }
   }

   @Override
   public int[] c2me$getXArray() {
      this.c2me$reloadCachedArrays();
      return this.c2me$cachedXArray;
   }

   @Override
   public int[] c2me$getYArray() {
      this.c2me$reloadCachedArrays();
      return this.c2me$cachedYArray;
   }

   @Override
   public int[] c2me$getZArray() {
      this.c2me$reloadCachedArrays();
      return this.c2me$cachedZArray;
   }

   @WrapOperation(
      method = "<init>",
      at = @At(
         value = "INVOKE",
         target = "Lnet/minecraft/world/level/levelgen/RandomState;samplersWithContext(Lnet/minecraft/world/level/levelgen/densityfunction/SamplerContext;)Lnet/minecraft/world/level/levelgen/densityfunction/DensitySamplerSet;"
      )
   )
   private DensitySamplerSet modifyVisitor1(RandomState instance, SamplerContext context, Operation<DensitySamplerSet> original) {
      DensitySamplerSet set = original.call(instance, context);
      return new DelegatingBlendingCachingAwareVisitor(set, new Reference2ReferenceOpenHashMap<>(), context.getField(Blender.CONTEXT_KEY) != null);
   }

   @Inject(method = "<init>", at = @At("RETURN"))
   private void wrapFinalFinalDensity(
      RandomState randomState, Beardifier beardifier, NoiseGeneratorSettings settings, Aquifer.FluidPicker globalFluidPicker, Blender blender,
      DensityVolume volume, CallbackInfo ci
   ) {
      if (this.cachingSamplers instanceof DelegatingBlendingCachingAwareVisitor set) {
         NoiseRouter router = settings.noiseRouter();
         if ((Object) router instanceof NoiseRouterExtension ext) {
            set.c2me$bindFinalFinalDensity(router.finalDensity(), ext.c2me$getFinalFinalDensity());
         }
      }
   }

   @Inject(method = "close", at = @At("HEAD"))
   private void protectInterpolationLoop(CallbackInfo ci) {
      if (this.cachingSamplers instanceof DelegatingBlendingCachingAwareVisitor set) {
         set.c2me$close();
      }
   }
}
