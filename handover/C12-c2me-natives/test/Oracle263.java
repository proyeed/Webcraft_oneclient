// C12 offline bit-exact test, Java side. Runs Minecraft 26.3's own noise classes (Webcraft beta.90 / beta.93 engine
// classes, the port classes first when given) on the desktop JVM, with every Webcraft SIMD hook null, so each value is
// what 26.3's Java path computes. For each seed it builds:
//  - NormalNoise.create stacks (NoiseStack.Perlin) for several parameter sets,
//  - BlendedNoise.createFbmSet stacks (NoiseStack.SmearedPerlin, min / max / main),
//  - EndIslandFunction.Sampler over SimplexNoise(random, true),
// writes each one's native data with C12's real BindingsTemplate263 layout code (the same bytes the game's
// BindingsTemplate writes), then many sample points / volumes and the 26.3 results (float bits) to a case file that
// test\run-wasm.mjs feeds through the wasm kernels.
// usage: Oracle263 <out.bin> <pointsPerStack> <volumesPerStack> <endPoints> <seed>...
import com.ishland.c2me.opts.natives_math.common.BindingsTemplate263;
import java.io.*;
import java.lang.foreign.Arena;
import java.lang.foreign.MemorySegment;
import java.lang.foreign.ValueLayout;
import java.lang.reflect.*;
import java.nio.*;
import java.nio.file.*;
import java.util.*;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.LegacyRandomSource;
import net.minecraft.world.level.levelgen.XoroshiroRandomSource;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.synth.*;

public class Oracle263 {
    static DataOutputStream out;
    static Random r;
    static int cases, checks;

    static Field f(Class<?> c, String n) throws Exception { Field x = c.getDeclaredField(n); x.setAccessible(true); return x; }

    static void wi(int v) throws IOException { out.writeInt(Integer.reverseBytes(v)); }
    static void wd(double v) throws IOException { out.writeLong(Long.reverseBytes(Double.doubleToRawLongBits(v))); }
    static void wf(float v) throws IOException { out.writeInt(Integer.reverseBytes(Float.floatToRawIntBits(v))); }
    static void wseg(MemorySegment s) throws IOException { byte[] b = s.toArray(ValueLayout.JAVA_BYTE); wi(b.length); out.write(b); }

    static double coord() {
        switch (r.nextInt(6)) {
            case 0: return r.nextDouble() * 2000 - 1000;
            case 1: return (r.nextDouble() * 6e7 - 3e7);
            case 2: return (r.nextInt(60_000_001) - 30_000_000) * 0.25;
            case 3: { double s = r.nextBoolean() ? 1 : -1; return s * Math.pow(10, r.nextDouble() * 9); }
            case 4: { double s = r.nextBoolean() ? 1 : -1; return s * (16777216.0 + (r.nextDouble() - 0.5) * 4); }
            default: return r.nextInt(2001) - 1000;
        }
    }

    // stack state read from 26.3's own layers (works with Mojang's and Webcraft's NoiseStack classes)
    static MemorySegment stackData(Arena arena, NoiseStack stack, int kind) throws Exception {
        Object[] layers = (Object[]) f(NoiseStack.class, "layers").get(stack);
        int n = layers.length;
        byte[][] perms = new byte[n][]; double[] ox = new double[n], oy = new double[n], oz = new double[n], fr = new double[n], fu = new double[n];
        float[] am = new float[n];
        Class<?> lc = layers.getClass().getComponentType();
        for (int i = 0; i < n; i++) {
            Noise noise = (Noise) f(lc, "noise").get(layers[i]);
            fr[i] = f(lc, "frequency").getDouble(layers[i]);
            am[i] = f(lc, "amplitude").getFloat(layers[i]);
            perms[i] = (byte[]) f(GradientNoise.class, "perms").get(noise);
            ox[i] = f(GradientNoise.class, "offsetX").getDouble(noise);
            oy[i] = f(GradientNoise.class, "offsetY").getDouble(noise);
            oz[i] = f(GradientNoise.class, "offsetZ").getDouble(noise);
            if (kind == 1) fu[i] = f(SmearedPerlinNoise.class, "fudgeYScale").getDouble(noise);
        }
        // Webcraft's port class copies the same state into its own arrays, which C12's mixins read: check they agree
        try {
            Field pp = f(stack.getClass(), "perms");
            byte[][] portPerms = (byte[][]) pp.get(stack);
            double[] portFreq = (double[]) f(stack.getClass(), "frequencies").get(stack);
            float[] portAmp = (float[]) f(stack.getClass(), "amplitudes").get(stack);
            double[] portOx = (double[]) f(stack.getClass(), "offsetY").get(stack);
            for (int i = 0; i < n; i++)
                if (portPerms[i] != perms[i] || portFreq[i] != fr[i] || portAmp[i] != am[i] || portOx[i] != oy[i]) throw new AssertionError("port arrays differ");
            if (kind == 1) {
                double[] portFu = (double[]) f(stack.getClass(), "fudgeYScales").get(stack);
                for (int i = 0; i < n; i++) if (Double.doubleToRawLongBits(portFu[i]) != Double.doubleToRawLongBits(fu[i])) throw new AssertionError("fudge differs");
            }
        } catch (NoSuchFieldException e) { /* Mojang's class: no port arrays */ }
        return BindingsTemplate263.noise_stack_263$create(arena, perms, ox, oy, oz, fr, am, kind == 1 ? fu : null, kind, false);
    }

