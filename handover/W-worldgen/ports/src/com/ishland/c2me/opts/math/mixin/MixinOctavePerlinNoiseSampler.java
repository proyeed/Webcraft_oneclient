package com.ishland.c2me.opts.math.mixin;

// W port (26.2 -> 26.3) of C2ME opts-math MixinOctavePerlinNoiseSampler.
// 26.2: PerlinNoise (the octave sum over ImprovedNoise[] noiseLevels) computed getValue through a DoubleList of
// amplitudes and per-octave virtual calls; C2ME overwrote getValue to loop over cached arrays (amplitudes as double[],
// octave count as int) and overwrote wrap() with the branch-free form.
// 26.3: the octave sum is NoiseStack; an all-Perlin stack is NoiseStack$Perlin, which already keeps the per-octave
// perms/offsets/frequencies/amplitudes in flat arrays (for Webcraft's SIMD volume hook) but its single-point
// get(x, y, z) still walks Layer records and calls PerlinNoise.get virtually per octave.
// This port applies C2ME's change to that method: one loop over Perlin's own flat arrays with the octave sample
// inlined (26.3's wrap, offset, floor, fractional parts, then the flat-gradient corner sum of MixinPerlinNoiseSampler
// and 26.3's Mth.smoothstep/lerp3). Each octave is the same float/double operation sequence as PerlinNoise.get and
// the accumulation order is the same as NoiseStack$Perlin.get, so values are bit-identical. The volume paths
// (addToVolume/fillVolumeSimd, Webcraft's SIMD) are untouched.
import net.minecraft.SharedConstants;
import net.minecraft.util.Mth;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;

@Mixin(targets = "net.minecraft.world.level.levelgen.synth.NoiseStack$Perlin")
public abstract class MixinOctavePerlinNoiseSampler {
   @Shadow @Final private byte[][] perms;
   @Shadow @Final private double[] offsetX;
   @Shadow @Final private double[] offsetY;
   @Shadow @Final private double[] offsetZ;
   @Shadow @Final private double[] frequencies;
   @Shadow @Final private float[] amplitudes;

   @Unique
   private static final double c2me$HALF_ROUND_OFF = Math.nextDown(1.6777216E7);
   @Unique
   private static final float[] c2me$FLAT_GRAD = new float[]{
      1, 1, 0, 0,   -1, 1, 0, 0,   1, -1, 0, 0,   -1, -1, 0, 0,
      1, 0, 1, 0,   -1, 0, 1, 0,   1, 0, -1, 0,   -1, 0, -1, 0,
      0, 1, 1, 0,   0, -1, 1, 0,   0, 1, -1, 0,   0, -1, -1, 0,
      1, 1, 0, 0,   0, -1, 1, 0,   -1, 1, 0, 0,   0, -1, -1, 0
   };

   /** GradientNoise.wrap, unchanged. */
   @Unique
   private static double c2me$wrap(double x) {
      if (SharedConstants.DEBUG_ENABLE_FARLANDS) return x;
      return x >= -c2me$HALF_ROUND_OFF && x < c2me$HALF_ROUND_OFF ? x : x - Math.floor(x / 3.3554432E7 + 0.5) * 3.3554432E7;
   }

   /** @author ishland (C2ME), ported to 26.3 by Webcraft task W @reason array loop with the octave sample inlined */
   @Overwrite
   public float get(final double x, final double y, final double z) {
      float value = 0.0F;
      final float[] g = c2me$FLAT_GRAD;
      final int n = this.perms.length;
      for (int i = 0; i < n; i++) {
         final double frequency = this.frequencies[i];
         final byte[] p = this.perms[i];
         double px = c2me$wrap(x * frequency) + this.offsetX[i];
         double py = c2me$wrap(y * frequency) + this.offsetY[i];
         double pz = c2me$wrap(z * frequency) + this.offsetZ[i];
         int fx = Mth.floor(px);
         int fy = Mth.floor(py);
         int fz = Mth.floor(pz);
         float rx = (float)(px - fx);
         float ry = (float)(py - fy);
         float rz = (float)(pz - fz);
         int x0 = p[fx & 0xFF] & 0xFF;
         int x1 = p[fx + 1 & 0xFF] & 0xFF;
         int xy00 = p[x0 + fy & 0xFF] & 0xFF;
         int xy01 = p[x0 + fy + 1 & 0xFF] & 0xFF;
         int xy10 = p[x1 + fy & 0xFF] & 0xFF;
         int xy11 = p[x1 + fy + 1 & 0xFF] & 0xFF;
         int h000 = (p[xy00 + fz & 0xFF] & 15) << 2;
         int h100 = (p[xy10 + fz & 0xFF] & 15) << 2;
         int h010 = (p[xy01 + fz & 0xFF] & 15) << 2;
         int h110 = (p[xy11 + fz & 0xFF] & 15) << 2;
         int h001 = (p[xy00 + fz + 1 & 0xFF] & 15) << 2;
         int h101 = (p[xy10 + fz + 1 & 0xFF] & 15) << 2;
         int h011 = (p[xy01 + fz + 1 & 0xFF] & 15) << 2;
         int h111 = (p[xy11 + fz + 1 & 0xFF] & 15) << 2;
         float rx1 = rx - 1.0F;
         float ry1 = ry - 1.0F;
         float rz1 = rz - 1.0F;
         float d000 = g[h000] * rx + g[h000 | 1] * ry + g[h000 | 2] * rz;
         float d100 = g[h100] * rx1 + g[h100 | 1] * ry + g[h100 | 2] * rz;
         float d010 = g[h010] * rx + g[h010 | 1] * ry1 + g[h010 | 2] * rz;
         float d110 = g[h110] * rx1 + g[h110 | 1] * ry1 + g[h110 | 2] * rz;
         float d001 = g[h001] * rx + g[h001 | 1] * ry + g[h001 | 2] * rz1;
         float d101 = g[h101] * rx1 + g[h101 | 1] * ry + g[h101 | 2] * rz1;
         float d011 = g[h011] * rx + g[h011 | 1] * ry1 + g[h011 | 2] * rz1;
         float d111 = g[h111] * rx1 + g[h111 | 1] * ry1 + g[h111 | 2] * rz1;
         float sample = Mth.lerp3(Mth.smoothstep(rx), Mth.smoothstep(ry), Mth.smoothstep(rz), d000, d100, d010, d110, d001, d101, d011, d111);
         value += this.amplitudes[i] * sample;
      }
      return value;
   }
}
