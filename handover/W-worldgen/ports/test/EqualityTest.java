import java.lang.reflect.*;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.PositionalRandomFactory;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import net.minecraft.world.level.levelgen.synth.NoiseStack;
import net.minecraft.world.level.levelgen.synth.PerlinNoise;

/**
 * Task W offline check, run on a desktop JVM against Webcraft's own 26.3 classes (engine-classes, port/ first):
 * the arithmetic the W ports substitute must give bit-identical results to the 26.3 code it replaces.
 *  1. zfastnoise ore: AllocFreeRandom seeding + nextFloat x3 == XoroshiroPositionalRandomFactory.at(x,y,z).nextFloat() x3
 *  2. zmatcomp getSurfaceDepth random == noiseRandom.at(x,0,z).nextDouble() (Xoroshiro and Legacy factories)
 *  3. C2ME math: flat-gradient sampleAndLerp == PerlinNoise.get; inlined octave loop == NoiseStack$Perlin.get
 */
public class EqualityTest {
    static int fails = 0;
    static void check(boolean ok, String what) { if (!ok) { fails++; if (fails < 20) System.out.println("FAIL " + what); } }

    static final float[] G = {1,1,0,0, -1,1,0,0, 1,-1,0,0, -1,-1,0,0, 1,0,1,0, -1,0,1,0, 1,0,-1,0, -1,0,-1,0,
                              0,1,1,0, 0,-1,1,0, 0,1,-1,0, 0,-1,-1,0, 1,1,0,0, 0,-1,1,0, -1,1,0,0, 0,-1,-1,0};
    static double wrap(double x) { double h = Math.nextDown(1.6777216E7); return x >= -h && x < h ? x : x - Math.floor(x / 3.3554432E7 + 0.5) * 3.3554432E7; }
    static float perlin(byte[] p, double ox, double oy, double oz, double x0, double y0, double z0) {
        double px = wrap(x0) + ox, py = wrap(y0) + oy, pz = wrap(z0) + oz;
        int fx = Mth.floor(px), fy = Mth.floor(py), fz = Mth.floor(pz);
        float rx = (float)(px - fx), ry = (float)(py - fy), rz = (float)(pz - fz);
        int x0p = p[fx & 0xFF] & 0xFF, x1p = p[fx + 1 & 0xFF] & 0xFF;
        int xy00 = p[x0p + fy & 0xFF] & 0xFF, xy01 = p[x0p + fy + 1 & 0xFF] & 0xFF, xy10 = p[x1p + fy & 0xFF] & 0xFF, xy11 = p[x1p + fy + 1 & 0xFF] & 0xFF;
        int h000 = (p[xy00 + fz & 0xFF] & 15) << 2, h100 = (p[xy10 + fz & 0xFF] & 15) << 2, h010 = (p[xy01 + fz & 0xFF] & 15) << 2, h110 = (p[xy11 + fz & 0xFF] & 15) << 2;
        int h001 = (p[xy00 + fz + 1 & 0xFF] & 15) << 2, h101 = (p[xy10 + fz + 1 & 0xFF] & 15) << 2, h011 = (p[xy01 + fz + 1 & 0xFF] & 15) << 2, h111 = (p[xy11 + fz + 1 & 0xFF] & 15) << 2;
        float rx1 = rx - 1, ry1 = ry - 1, rz1 = rz - 1;
        float d000 = G[h000] * rx + G[h000 | 1] * ry + G[h000 | 2] * rz, d100 = G[h100] * rx1 + G[h100 | 1] * ry + G[h100 | 2] * rz;
        float d010 = G[h010] * rx + G[h010 | 1] * ry1 + G[h010 | 2] * rz, d110 = G[h110] * rx1 + G[h110 | 1] * ry1 + G[h110 | 2] * rz;
        float d001 = G[h001] * rx + G[h001 | 1] * ry + G[h001 | 2] * rz1, d101 = G[h101] * rx1 + G[h101 | 1] * ry + G[h101 | 2] * rz1;
        float d011 = G[h011] * rx + G[h011 | 1] * ry1 + G[h011 | 2] * rz1, d111 = G[h111] * rx1 + G[h111 | 1] * ry1 + G[h111 | 2] * rz1;
        return Mth.lerp3(Mth.smoothstep(rx), Mth.smoothstep(ry), Mth.smoothstep(rz), d000, d100, d010, d110, d001, d101, d011, d111);
    }
    static Object field(Object o, Class<?> c, String n) throws Exception { Field f = c.getDeclaredField(n); f.setAccessible(true); return f.get(o); }