    static void stackCases(Arena arena, NoiseStack stack, int kind, int points, int volumes) throws Exception {
        String cn = stack.getClass().getName();
        if (!cn.endsWith(kind == 1 ? "NoiseStack$SmearedPerlin" : "NoiseStack$Perlin")) throw new AssertionError("unexpected stack class " + cn);
        MemorySegment data = stackData(arena, stack, kind);
        out.writeByte(1); wseg(data); wi(points);
        for (int i = 0; i < points; i++) {
            double x = coord(), y = r.nextInt(4) == 0 ? coord() : (r.nextInt(449) - 64) * (r.nextBoolean() ? 1.0 : r.nextDouble() * 3), z = coord();
            wd(x); wd(y); wd(z); wf(stack.get(x, y, z));
        }
        checks += points; cases++;
        out.writeByte(2); wseg(data); wi(volumes);
        double[] xzs = {0.25, 1.0, 684.412 * 0.25, 0.0, 171.103, 8.555150000000001};
        double[] ys = {0.25, 0.0, 684.412 * 0.125, 85.5515, 4.277575000000001, 1.0};
        for (int v = 0; v < volumes; v++) {
            int sx = 1 + r.nextInt(5), sy = 1 + r.nextInt(17), sz = 1 + r.nextInt(5);
            int stx = 1 + r.nextInt(8), sty = 1 + r.nextInt(8), stz = 1 + r.nextInt(8);
            int mx = r.nextInt(3) == 0 ? r.nextInt(60_000_001) - 30_000_000 : r.nextInt(4001) - 2000;
            int my = r.nextInt(449) - 64, mz = r.nextInt(3) == 0 ? r.nextInt(60_000_001) - 30_000_000 : r.nextInt(4001) - 2000;
            double xz = r.nextInt(4) == 0 ? r.nextDouble() * 10 : xzs[r.nextInt(xzs.length)];
            double yy = r.nextInt(4) == 0 ? r.nextDouble() * 10 : ys[r.nextInt(ys.length)];
            float amp = r.nextBoolean() ? 1.0F : (float) (r.nextDouble() * 4 - 2);
            int overwrite = r.nextInt(2);
            DensityVolume vol = new DensityVolume(sx, sy, sz, mx, my, mz, stx, sty, stz);
            int total = sx * sy * sz;
            DensityBuffer buf = DensityBuffer.createUnpooled(total);
            float[] init = new float[total];
            for (int i = 0; i < total; i++) init[i] = overwrite == 1 ? 0.0F : (float) (r.nextDouble() * 2 - 1);
            for (int i = 0; i < total; i++) buf.set(i, init[i]);
            if (overwrite == 1) buf.fill(0.0F); // NoiseFunction.Sampler: fill(0.0F) then addToVolume
            stack.addToVolume(buf, vol, xz, yy, amp);
            wi(sx); wi(sy); wi(sz); wi(mx); wi(my); wi(mz); wi(stx); wi(sty); wi(stz); wd(xz); wd(yy); wf(amp); wi(overwrite); wi(total);
            for (int i = 0; i < total; i++) wf(init[i]);
            for (int i = 0; i < total; i++) wf(buf.get(i));
            checks += total;
        }
        cases++;
    }

