package com.ishland.c2me.opts.math.mixin;

// W port (26.2 -> 26.3) of C2ME opts-math MixinPerlinNoiseSampler.
// 26.2: ImprovedNoise.sampleAndLerp looked gradients up through SimplexNoise.GRADIENT (int[][]) per corner; C2ME
// overwrote it with a flat gradient table indexed by (hash & 15) << 2 and the permutation reads inlined.
// 26.3: ImprovedNoise became PerlinNoise extends GradientNoise; sampleAndLerp is float and reads
// GRADIENT[hash & 15] (an array of Gradient records) through gradDot for each of the 8 corners.
// This port applies C2ME's change to 26.3's method: the gradient components come from one flat float[] (no record
// dereference per corner) and the permutation lookups are inlined. Every product and sum is the same float operation in
// the same order as Gradient.dot (gx*x + gy*y + gz*z, with gx in {-1,0,1} exactly representable), and smoothstep/lerp3
// are 26.3's own Mth calls, so the result is bit-identical.
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.synth.GradientNoise;
import net.minecraft.world.level.levelgen.synth.PerlinNoise;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Unique;

@Mixin(value = PerlinNoise.class, priority = 1090)
public abstract class MixinPerlinNoiseSampler extends GradientNoise {
   /** GradientNoise.GRADIENT flattened: entry i at [i*4 .. i*4+2] (x, y, z). */
   @Unique
   private static final float[] FLAT_GRAD = new float[]{
      1, 1, 0, 0,   -1, 1, 0, 0,   1, -1, 0, 0,   -1, -1, 0, 0,
      1, 0, 1, 0,   -1, 0, 1, 0,   1, 0, -1, 0,   -1, 0, -1, 0,
      0, 1, 1, 0,   0, -1, 1, 0,   0, 1, -1, 0,   0, -1, -1, 0,
      1, 1, 0, 0,   0, -1, 1, 0,   -1, 1, 0, 0,   0, -1, -1, 0
   };

   private MixinPerlinNoiseSampler(RandomSource random) {
      super(random);
   }

   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason flat gradient table, inlined permutations */
   @Overwrite
   protected float sampleAndLerp(final int x, final int y, final int z, final float relativeX, final float relativeY, final float relativeZ,
                                 final float originalRelativeY) {
      final byte[] p = this.perms;
      final float[] g = FLAT_GRAD;
      int x0 = p[x & 0xFF] & 0xFF;
      int x1 = p[x + 1 & 0xFF] & 0xFF;
      int xy00 = p[x0 + y & 0xFF] & 0xFF;
      int xy01 = p[x0 + y + 1 & 0xFF] & 0xFF;
      int xy10 = p[x1 + y & 0xFF] & 0xFF;
      int xy11 = p[x1 + y + 1 & 0xFF] & 0xFF;
      int h000 = (p[xy00 + z & 0xFF] & 15) << 2;
      int h100 = (p[xy10 + z & 0xFF] & 15) << 2;
      int h010 = (p[xy01 + z & 0xFF] & 15) << 2;
      int h110 = (p[xy11 + z & 0xFF] & 15) << 2;
      int h001 = (p[xy00 + z + 1 & 0xFF] & 15) << 2;
      int h101 = (p[xy10 + z + 1 & 0xFF] & 15) << 2;
      int h011 = (p[xy01 + z + 1 & 0xFF] & 15) << 2;
      int h111 = (p[xy11 + z + 1 & 0xFF] & 15) << 2;
      float rx1 = relativeX - 1.0F;
      float ry1 = relativeY - 1.0F;
      float rz1 = relativeZ - 1.0F;
      float d000 = g[h000] * relativeX + g[h000 | 1] * relativeY + g[h000 | 2] * relativeZ;
      float d100 = g[h100] * rx1 + g[h100 | 1] * relativeY + g[h100 | 2] * relativeZ;
      float d010 = g[h010] * relativeX + g[h010 | 1] * ry1 + g[h010 | 2] * relativeZ;
      float d110 = g[h110] * rx1 + g[h110 | 1] * ry1 + g[h110 | 2] * relativeZ;
      float d001 = g[h001] * relativeX + g[h001 | 1] * relativeY + g[h001 | 2] * rz1;
      float d101 = g[h101] * rx1 + g[h101 | 1] * relativeY + g[h101 | 2] * rz1;
      float d011 = g[h011] * relativeX + g[h011 | 1] * ry1 + g[h011 | 2] * rz1;
      float d111 = g[h111] * rx1 + g[h111 | 1] * ry1 + g[h111 | 2] * rz1;
      float xAlpha = Mth.smoothstep(relativeX);
      float yAlpha = Mth.smoothstep(originalRelativeY);
      float zAlpha = Mth.smoothstep(relativeZ);
      return Mth.lerp3(xAlpha, yAlpha, zAlpha, d000, d100, d010, d110, d001, d101, d011, d111);
   }
}
