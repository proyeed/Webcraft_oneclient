package com.ishland.c2me.base.mixin.access;

// C9 port (26.2 -> 26.3): 26.3 BlendedNoise is a record of its scales; its three octave stacks (26.2 minLimitNoise,
// maxLimitNoise, mainNoise) are built per RandomSource by createFbmSet (BlendedNoise.FbmSet holds them), and 26.2's
// xzMultiplier / yMultiplier fields are private methods. 26.2's maxValue is 26.3's range().
import net.minecraft.util.Interval;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.synth.BlendedNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(BlendedNoise.class)
public interface IInterpolatedNoiseSampler {
   @Invoker("createFbmSet")
   BlendedNoise.FbmSet invokeCreateFbmSet(RandomSource random);

   @Invoker("xzMultiplier")
   double getScaledXzScale();

   @Invoker("yMultiplier")
   double getScaledYScale();

   @Accessor("xzFactor")
   double getXzFactor();

   @Accessor("yFactor")
   double getYFactor();

   @Accessor("smearScaleMultiplier")
   double getSmearScaleMultiplier();

   @Invoker("range")
   Interval invokeRange();

   @Accessor("xzScale")
   double getXzScale();

   @Accessor("yScale")
   double getYScale();
}