package com.ishland.c2me.base.mixin.access;

// C9 port (26.2 -> 26.3): 26.3 SimplexNoise keeps its permutation table in its superclass GradientNoise
// (protected final byte[] perms; 26.2: SimplexNoise.p int[]). The accessor targets GradientNoise, which SimplexNoise
// extends, so every SimplexNoise still implements this interface.
import net.minecraft.world.level.levelgen.synth.GradientNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(GradientNoise.class)
public interface ISimplexNoiseSampler {
   @Accessor("perms")
   byte[] getPermutation();
}