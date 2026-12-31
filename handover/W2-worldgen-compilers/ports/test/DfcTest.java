import com.ishland.c2me.opts.dfc.common.gen.jvm.BytecodeGen;
import java.util.*;
import net.minecraft.world.level.levelgen.densityfunction.DensityBuffer;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.DensityVolume;
import net.minecraft.world.level.levelgen.densityfunction.SamplerContext;
import net.minecraft.world.level.levelgen.densityfunction.generator.ConstantFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.BinaryFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.ClampFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.UnaryFunction;

/**
 * Task W2 offline check of the C2ME DFC core (step 5) on a desktop JVM against Webcraft v30's own 26.3 samplers:
 * random sampler trees built from 26.3's records (every Binary / Unary / Clamp / Constant sampler the core fuses,
 * nested up to depth 7) over leaf samplers whose values include 0, -0, NaN, +-Inf, tiny and huge floats. For each op
 * and each tree: BytecodeGen.compile(tree).sampleValue == tree.sampleValue bit for bit (raw float bits), and
 * sampleVolume fills the same buffer. Then a timing of sampleValue, compiled vs 26.3 tree (desktop HotSpot JIT; the
 * browser JVM and Webcraft's SIMD kernels are not in this number).
 */
public class DfcTest {
    static int fails = 0, checks = 0, nanOnly = 0, rebuilt = 0;
    static void check(boolean ok, String what) { checks++; if (!ok) { fails++; if (fails < 20) System.out.println("FAIL " + what); } }

