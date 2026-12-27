package com.ishland.c2me.base.mixin.access;

// C9 port (26.2 -> 26.3): 26.3 BlendingData keeps the surface heights as float[] (26.2: double[]); same field name.
import net.minecraft.world.level.LevelHeightAccessor;
import net.minecraft.world.level.levelgen.blending.BlendingData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(BlendingData.class)
public interface IBlendingData {
   @Accessor("areaWithOldGeneration")
   LevelHeightAccessor getOldHeightLimit();

   @Accessor("heights")
   float[] getSurfaceHeights();
}