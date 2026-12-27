package com.ishland.c2me.base.mixin.access;

// C12 new version of C9's ISimplexNoiseSampler port (supersedes ports-c9-b90\C9-C2ME-ISimplexNoiseSampler.json; ship
// one or the other, never both: the first port for a class wins). Same perms accessor as C9 (26.3 SimplexNoise keeps
// its table in GradientNoise.perms, byte[]), plus the GradientNoise offsets, which the 26.3 end-island kernel needs
// (26.3 SimplexNoise.get adds offsetX / offsetY; 26.2 C2ME read the table only).
import net.minecraft.world.level.levelgen.synth.GradientNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(GradientNoise.class)
public interface ISimplexNoiseSampler {
   @Accessor("perms")
   byte[] getPermutation();

   @Accessor("offsetX")
   double getOriginX();

   @Accessor("offsetY")
   double getOriginY();

   @Accessor("offsetZ")
   double getOriginZ();
}