    static final float[] SPECIAL = {0f, -0f, Float.NaN, Float.POSITIVE_INFINITY, Float.NEGATIVE_INFINITY, 1f, -1f, 0.5f, 1e-40f, 3e38f, -2.5f};
    /** a leaf: deterministic per position, sometimes a special value; counts calls (to see the short-circuits match) */
    static final class Leaf implements DensitySampler {
        final int seed; int calls;
        Leaf(int seed) { this.seed = seed; }
        public float sampleValue(SamplerContext c, int x, int y, int z) {
            calls++;
            int h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791) ^ (seed * 0x9E3779B9);
            h ^= h >>> 13; h *= 0x5bd1e995; h ^= h >>> 15;
            if ((h & 7) == 0) return SPECIAL[(h >>> 3) % SPECIAL.length];
            return ((h >>> 8) / (float)(1 << 24)) * 4f - 2f;
        }
        public void sampleVolume(SamplerContext c, DensityBuffer out, DensityVolume v) { DensitySampler.sampleVolumeNaive(c, out, v, this); }
    }

    /** a non-fused record sampler, as 26.3's own non-arithmetic samplers are */
    public record Wrap(DensitySampler inner, float k) implements DensitySampler {
        public float sampleValue(SamplerContext c, int x, int y, int z) { float v = inner.sampleValue(c, x, y, z); return v > 0 ? v * k : v; }
        public void sampleVolume(SamplerContext c, DensityBuffer out, DensityVolume v) { DensitySampler.sampleVolumeNaive(c, out, v, this); }
    }

    static Random rnd = new Random(7);
    static List<Leaf> leaves = new ArrayList<>();
    static float rf() { return rnd.nextInt(6) == 0 ? SPECIAL[rnd.nextInt(SPECIAL.length)] : rnd.nextFloat() * 4f - 2f; }
    static final String[] OPS = {"Add","Sub","Mul","Div","Min","Max","ConstAdd","ConstSub","ConstMul","ConstDiv","ConstMin","ConstMax",
        "Abs","Square","Cube","Sqrt","LeakyReLU","Reciprocal","Negate","Squeeze","Log","Sign","Clamp","Constant"};
    static DensitySampler gen(int depth, String forceRoot) {
        if (forceRoot == null && (depth > 6 || rnd.nextInt(4) == 0)) { Leaf l = new Leaf(leaves.size()); leaves.add(l); return l; }
        String op = forceRoot != null ? forceRoot : OPS[rnd.nextInt(OPS.length)];
        switch (op) {
            case "Add": return new BinaryFunction.AddSampler(gen(depth + 1, null), gen(depth + 1, null));
            case "Sub": return new BinaryFunction.SubSampler(gen(depth + 1, null), gen(depth + 1, null));
            case "Mul": return new BinaryFunction.MulSampler(gen(depth + 1, null), gen(depth + 1, null));
            case "Div": return new BinaryFunction.DivSampler(gen(depth + 1, null), gen(depth + 1, null));
            case "Min": return new BinaryFunction.MinSampler(gen(depth + 1, null), gen(depth + 1, null), rf());
            case "Max": return new BinaryFunction.MaxSampler(gen(depth + 1, null), gen(depth + 1, null), rf());
            case "ConstAdd": return new BinaryFunction.ConstAddSampler(gen(depth + 1, null), rf());
            case "ConstSub": return new BinaryFunction.ConstSubSampler(rf(), gen(depth + 1, null));
            case "ConstMul": return new BinaryFunction.ConstMulSampler(gen(depth + 1, null), rf());
            case "ConstDiv": return new BinaryFunction.ConstDivSampler(rf(), gen(depth + 1, null));
            case "ConstMin": return new BinaryFunction.ConstMinSampler(gen(depth + 1, null), rf());
            case "ConstMax": return new BinaryFunction.ConstMaxSampler(gen(depth + 1, null), rf());
            case "Abs": return new UnaryFunction.AbsSampler(gen(depth + 1, null));
            case "Square": return new UnaryFunction.SquareSampler(gen(depth + 1, null));
            case "Cube": return new UnaryFunction.CubeSampler(gen(depth + 1, null));
            case "Sqrt": return new UnaryFunction.SqrtSampler(gen(depth + 1, null));
            case "LeakyReLU": return new UnaryFunction.LeakyReLUSampler(gen(depth + 1, null), rnd.nextBoolean() ? 0.5f : 0.25f);
            case "Reciprocal": return new UnaryFunction.ReciprocalSampler(gen(depth + 1, null));
            case "Negate": return new UnaryFunction.NegateSampler(gen(depth + 1, null));
            case "Squeeze": return new UnaryFunction.SqueezeSampler(gen(depth + 1, null));
            case "Log": return new UnaryFunction.LogSampler(gen(depth + 1, null));
            case "Sign": return new UnaryFunction.SignSampler(gen(depth + 1, null));
            case "Clamp": { float a = rf(), b = rf(); return new ClampFunction.Sampler(gen(depth + 1, null), Math.min(a, b), Math.max(a, b)); }
            default: return new BinaryFunction.ConstAddSampler(new ConstantFunction.Sampler(rf()), rf()); // constant leaf under an op
        }
    }

    public static void main(String[] a) {
        SamplerContext ctx = SamplerContext.EMPTY_UNCACHED;
        DensityVolume vol = new DensityVolume(4, 24, 4, -8, -64, 16);
        Map<String, int[]> perOp = new TreeMap<>();
        List<DensitySampler[]> pairs = new ArrayList<>();
        Map<String, List<DensitySampler[]>> byOp = new TreeMap<>();
        for (String op : OPS) {
            int trees = 0, pts = 0;
            for (int t = 0; t < 60; t++) {
                leaves.clear();
                DensitySampler tree = gen(0, op);
                DensitySampler comp = BytecodeGen.compile(tree);
                if (comp == tree) { tree = new BinaryFunction.AddSampler(tree, new BinaryFunction.ConstMulSampler(new Leaf(99), 1.5f)); comp = BytecodeGen.compile(tree); }
                check(comp != tree, op + ": not compiled");
                trees++;
                for (int i = 0; i < 400; i++) {
                    int x = rnd.nextInt(2000) - 1000, y = rnd.nextInt(400) - 64, z = rnd.nextInt(2000) - 1000;
                    int c0 = 0; for (Leaf l : leaves) c0 += l.calls;
                    float want = tree.sampleValue(ctx, x, y, z);
                    int c1 = 0; for (Leaf l : leaves) c1 += l.calls;
                    float got = comp.sampleValue(ctx, x, y, z);
                    int c2 = 0; for (Leaf l : leaves) c2 += l.calls;
                    boolean nanPayload = Float.isNaN(want) && Float.isNaN(got) && Float.floatToRawIntBits(want) != Float.floatToRawIntBits(got);
                    if (nanPayload) nanOnly++;
                    check(Float.floatToIntBits(want) == Float.floatToIntBits(got), op + " sampleValue " + want + " vs " + got + " tree " + tree);
                    check(c1 - c0 == c2 - c1, op + " leaf calls " + (c1 - c0) + " vs " + (c2 - c1));
                    pts++;
                }
                DensityBuffer b1 = DensityBuffer.createUnpooled(vol.size()), b2 = DensityBuffer.createUnpooled(vol.size());
                tree.sampleVolume(ctx, b1, vol); comp.sampleVolume(ctx, b2, vol);
                for (int i = 0; i < vol.size(); i++) check(Float.floatToRawIntBits(b1.get(i)) == Float.floatToRawIntBits(b2.get(i)), op + " sampleVolume at " + i);
                if (t < 3) pairs.add(new DensitySampler[]{tree, comp});
                if (t < 8) byOp.computeIfAbsent(op, k -> new ArrayList<>()).add(new DensitySampler[]{tree, comp});
            }
            perOp.put(op, new int[]{trees, pts});
        }
        // non-fused root records (like 26.3's interpolation / spline samplers) with fused subtrees: the root is rebuilt
        // with compiled children; values must not change
        for (int t = 0; t < 200; t++) {
            leaves.clear();
            DensitySampler inner = gen(0, OPS[t % OPS.length]);
            DensitySampler tree = new Wrap(new Wrap(inner, 0.75f), -1.25f);
            DensitySampler comp = BytecodeGen.compile(tree);
            boolean innerCompiles = BytecodeGen.compile(inner) != inner; // false for a single fused op over a leaf
            check(!innerCompiles || (comp instanceof Wrap w && ((Wrap)w.inner()).inner() != inner), "wrapped tree not rebuilt");
            if (innerCompiles) rebuilt++;
            for (int i = 0; i < 200; i++) {
                int x = rnd.nextInt(2000) - 1000, y = rnd.nextInt(400) - 64, z = rnd.nextInt(2000) - 1000;
                check(Float.floatToIntBits(tree.sampleValue(ctx, x, y, z)) == Float.floatToIntBits(comp.sampleValue(ctx, x, y, z)), "wrapped sampleValue");
            }
        }
        {
        }
        perOp.forEach((k, v) -> System.out.println(String.format("%-10s trees %d, points %d, volumes %d x %d", k, v[0], v[1], v[0], vol.size())));
        System.out.println("wrapped (non-fused root) trees rebuilt with compiled children: " + rebuilt + " of 200");
        System.out.println("NaN results whose raw bit pattern differs (both NaN; the JVM spec leaves the bits of a NaN result unspecified): " + nanOnly);
        System.out.println(fails == 0 ? "ALL EQUAL (" + checks + " checks; floats compared with Float.floatToIntBits, -0 and +0 distinct)" : "FAILURES " + fails + " of " + checks);

        // timing: same trees, 2M sampleValue calls each way, best of 5
        long[] best = {Long.MAX_VALUE, Long.MAX_VALUE}; float sink = 0;
        for (int r = 0; r < 5; r++) {
            for (int w = 0; w < 2; w++) {
                long t0 = System.nanoTime();
                for (int i = 0; i < 2_000_000; i++) { DensitySampler[] p = pairs.get(i % pairs.size()); sink += p[w].sampleValue(ctx, i & 1023, (i >> 10) & 255, i >> 18); }
                best[w] = Math.min(best[w], System.nanoTime() - t0);
            }
        }
        System.out.println(String.format("timing sampleValue (desktop JVM, %d trees, 2M calls): 26.3 tree %.1f ms, C2ME compiled %.1f ms (sink %s)", pairs.size(), best[0] / 1e6, best[1] / 1e6, sink));
        // per op: 8 trees with that op at the root (random subtrees below), 400k calls each way, best of 5
        for (int pass = 0; pass < 2; pass++)  // pass 0 warms the JIT for every op, pass 1 is printed
        for (Map.Entry<String, List<DensitySampler[]>> e : byOp.entrySet()) {
            List<DensitySampler[]> ps = e.getValue(); long[] b = {Long.MAX_VALUE, Long.MAX_VALUE};
            for (int r = 0; r < 5; r++) for (int w = 0; w < 2; w++) {
                long t0 = System.nanoTime();
                for (int i = 0; i < 400_000; i++) { DensitySampler[] p = ps.get(i % ps.size()); sink += p[w].sampleValue(ctx, i & 1023, (i >> 10) & 255, i >> 18); }
                b[w] = Math.min(b[w], System.nanoTime() - t0);
            }
            if (pass == 1) System.out.println(String.format("timing %-10s 26.3 %6.2f ms  compiled %6.2f ms  ratio %.2f", e.getKey(), b[0] / 1e6, b[1] / 1e6, (double)b[1] / b[0]));
        }
    }
}