    public static void main(String[] a) throws Exception {
        RandomSource seedRng = new XoroshiroRandomSource(12345L);
        // 1 + 2: positional randoms
        for (int w = 0; w < 50; w++) {
            long seed = seedRng.nextLong();
            PositionalRandomFactory xf = new XoroshiroRandomSource(seed).forkPositional();
            PositionalRandomFactory lf = new LegacyRandomSource(seed).forkPositional();
            long lo = (long)field(xf, xf.getClass(), "seedLo"), hi = (long)field(xf, xf.getClass(), "seedHi");
            long ls = (long)field(lf, lf.getClass(), "seed");
            for (int i = 0; i < 2000; i++) {
                int x = seedRng.nextInt(60000) - 30000, y = seedRng.nextInt(384) - 64, z = seedRng.nextInt(60000) - 30000;
                RandomSource r = xf.at(x, y, z);
                long s0 = Mth.getSeed(x, y, z) ^ lo, s1 = hi;
                if ((s0 | s1) == 0) { s0 = -7046029254386353131L; s1 = 7640891576956012809L; }
                for (int k = 0; k < 3; k++) {
                    long res = Long.rotateLeft(s0 + s1, 17) + s0; long t = s1 ^ s0; s0 = Long.rotateLeft(s0, 49) ^ t ^ t << 21; s1 = Long.rotateLeft(t, 28);
                    check(Float.floatToIntBits((float)(res >>> 40) * 5.9604645E-8F) == Float.floatToIntBits(r.nextFloat()), "ore nextFloat");
                }
                double vx = xf.at(x, 0, z).nextDouble();
                long l2 = Mth.getSeed(x, 0, z) ^ lo, h2 = hi;
                double mine = (double)((Long.rotateLeft(l2 + h2, 17) + l2) >>> 11) * 1.1102230246251565E-16;
                check(Double.doubleToLongBits(vx) == Double.doubleToLongBits(mine), "surface depth xoroshiro");
                double vl = lf.at(x, 0, z).nextDouble();
                long s = (Mth.getSeed(x, 0, z) ^ ls ^ 25214903917L) & 281474976710655L;
                s = s * 25214903917L + 11L & 281474976710655L; int up = (int)(s >> 22);
                s = s * 25214903917L + 11L & 281474976710655L; int low = (int)(s >> 21);
                check(Double.doubleToLongBits(vl) == Double.doubleToLongBits((double)(((long)up << 27) + low) * 1.1102230246251565E-16), "surface depth legacy");
            }
        }
        // 3: perlin / octave stack
        for (int w = 0; w < 30; w++) {
            RandomSource r = new XoroshiroRandomSource(seedRng.nextLong());
            PerlinNoise pn = new PerlinNoise(r);
            Class<?> gn = pn.getClass().getSuperclass();
            byte[] p = (byte[])field(pn, gn, "perms");
            double ox = (double)field(pn, gn, "offsetX"), oy = (double)field(pn, gn, "offsetY"), oz = (double)field(pn, gn, "offsetZ");
            NoiseStack.Builder b = NoiseStack.builder();
            PerlinNoise[] layers = new PerlinNoise[6];
            for (int i = 0; i < 6; i++) { layers[i] = new PerlinNoise(r); b.add(layers[i], Math.pow(2, i - 7), (float)Math.pow(0.5, i)); }
            NoiseStack stack = b.build();
            check(stack.getClass().getSimpleName().equals("Perlin"), "stack is NoiseStack$Perlin: " + stack.getClass());
            for (int i = 0; i < 3000; i++) {
                double x = (seedRng.nextDouble() - 0.5) * (i % 7 == 0 ? 1e9 : 6e4), y = (seedRng.nextDouble() - 0.5) * 800, z = (seedRng.nextDouble() - 0.5) * 6e4;
                check(Float.floatToIntBits(pn.get(x, y, z)) == Float.floatToIntBits(perlin(p, ox, oy, oz, x, y, z)), "perlin x=" + x);
                float v = 0;
                for (int k = 0; k < 6; k++) {
                    PerlinNoise l = layers[k]; double f = Math.pow(2, k - 7);
                    v += (float)Math.pow(0.5, k) * perlin((byte[])field(l, gn, "perms"), (double)field(l, gn, "offsetX"), (double)field(l, gn, "offsetY"), (double)field(l, gn, "offsetZ"), x * f, y * f, z * f);
                }
                check(Float.floatToIntBits(stack.get(x, y, z)) == Float.floatToIntBits(v), "octave x=" + x);
            }
        }
        System.out.println(fails == 0 ? "ALL EQUAL" : ("FAILURES " + fails));
    }
}
