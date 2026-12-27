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
        "Abs","Square","Cube","Sqrt","LeakyReLU","Reciprocal","Negate","Squeeze","Log","Sign","Clamp","Constant",
        // W3 step 3: 26.3's selects (package-private records, built through their canonical constructors)
        "RangeChoice","RCConst","RCConstIn","RCConstOut","SingleThreshold","Lerp","LerpConstFirst","LerpConstSecond",
        // W3 step 3, next ops: Pow, Round (each of the 4 types), the clamped gradient on each axis
        "Pow","PowConstBase","PowConstExp","Round","RoundInt","GradClamped",
        // W3 third batch: the other gradients (fused under an op), Slice (4 forms, with gradients and leaves below so
        // the replaced coordinate matters), IntervalSelect's general form (1-4 thresholds)
        "GradRepeat","GradMirrored","SliceX","SliceY","SliceZ","SliceXz","IntervalSelect","DistToPoint"};
    static DensitySampler gradRecord(String simple, boolean withMinMax) {
        try {
            Object axis = Class.forName("net.minecraft.core.Direction$Axis").getEnumConstants()[rnd.nextInt(3)];
            Class<?> c = Class.forName("net.minecraft.world.level.levelgen.densityfunction.generator.GradientFunction$" + simple);
            java.lang.reflect.RecordComponent[] rc = c.getRecordComponents();
            Class<?>[] t = new Class<?>[rc.length];
            for (int i = 0; i < rc.length; i++) t[i] = rc[i].getType();
            java.lang.reflect.Constructor<?> k = c.getDeclaredConstructor(t);
            k.setAccessible(true);
            int range = 1 + rnd.nextInt(rnd.nextBoolean() ? 7 : 300);
            return (DensitySampler)k.newInstance(axis, rnd.nextInt(800) - 400, range, rf(), rnd.nextFloat() * 0.2f - 0.1f);
        } catch (ReflectiveOperationException e) { throw new RuntimeException(e); }
    }
    /** a subtree that reads the coordinates: a gradient on a random axis plus a random subtree */
    static DensitySampler coordTree(int depth) {
        DensitySampler g = rnd.nextBoolean() ? gradient() : gradRecord(rnd.nextBoolean() ? "RepeatSampler" : "MirroredRepeatSampler", false);
        return new BinaryFunction.AddSampler(g, gen(depth + 1, null));
    }
    // RoundFunction$Type's constructor builds DFC codecs, whose class init needs a Minecraft bootstrap (not possible on
    // Webcraft's trimmed classes). So the two Round samplers are loaded with ASM-remapped copies of v30's own bytes:
    // RoundFunction$Type -> TRoundType (same 4 constants, same order), RoundFunction -> TRoundFunction (only its static
    // methods, roundToInteger included, bytecode unchanged). The sampler classes keep their names and bytecode.
    static Object roundType() { return TRoundType.values()[rnd.nextInt(4)]; }
    static ClassLoader RL;
    static final String OPI = "net/minecraft/world/level/levelgen/densityfunction/op/";
    static byte[] engineBytes(String internal) throws java.io.IOException {
        try (java.io.InputStream in = DfcTest.class.getClassLoader().getResourceAsStream(internal + ".class")) { return in.readAllBytes(); }
    }
    static ClassLoader roundLoader() {
        if (RL != null) return RL;
        try {
            org.objectweb.asm.commons.SimpleRemapper rm = new org.objectweb.asm.commons.SimpleRemapper(
                Map.of(OPI + "RoundFunction$Type", "TRoundType", OPI + "RoundFunction", OPI + "TRoundFunction"));
            Map<String, byte[]> defs = new HashMap<>();
            for (String n : new String[]{"RoundFunction$Sampler", "RoundFunction$IntegerMultipleSampler"}) {
                org.objectweb.asm.ClassWriter cw = new org.objectweb.asm.ClassWriter(0);
                new org.objectweb.asm.ClassReader(engineBytes(OPI + n)).accept(new org.objectweb.asm.commons.ClassRemapper(cw, rm), 0);
                defs.put((OPI + n).replace('/', '.'), cw.toByteArray());
            }
            org.objectweb.asm.ClassWriter cw = new org.objectweb.asm.ClassWriter(0);
            org.objectweb.asm.ClassVisitor strip = new org.objectweb.asm.ClassVisitor(org.objectweb.asm.Opcodes.ASM9, new org.objectweb.asm.commons.ClassRemapper(cw, rm)) {
                public void visit(int v, int acc, String name, String sig, String sup, String[] itf) {
                    super.visit(v, acc & ~org.objectweb.asm.Opcodes.ACC_RECORD, name, null, "java/lang/Object", new String[0]);
                }
                public org.objectweb.asm.RecordComponentVisitor visitRecordComponent(String n, String d, String s) { return null; }
                public org.objectweb.asm.FieldVisitor visitField(int a, String n, String d, String s, Object v) { return null; }
                public org.objectweb.asm.MethodVisitor visitMethod(int a, String n, String d, String s, String[] e) {
                    if ((a & org.objectweb.asm.Opcodes.ACC_STATIC) == 0 || n.equals("<clinit>")) return null;
                    return super.visitMethod(a, n, d, s, e);
                }
            };
            new org.objectweb.asm.ClassReader(engineBytes(OPI + "RoundFunction")).accept(strip, 0);
            defs.put((OPI + "TRoundFunction").replace('/', '.'), cw.toByteArray());
            RL = new ClassLoader(DfcTest.class.getClassLoader()) {
                protected Class<?> loadClass(String n, boolean r) throws ClassNotFoundException {
                    synchronized (getClassLoadingLock(n)) {
                        Class<?> c = findLoadedClass(n);
                        if (c == null && defs.containsKey(n)) { byte[] d = defs.get(n); c = defineClass(n, d, 0, d.length); }
                        return c != null ? c : super.loadClass(n, r);
                    }
                }
            };
            return RL;
        } catch (java.io.IOException e) { throw new RuntimeException(e); }
    }
    static DensitySampler mkRound(String n, Object... args) {
        try {
            Class<?> c = Class.forName(OPP + n, true, roundLoader());
            java.lang.reflect.RecordComponent[] rc = c.getRecordComponents();
            Class<?>[] t = new Class<?>[rc.length];
            for (int i = 0; i < rc.length; i++) t[i] = rc[i].getType();
            java.lang.reflect.Constructor<?> k = c.getDeclaredConstructor(t);
            k.setAccessible(true);
            return (DensitySampler)k.newInstance(args);
        } catch (ReflectiveOperationException e) { throw new RuntimeException(n, e); }
    }
    static Class<?> cls(String n) { try { return Class.forName(OPP + n); } catch (ClassNotFoundException e) { throw new RuntimeException(e); } }
    static DensitySampler gradient() {
        try {
            Object axis = Class.forName("net.minecraft.core.Direction$Axis").getEnumConstants()[rnd.nextInt(3)];
            int a = rnd.nextInt(800) - 400, b = rnd.nextInt(800) - 400;
            Class<?> c = Class.forName("net.minecraft.world.level.levelgen.densityfunction.generator.GradientFunction$ClampedSampler");
            java.lang.reflect.RecordComponent[] rc = c.getRecordComponents();
            Class<?>[] t = new Class<?>[rc.length];
            for (int i = 0; i < rc.length; i++) t[i] = rc[i].getType();
            java.lang.reflect.Constructor<?> k = c.getDeclaredConstructor(t);
            k.setAccessible(true);
            return (DensitySampler)k.newInstance(axis, rnd.nextInt(800) - 400, Math.min(a, b), Math.max(a, b), rf(), rnd.nextFloat() * 0.02f - 0.01f);
        } catch (ReflectiveOperationException e) { throw new RuntimeException(e); }
    }
    static double rd() { return rnd.nextInt(6) == 0 ? new double[]{0, -0.0, 2, 0.5, -1, Double.NaN}[rnd.nextInt(6)] : rnd.nextDouble() * 4 - 1; }
    static final String OPP = "net.minecraft.world.level.levelgen.densityfunction.op.";
    static DensitySampler mk(String cls, Object... args) {
        try {
            Class<?> c = Class.forName(OPP + cls);
            java.lang.reflect.RecordComponent[] rc = c.getRecordComponents();
            Class<?>[] t = new Class<?>[rc.length];
            for (int i = 0; i < rc.length; i++) t[i] = rc[i].getType();
            java.lang.reflect.Constructor<?> k = c.getDeclaredConstructor(t);
            k.setAccessible(true);
            return (DensitySampler)k.newInstance(args);
        } catch (ReflectiveOperationException e) { throw new RuntimeException(cls, e); }
    }
    /** range bounds inside the leaves' value range, sometimes a special value or an empty range */
    static float[] range() { float a = rf(), b = rf(); return rnd.nextInt(8) == 0 ? new float[]{b, a} : new float[]{Math.min(a, b), Math.max(a, b)}; }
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
            case "RangeChoice": { float[] r = range(); return mk("RangeChoiceFunction$Sampler", gen(depth + 1, null), r[0], r[1], gen(depth + 1, null), gen(depth + 1, null)); }
            case "RCConst": { float[] r = range(); return mk("RangeChoiceFunction$ConstSampler", gen(depth + 1, null), r[0], r[1], rf(), rf()); }
            case "RCConstIn": { float[] r = range(); return mk("RangeChoiceFunction$ConstInSampler", gen(depth + 1, null), r[0], r[1], rf(), gen(depth + 1, null)); }
            case "RCConstOut": { float[] r = range(); return mk("RangeChoiceFunction$ConstOutSampler", gen(depth + 1, null), r[0], r[1], gen(depth + 1, null), rf()); }
            case "SingleThreshold": return mk("IntervalSelectFunction$SingleThresholdSampler", gen(depth + 1, null), rf(), gen(depth + 1, null), gen(depth + 1, null));
            case "Lerp": return mk("LerpFunction$Sampler", gen(depth + 1, null), gen(depth + 1, null), gen(depth + 1, null));
            case "LerpConstFirst": return mk("LerpFunction$ConstFirstSampler", gen(depth + 1, null), rf(), gen(depth + 1, null));
            case "LerpConstSecond": return mk("LerpFunction$ConstSecondSampler", gen(depth + 1, null), gen(depth + 1, null), rf());
            case "Pow": return mk("PowFunction$Sampler", gen(depth + 1, null), gen(depth + 1, null));
            case "PowConstBase": return mk("PowFunction$ConstBaseSampler", rd(), gen(depth + 1, null));
            case "PowConstExp": return mk("PowFunction$ConstExponentSampler", gen(depth + 1, null), rd());
            case "Round": return mkRound("RoundFunction$Sampler", roundType(), gen(depth + 1, null), rnd.nextInt(5) == 0 ? new ConstantFunction.Sampler(0f) : gen(depth + 1, null));
            case "RoundInt": return mkRound("RoundFunction$IntegerMultipleSampler", roundType(), gen(depth + 1, null));
            case "GradClamped": return new BinaryFunction.AddSampler(gradient(), gen(depth + 1, null)); // the gradient has no children: fused under an op
            case "DistToPoint": {
                try {
                    Object metric = Class.forName("net.minecraft.world.level.levelgen.densityfunction.DistanceMetric").getEnumConstants()[rnd.nextInt(4)];
                    Class<?> c = Class.forName("net.minecraft.world.level.levelgen.densityfunction.generator.DistanceToPointFunction$Sampler");
                    java.lang.reflect.Constructor<?> k = c.getDeclaredConstructor(int.class, int.class, int.class, metric.getClass());
                    k.setAccessible(true);
                    DensitySampler d = (DensitySampler)k.newInstance(rnd.nextInt(2000) - 1000, rnd.nextInt(400) - 64, rnd.nextInt(2000) - 1000, metric);
                    return new BinaryFunction.AddSampler(d, gen(depth + 1, null));
                } catch (ReflectiveOperationException e) { throw new RuntimeException(e); }
            }
            case "GradRepeat": return new BinaryFunction.AddSampler(gradRecord("RepeatSampler", false), gen(depth + 1, null));
            case "GradMirrored": return new BinaryFunction.AddSampler(gradRecord("MirroredRepeatSampler", false), gen(depth + 1, null));
            case "SliceX": return mk("SliceFunction$XSampler", coordTree(depth), rnd.nextInt(2000) - 1000);
            case "SliceY": return mk("SliceFunction$YSampler", coordTree(depth), rnd.nextInt(400) - 64);
            case "SliceZ": return mk("SliceFunction$ZSampler", coordTree(depth), rnd.nextInt(2000) - 1000);
            case "SliceXz": return mk("SliceFunction$XzSampler", coordTree(depth), rnd.nextInt(2000) - 1000, rnd.nextInt(2000) - 1000);
            case "IntervalSelect": {
                int n = 1 + rnd.nextInt(4);
                float[] th = new float[n];
                for (int i = 0; i < n; i++) th[i] = rf();
                Arrays.sort(th);
                DensitySampler[] ss = new DensitySampler[n + 1];
                for (int i = 0; i <= n; i++) ss[i] = gen(depth + 1, null);
                return mk("IntervalSelectFunction$Sampler", gen(depth + 1, null), th, ss);
            }
            default: return new BinaryFunction.ConstAddSampler(new ConstantFunction.Sampler(rf()), rf()); // constant leaf under an op
        }
    }

    static DensitySampler wrapChain(String op, DensitySampler in) {
        switch (op) {
            case "Abs": return new UnaryFunction.AbsSampler(in);
            case "Square": return new UnaryFunction.SquareSampler(in);
            case "Cube": return new UnaryFunction.CubeSampler(in);
            case "Sqrt": return new UnaryFunction.SqrtSampler(in);
            case "LeakyReLU": return new UnaryFunction.LeakyReLUSampler(in, rnd.nextBoolean() ? 0.5f : 0.25f);
            case "Reciprocal": return new UnaryFunction.ReciprocalSampler(in);
            case "Negate": return new UnaryFunction.NegateSampler(in);
            case "Squeeze": return new UnaryFunction.SqueezeSampler(in);
            case "Log": return new UnaryFunction.LogSampler(in);
            case "Sign": return new UnaryFunction.SignSampler(in);
            case "ConstAdd": return new BinaryFunction.ConstAddSampler(in, rf());
            case "ConstSub": return new BinaryFunction.ConstSubSampler(rf(), in);
            case "ConstMul": return new BinaryFunction.ConstMulSampler(in, rf());
            case "ConstDiv": return new BinaryFunction.ConstDivSampler(rf(), in);
            case "ConstMin": return new BinaryFunction.ConstMinSampler(in, rf());
            case "ConstMax": return new BinaryFunction.ConstMaxSampler(in, rf());
            default: { float x = rf(), y = rf(); return new ClampFunction.Sampler(in, Math.min(x, y), Math.max(x, y)); }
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
                // W3: compared like sampleValue (Float.floatToIntBits: every NaN equal, -0 != +0). Both sides run 26.3's own
                // sampleVolume on the same tree, and HotSpot's interpreted vs vectorized code gives NaNs either sign bit.
                for (int i = 0; i < vol.size(); i++) if (Float.isNaN(b1.get(i)) && Float.isNaN(b2.get(i)) && Float.floatToRawIntBits(b1.get(i)) != Float.floatToRawIntBits(b2.get(i))) nanOnly++;
                for (int i = 0; i < vol.size(); i++) check(Float.floatToIntBits(b1.get(i)) == Float.floatToIntBits(b2.get(i)), op + " sampleVolume at " + i + ": " + b1.get(i) + " vs " + b2.get(i) + " (bits " + Integer.toHexString(Float.floatToRawIntBits(b1.get(i))) + " vs " + Integer.toHexString(Float.floatToRawIntBits(b2.get(i))) + ", comp " + comp.getClass().getSimpleName() + ")");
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
        // W3 sampleVolume fusion, part 1: root chains of 2-7 element-wise ops over a leaf or a non-chain subtree,
        // compared on three volume shapes, raw float bits except NaN payloads (counted), -0 and +0 distinct
        String[] CHAIN = {"Abs","Square","Cube","Sqrt","LeakyReLU","Reciprocal","Negate","Squeeze","Log","Sign",
            "ConstAdd","ConstSub","ConstMul","ConstDiv","ConstMin","ConstMax","Clamp"};
        DensityVolume[] vols = {vol, new DensityVolume(1, 48, 1, 3, -64, -7), new DensityVolume(5, 5, 5, -100, 0, 40)};
        int fused0 = BytecodeGen.VOLUME_FUSED.get(), chainTrees = 0, volChecks0 = checks;
        List<DensitySampler[]> volPairs = new ArrayList<>();
        for (int t = 0; t < 400; t++) {
            leaves.clear();
            DensitySampler base = rnd.nextBoolean() ? new Leaf(t) : gen(3, rnd.nextBoolean() ? "Add" : "Mul");
            DensitySampler tree = base;
            int n = 2 + rnd.nextInt(6);
            for (int i = 0; i < n; i++) tree = wrapChain(CHAIN[rnd.nextInt(CHAIN.length)], tree);
            DensitySampler comp = BytecodeGen.compile(tree);
            chainTrees++;
            for (DensityVolume v : vols) {
                DensityBuffer b1 = DensityBuffer.createUnpooled(v.size()), b2 = DensityBuffer.createUnpooled(v.size());
                tree.sampleVolume(ctx, b1, v); comp.sampleVolume(ctx, b2, v);
                for (int i = 0; i < v.size(); i++) {
                    float p = b1.get(i), q = b2.get(i);
                    if (Float.isNaN(p) && Float.isNaN(q)) { if (Float.floatToRawIntBits(p) != Float.floatToRawIntBits(q)) nanOnly++; checks++; continue; }
                    check(Float.floatToRawIntBits(p) == Float.floatToRawIntBits(q), "chain sampleVolume " + p + " vs " + q + " tree " + tree);
                }
            }
            if (t < 40) volPairs.add(new DensitySampler[]{tree, comp});
        }
        System.out.println("volume chains: " + chainTrees + " trees, " + (BytecodeGen.VOLUME_FUSED.get() - fused0) + " compiled with a fused sampleVolume, " + (checks - volChecks0) + " volume cells checked");
        {
            long[] b = {Long.MAX_VALUE, Long.MAX_VALUE}; float vs = 0;
            DensityBuffer buf = DensityBuffer.createUnpooled(vol.size());
            for (int pass = 0; pass < 2; pass++) for (int r = 0; r < 5; r++) for (int w = 0; w < 2; w++) {
                long t0 = System.nanoTime();
                for (int i = 0; i < 4000; i++) { DensitySampler[] p = volPairs.get(i % volPairs.size()); p[w].sampleVolume(ctx, buf, vol); vs += buf.get(i % vol.size()); }
                if (pass == 1) b[w] = Math.min(b[w], System.nanoTime() - t0);
            }
            System.out.println(String.format("timing sampleVolume chains (desktop JVM, 40 trees, 4000 volumes of %d cells): 26.3 %.1f ms, compiled %.1f ms, ratio %.2f (sink %s)", vol.size(), b[0] / 1e6, b[1] / 1e6, (double)b[1] / b[0], vs));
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