    public static void main(String[] a) throws Exception {
        net.minecraft.SharedConstants.tryDetectVersion();
        net.minecraft.server.Bootstrap.bootStrap();
        out = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(a[0]), 1 << 20));
        int points = Integer.parseInt(a[1]), volumes = Integer.parseInt(a[2]), endPoints = Integer.parseInt(a[3]);
        Constructor<?> endSampler = Class.forName("net.minecraft.world.level.levelgen.densityfunction.generator.EndIslandFunction$Sampler")
            .getDeclaredConstructor(SimplexNoise.class);
        endSampler.setAccessible(true);
        Method sampleValue = endSampler.getDeclaringClass().getMethod("sampleValue",
            Class.forName("net.minecraft.world.level.levelgen.densityfunction.SamplerContext"), int.class, int.class, int.class);
        sampleValue.setAccessible(true);
        try (Arena arena = Arena.ofConfined()) {
            for (int si = 4; si < a.length; si++) {
                long seed = Long.parseLong(a[si]);
                r = new Random(seed * 31 + 7);
                // NormalNoise parameter sets like the overworld router's (continentalness, erosion, temperature, ridges,
                // aquifer, offset noise) plus a legacy-parity one
                List<NormalNoise> nns = new ArrayList<>();
                nns.add(NormalNoise.builder().setBaseOctave(-9).setOctaveCount(9).setAmplitudeModifier(2, 2.0).setAmplitudeModifier(3, 2.0).setAmplitudeModifier(4, 2.0).build());
                nns.add(NormalNoise.builder().setBaseOctave(-9).setOctaveCount(5).setAmplitudeModifier(1, 0.0).build());
                nns.add(NormalNoise.builder().setBaseOctave(-10).setOctaveCount(6).setAmplitudeModifier(1, 1.5).setAmplitudeModifier(2, 0.0).build());
                nns.add(NormalNoise.builder().setBaseOctave(-7).setOctaveCount(4).setAmplitudeModifier(3, 0.0).build());
                nns.add(NormalNoise.builder().setBaseOctave(-3).setOctaveCount(4).build());
                nns.add(NormalNoise.builder().setBaseOctave(0).setOctaveCount(1).setBaseAmplitude(3.0).build());
                nns.add(NormalNoise.createParity(-7, 1.0, 1.0, 1.0, 0.0));
                for (NormalNoise nn : nns) {
                    Noise n = nn.create(new XoroshiroRandomSource(seed ^ nns.indexOf(nn)));
                    stackCases(arena, (NoiseStack) n, 0, points, volumes);
                }
                // legacy nether biome stacks (LegacyFbmInitializer, LegacyRandomSource)
                Noise legacy = NormalNoise.createParity(-7, 1.0, 1.0).createForLegacyNetherBiome(new LegacyRandomSource(seed));
                stackCases(arena, (NoiseStack) legacy, 0, points, volumes);
                // BlendedNoise FbmSets: overworld-like and nether-like scales
                for (BlendedNoise bn : List.of(new BlendedNoise(0.25, 0.125, 80.0, 160.0, 8.0), new BlendedNoise(0.25, 0.375, 80.0, 60.0, 8.0), new BlendedNoise(1.0, 1.0, 1.0, 1.0, 1.0))) {
                    BlendedNoise.FbmSet fbm = bn.createFbmSet(new XoroshiroRandomSource(seed + 1));
                    for (NoiseStack s : List.of(fbm.minLimitNoise(), fbm.maxLimitNoise(), fbm.mainNoise())) stackCases(arena, s, 1, points, volumes);
                }
                // EndIslandFunction: SimplexNoise(random, true) as compileSampler builds it (offsets discarded)
                RandomSource islandRandom = new LegacyRandomSource(seed);
                islandRandom.consumeCount(17292);
                SimplexNoise sn = new SimplexNoise(islandRandom, true);
                Object sampler = endSampler.newInstance(sn);
                MemorySegment data = BindingsTemplate263.end_islands_263$create(arena, (byte[]) f(GradientNoise.class, "perms").get(sn),
                    f(GradientNoise.class, "offsetX").getDouble(sn), f(GradientNoise.class, "offsetY").getDouble(sn), f(GradientNoise.class, "offsetZ").getDouble(sn));
                out.writeByte(3); wseg(data); wi(endPoints);
                for (int i = 0; i < endPoints; i++) {
                    int bx, bz;
                    switch (r.nextInt(4)) {
                        case 0 -> { bx = r.nextInt(60_000_001) - 30_000_000; bz = r.nextInt(60_000_001) - 30_000_000; }
                        case 1 -> { bx = r.nextInt(40001) - 20000; bz = r.nextInt(40001) - 20000; }
                        case 2 -> { bx = r.nextInt(2049) - 1024; bz = r.nextInt(2049) - 1024; }
                        default -> { bx = r.nextInt(200001) - 100000; bz = r.nextInt(200001) - 100000; }
                    }
                    wi(bx); wi(bz); wf((Float) sampleValue.invoke(sampler, null, bx, 0, bz));
                }
                checks += endPoints; cases++;
                System.out.println("seed " + seed + " done, cases " + cases + ", checks " + checks);
            }
        }
        out.writeByte(0);
        out.close();
        System.out.println("wrote " + a[0] + ": " + cases + " cases, " + checks + " values");
    }
}
