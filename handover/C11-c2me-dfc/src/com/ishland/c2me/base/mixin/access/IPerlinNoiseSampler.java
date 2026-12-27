package com.ishland.c2me.base.mixin.access;

// C11 port (26.2 -> 26.3) of C2ME base access.IPerlinNoiseSampler. 26.2 target: ImprovedNoise.p (byte[]). 26.3:
// PerlinNoise keeps its permutation table in its superclass GradientNoise (protected final byte[] perms; same type).
// The accessor targets GradientNoise, so every PerlinNoise implements the interface. C9's ISimplexNoiseSampler adds the
// same accessor (getPermutation -> perms) to GradientNoise; Mixin merges two accessors with the same name, descriptor
// and field target into one method (MixinApplicatorStandard.mergeMethod: same accessor "target" -> already applied).
import net.minecraft.world.level.levelgen.synth.GradientNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(GradientNoise.class)
public interface IPerlinNoiseSampler {
   @Accessor("perms")
   byte[] getPermutation();
}
