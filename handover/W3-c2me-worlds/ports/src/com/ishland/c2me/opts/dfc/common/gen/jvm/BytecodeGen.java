package com.ishland.c2me.opts.dfc.common.gen.jvm;

// W2 port (26.2 -> 26.3), C2ME density-function compiler, core (step 5, part 1).
//
// 26.2 C2ME turned a DensityFunction tree into an AST (McToAst) and generated one class per tree with a point method
// (compute) and an array method (fill). 26.3 replaced 26.2's DensityFunction.compute/fillArray with
// DensityFunctionCompiler, which compiles each tree to a tree of float DensitySampler records (BinaryFunction.AddSampler,
// UnaryFunction.SquareSampler, ...), each with sampleValue (one point) and sampleVolume (a whole DensityVolume, which
// Webcraft batches and runs with its SIMD kernels for the noise leaves).
//
// This core reads the sampler tree 26.3 built (so every specialisation 26.3 chose - constant operands, non-overlapping
// min/max, the beardifier add - is kept) and writes one class whose sampleValue is the whole arithmetic tree as
// straight-line float bytecode: each op is the exact float operation (or the same Mth/Math call) 26.3's record runs,
// in the same order, with the same short-circuits (Mul/Div skip the right side when the left is 0, Min/Max when the left
// is past the right side's range). W3 adds 26.3's selects (RangeChoice and its three constant-branch forms,
// IntervalSelect's SingleThreshold, Lerp and its two constant-endpoint forms), with the same compares (fcmpl / fcmpg, so
// NaN takes the same branch) and only the taken branch evaluated, as 26.3 does. Samplers it does not fuse (noise, caches, interpolation, splines, the beardifier
// add, mod samplers) are called as leaves. sampleVolume runs 26.3's own sampler tree (its batched, SIMD-backed path);
// fusing it needs the per-op Y-slice logic of 26.3's volume code and is the next part (see the W2 hand-over).
import java.lang.invoke.MethodHandles;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;
import net.minecraft.world.level.levelgen.densityfunction.DensitySampler;
import net.minecraft.world.level.levelgen.densityfunction.generator.ConstantFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.BinaryFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.ClampFunction;
import net.minecraft.world.level.levelgen.densityfunction.op.UnaryFunction;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Label;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class BytecodeGen {
   private static final Logger LOGGER = LoggerFactory.getLogger("C2ME DFC");
   private static final String SAMPLER = "net/minecraft/world/level/levelgen/densityfunction/DensitySampler";
   private static final String CTX = "net/minecraft/world/level/levelgen/densityfunction/SamplerContext";
   private static final String BUFFER = "net/minecraft/world/level/levelgen/densityfunction/DensityBuffer";
   private static final String VOLUME = "net/minecraft/world/level/levelgen/densityfunction/DensityVolume";
   private static final String MTH = "net/minecraft/util/Mth";
   private static final String VALUE_DESC = "(L" + CTX + ";III)F";
   private static final AtomicInteger COUNTER = new AtomicInteger();
   private static final AtomicInteger COMPILED = new AtomicInteger();
   /** W3: compiled trees whose sampleVolume is the fused element-wise chain (read by DfcTest and the log line) */
   public static final AtomicInteger VOLUME_FUSED = new AtomicInteger();

   private final List<DensitySampler> leaves = new ArrayList<>();
   private final Map<DensitySampler, Integer> leafIndex = new IdentityHashMap<>();
   private int fused;
   private int nextLocal = 5; // 0 this, 1 context, 2 x, 3 y, 4 z
   // W3: the int locals that hold the x / y / z a node is sampled at (a fused Slice points one of them at a constant)
   private int cx = 2, cy = 3, cz = 4;

   private BytecodeGen() {
   }

   /** The C2ME-compiled sampler for 26.3's compiled sampler tree, or the tree itself when nothing would be fused. */
   public static DensitySampler compile(DensitySampler original) {
      if (original == null) {
         return null;
      }
      if (BENCH && benched) {
         benchOps(); // test builds only: the next op of the per-op browser bench
      }
      int chainLen = volumeChainLength(original);
      if (chainLen < 2 && !isFusable(original)) {
         // W2 (browser run d6: no tree was compiled): 26.3's tree roots are mostly non-fused samplers (interpolation,
         // caches, splines, range choice) with arithmetic subtrees below. Those records are rebuilt with their
         // fusable sampler children compiled; nothing else in the record changes. CachingDensitySampler is kept as is
         // (its input is compiled by the prepareCache hook and its identity is the cache slot).
         return compileChildren(original, 0);
      }
      if (chainLen < 2 && countFusable(original) < 2) {
         return original;
      }
      try {
         BytecodeGen gen = new BytecodeGen();
         byte[] bytes = gen.write(original, "com/ishland/c2me/opts/dfc/common/gen/jvm/CompiledDensityFunction$" + COUNTER.incrementAndGet());
         MethodHandles.Lookup lookup = MethodHandles.lookup().defineHiddenClass(bytes, true);
         DensitySampler compiled = (DensitySampler)lookup.findConstructor(lookup.lookupClass(),
               java.lang.invoke.MethodType.methodType(void.class, DensitySampler[].class, DensitySampler.class))
            .invoke(gen.leaves.toArray(new DensitySampler[0]), original);
         int n = COMPILED.incrementAndGet();
         if ((n & (n - 1)) == 0) {
            LOGGER.info("Compiled {} density function trees (last: {} ops fused, {} leaves; {} with a fused sampleVolume chain)", n, gen.fused, gen.leaves.size(), VOLUME_FUSED.get());
         }
         if (n <= TIMED_TREES) {
            timeOnce(n, original, compiled, gen);
         }
         return compiled;
      } catch (Throwable t) {
         LOGGER.error("Could not compile density function tree {}", original, t);
         return original;
      }
   }

   /** W2 measurement: the first trees compiled in a run are timed once in place (in the browser this is Webcraft's JVM
    *  with its SIMD noise kernels under the leaves): 2 x 2000 sampleValue calls on a fixed point grid, 26.3's tree then
    *  the compiled class, best of 3, logged. shortcut: always on for the first TIMED_TREES trees (a few ms once per
    *  run); remove or gate it once the per-op timings are in the hand-over. */
   private static final int TIMED_TREES = 6;

   private static void timeOnce(int n, DensitySampler original, DensitySampler compiled, BytecodeGen gen) {
      try {
         net.minecraft.world.level.levelgen.densityfunction.SamplerContext ctx = net.minecraft.world.level.levelgen.densityfunction.SamplerContext.EMPTY_UNCACHED;
         long[] best = {Long.MAX_VALUE, Long.MAX_VALUE};
         float sink = 0;
         for (int r = 0; r < 3; r++) {
            for (int w = 0; w < 2; w++) {
               DensitySampler s = w == 0 ? original : compiled;
               long t0 = System.nanoTime();
               for (int i = 0; i < 2000; i++) {
                  sink += s.sampleValue(ctx, (i & 15) * 4, ((i >> 4) & 15) * 8 - 64, (i >> 8) * 4);
               }
               best[w] = Math.min(best[w], System.nanoTime() - t0);
            }
         }
         LOGGER.info("DFC timing tree {} ({} ops fused, {} leaves): 26.3 tree {} us, C2ME compiled {} us per 2000 sampleValue calls (check {})",
            n, gen.fused, gen.leaves.size(), best[0] / 1000, best[1] / 1000, sink);
      } catch (Throwable t) {
         LOGGER.info("DFC timing tree {} skipped: {}", n, t.toString());
      }
   }

   /** W3 measurement, test builds only (the shipped class has BENCH = false; tools\bench-src.py writes the test copy):
    *  once per run, for each of the 24 fused ops, a tree with that op at all 7 inner nodes (binary: full depth-3 tree;
    *  unary: a chain of 7) over 8 / 1 real leaf samplers taken from the world's own trees, timed 26.3 tree vs compiled
    *  class, 4000 sampleValue calls, best of 5 alternating rounds, values checked bit for bit. */
   static final boolean BENCH = false;
   private static final String[] BENCH_OPS = {"Add", "Sub", "Mul", "Div", "Min", "Max", "ConstAdd", "ConstSub", "ConstMul", "ConstDiv",
      "ConstMin", "ConstMax", "Abs", "Square", "Cube", "Sqrt", "LeakyReLU", "Reciprocal", "Negate", "Squeeze", "Log", "Sign", "Clamp", "Constant",
      "RangeChoice", "SingleThreshold", "Lerp", "Pow", "Round"};

   /** a 26.3 package-private sampler record built through its canonical constructor (bench trees only) */
   private static DensitySampler benchRecord(String cls, Object... args) {
      try {
         Class<?> c = Class.forName(cls);
         java.lang.reflect.RecordComponent[] rc = c.getRecordComponents();
         Class<?>[] t = new Class<?>[rc.length];
         for (int i = 0; i < rc.length; i++) t[i] = rc[i].getType();
         java.lang.reflect.Constructor<?> k = c.getDeclaredConstructor(t);
         k.setAccessible(true);
         return (DensitySampler)k.newInstance(args);
      } catch (ReflectiveOperationException e) {
         throw new IllegalStateException("C2ME DFC bench: cannot build " + cls, e);
      }
   }
   private static final List<DensitySampler> BENCH_LEAVES = new ArrayList<>();
   private static volatile boolean benched;

   private static void benchLeaf(DensitySampler leaf) {
      if (BENCH && !benched && BENCH_LEAVES.size() < 8 && !BENCH_LEAVES.contains(leaf)) {
         try { // only leaves that sample without a chunk context (noise, gradients, constants-like)
            leaf.sampleValue(net.minecraft.world.level.levelgen.densityfunction.SamplerContext.EMPTY_UNCACHED, 0, 0, 0);
         } catch (Throwable t) {
            return;
         }
         BENCH_LEAVES.add(leaf);
         if (BENCH_LEAVES.size() == 8) {
            benched = true;
            benchOps();
         }
      }
   }

   private static DensitySampler benchTree(String op, int depth, int[] leaf) {
      if (depth == 3) {
         return BENCH_LEAVES.get(leaf[0]++ & 7);
      }
      switch (op) {
         case "Add": return new BinaryFunction.AddSampler(benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "Sub": return new BinaryFunction.SubSampler(benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "Mul": return new BinaryFunction.MulSampler(benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "Div": return new BinaryFunction.DivSampler(benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "Min": return new BinaryFunction.MinSampler(benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf), Float.NEGATIVE_INFINITY);
         case "Max": return new BinaryFunction.MaxSampler(benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf), Float.POSITIVE_INFINITY);
         // W3 selects: full ternary depth-3 trees (13 select nodes, 27 leaves)
         case "RangeChoice": return benchRecord(RC, benchTree(op, depth + 1, leaf), -0.25F, 0.25F, benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "SingleThreshold": return benchRecord(ST, benchTree(op, depth + 1, leaf), 0.0F, benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "Lerp": return benchRecord(LERP, benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "Pow": return benchRecord(POW, benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         case "Round": {
            Object floor;
            try { floor = Class.forName(OP + "RoundFunction$Type").getEnumConstants()[0]; } catch (ClassNotFoundException e) { throw new IllegalStateException(e); }
            return benchRecord(ROUND, floor, benchTree(op, depth + 1, leaf), benchTree(op, depth + 1, leaf));
         }
         default: break;
      }
      // unary and constant-operand ops: a chain (depth 0..2 here gives 3 levels; the caller nests it to 7)
      DensitySampler in = benchTree(op, depth + 1, leaf);
      switch (op) {
         case "ConstAdd": return new BinaryFunction.ConstAddSampler(in, 0.75F);
         case "ConstSub": return new BinaryFunction.ConstSubSampler(0.75F, in);
         case "ConstMul": return new BinaryFunction.ConstMulSampler(in, 0.75F);
         case "ConstDiv": return new BinaryFunction.ConstDivSampler(0.75F, in);
         case "ConstMin": return new BinaryFunction.ConstMinSampler(in, 0.75F);
         case "ConstMax": return new BinaryFunction.ConstMaxSampler(in, -0.75F);
         case "Abs": return new UnaryFunction.AbsSampler(in);
         case "Square": return new UnaryFunction.SquareSampler(in);
         case "Cube": return new UnaryFunction.CubeSampler(in);
         case "Sqrt": return new UnaryFunction.SqrtSampler(in);
         case "LeakyReLU": return new UnaryFunction.LeakyReLUSampler(in, 0.5F);
         case "Reciprocal": return new UnaryFunction.ReciprocalSampler(in);
         case "Negate": return new UnaryFunction.NegateSampler(in);
         case "Squeeze": return new UnaryFunction.SqueezeSampler(in);
         case "Log": return new UnaryFunction.LogSampler(in);
         case "Sign": return new UnaryFunction.SignSampler(in);
         case "Clamp": return new ClampFunction.Sampler(in, -0.5F, 0.5F);
         default: return new BinaryFunction.ConstAddSampler(new BinaryFunction.AddSampler(in, new ConstantFunction.Sampler(0.25F)), 0.5F);
      }
   }

   // W3 (s2, 18:50): one op per call, so no single JVM loop runs long (Webcraft aborts a loop after about 12 s, and the
   // world's noise leaves cost about 0.15 ms per call); called once when the leaves are collected and then once per
   // compiled tree until every op has run. 1000 calls, best of 3 alternating rounds.
   private static int benchNext;
   private static final StringBuilder BENCH_KEEP = new StringBuilder();

   private static void benchOps() {
      if (benchNext >= BENCH_OPS.length) return;
      String op = BENCH_OPS[benchNext++];
      net.minecraft.world.level.levelgen.densityfunction.SamplerContext ctx = net.minecraft.world.level.levelgen.densityfunction.SamplerContext.EMPTY_UNCACHED;
      StringBuilder keep = BENCH_KEEP;
      {
         try {
            DensitySampler tree = benchTree(op, 0, new int[1]);
            boolean unary = !(op.equals("Add") || op.equals("Sub") || op.equals("Mul") || op.equals("Div") || op.equals("Min") || op.equals("Max")
               || op.equals("RangeChoice") || op.equals("SingleThreshold") || op.equals("Lerp") || op.equals("Pow") || op.equals("Round"));
            if (unary) { // 3 + 3 + 1 levels of the same op: 7 op nodes over one leaf
               tree = benchTree(op, 0, new int[1]);
               for (int i = 0; i < 4; i++) tree = wrapSame(op, tree);
            }
            BytecodeGen gen = new BytecodeGen();
            byte[] bytes = gen.write(tree, "com/ishland/c2me/opts/dfc/common/gen/jvm/CompiledDensityFunction$" + COUNTER.incrementAndGet());
            MethodHandles.Lookup lookup = MethodHandles.lookup().defineHiddenClass(bytes, true);
            DensitySampler compiled = (DensitySampler)lookup.findConstructor(lookup.lookupClass(),
                  java.lang.invoke.MethodType.methodType(void.class, DensitySampler[].class, DensitySampler.class))
               .invoke(gen.leaves.toArray(new DensitySampler[0]), tree);
            int diff = 0;
            for (int i = 0; i < 256; i++) {
               int x = (i & 15) * 4, y = ((i >> 4) & 15) * 8 - 64, z = (i >> 3) * 4;
               int a = Float.floatToIntBits(tree.sampleValue(ctx, x, y, z)), b = Float.floatToIntBits(compiled.sampleValue(ctx, x, y, z));
               if (a != b && !(Float.isNaN(Float.intBitsToFloat(a)) && Float.isNaN(Float.intBitsToFloat(b)))) diff++;
            }
            long[] best = {Long.MAX_VALUE, Long.MAX_VALUE};
            float sink = 0;
            for (int r = 0; r < 3; r++) {
               for (int w = 0; w < 2; w++) {
                  DensitySampler s = w == 0 ? tree : compiled;
                  long t0 = System.nanoTime();
                  for (int i = 0; i < 1000; i++) {
                     sink += s.sampleValue(ctx, (i & 15) * 4, ((i >> 4) & 15) * 8 - 64, (i >> 8) * 4);
                  }
                  best[w] = Math.min(best[w], System.nanoTime() - t0);
               }
            }
            LOGGER.info("DFC bench op {}: 26.3 {} us, compiled {} us per 1000 sampleValue calls, ratio {}, {} fused, {} leaves, value diffs {} (check {})",
               op, best[0] / 1000, best[1] / 1000, String.format("%.3f", best[1] / (double)Math.max(1, best[0])), gen.fused, gen.leaves.size(), diff, sink);
            if (best[1] < best[0]) keep.append(op).append(' ');
         } catch (Throwable t) {
            LOGGER.info("DFC bench op {} skipped: {}", op, t.toString());
         }
      }
      if (benchNext == BENCH_OPS.length) LOGGER.info("DFC bench: compiled faster for: {}", keep.toString().trim());
   }

   private static DensitySampler wrapSame(String op, DensitySampler in) {
      switch (op) {
         case "ConstAdd": return new BinaryFunction.ConstAddSampler(in, 0.75F);
         case "ConstSub": return new BinaryFunction.ConstSubSampler(0.75F, in);
         case "ConstMul": return new BinaryFunction.ConstMulSampler(in, 0.75F);
         case "ConstDiv": return new BinaryFunction.ConstDivSampler(0.75F, in);
         case "ConstMin": return new BinaryFunction.ConstMinSampler(in, 0.75F);
         case "ConstMax": return new BinaryFunction.ConstMaxSampler(in, -0.75F);
         case "Abs": return new UnaryFunction.AbsSampler(in);
         case "Square": return new UnaryFunction.SquareSampler(in);
         case "Cube": return new UnaryFunction.CubeSampler(in);
         case "Sqrt": return new UnaryFunction.SqrtSampler(in);
         case "LeakyReLU": return new UnaryFunction.LeakyReLUSampler(in, 0.5F);
         case "Reciprocal": return new UnaryFunction.ReciprocalSampler(in);
         case "Negate": return new UnaryFunction.NegateSampler(in);
         case "Squeeze": return new UnaryFunction.SqueezeSampler(in);
         case "Log": return new UnaryFunction.LogSampler(in);
         case "Sign": return new UnaryFunction.SignSampler(in);
         case "Clamp": return new ClampFunction.Sampler(in, -0.5F, 0.5F);
         default: return new BinaryFunction.ConstAddSampler(in, 0.5F);
      }
   }

   private static DensitySampler compileChildren(DensitySampler s, int depth) {
      Class<?> c = s.getClass();
      if (depth > 64 || !c.isRecord() || s instanceof net.minecraft.world.level.levelgen.densityfunction.CachingDensitySampler) {
         return s;
      }
      try {
         java.lang.reflect.RecordComponent[] comps = c.getRecordComponents();
         Object[] args = new Object[comps.length];
         Class<?>[] types = new Class<?>[comps.length];
         boolean changed = false;
         for (int i = 0; i < comps.length; i++) {
            java.lang.reflect.Method acc = comps[i].getAccessor();
            acc.setAccessible(true);
            Object v = acc.invoke(s);
            types[i] = comps[i].getType();
            if (v instanceof DensitySampler child && types[i].isAssignableFrom(DensitySampler.class)) {
               DensitySampler nc = isFusable(child) || volumeChainLength(child) >= 2 ? compile(child) : compileChildren(child, depth + 1);
               if (nc != child) {
                  v = nc;
                  changed = true;
               }
            }
            args[i] = v;
         }
         if (!changed) {
            return s;
         }
         java.lang.reflect.Constructor<?> ctor = c.getDeclaredConstructor(types);
         ctor.setAccessible(true);
         return (DensitySampler)ctor.newInstance(args);
      } catch (Throwable t) {
         LOGGER.warn("C2ME DFC: kept {} uncompiled ({})", c.getName(), t.toString());
         return s;
      }
   }

   // W3 (step 3, next ops): 26.3's selects. Their records are package-private, so they are matched by class name and
   // their components read once, at compile time, through the record accessors; the generated code only calls the
   // public DensitySampler interface on the child samplers and loads the float components as constants.
   private static final String OP = "net.minecraft.world.level.levelgen.densityfunction.op.";
   static final String RC = OP + "RangeChoiceFunction$Sampler", RC_C = OP + "RangeChoiceFunction$ConstSampler",
      RC_IN = OP + "RangeChoiceFunction$ConstInSampler", RC_OUT = OP + "RangeChoiceFunction$ConstOutSampler",
      ST = OP + "IntervalSelectFunction$SingleThresholdSampler",
      LERP = OP + "LerpFunction$Sampler", LERP_F = OP + "LerpFunction$ConstFirstSampler", LERP_S = OP + "LerpFunction$ConstSecondSampler";

   private static boolean isSelect(DensitySampler s) {
      String n = s.getClass().getName();
      return n.equals(RC) || n.equals(RC_C) || n.equals(RC_IN) || n.equals(RC_OUT) || n.equals(ST)
         || n.equals(LERP) || n.equals(LERP_F) || n.equals(LERP_S);
   }

   /** Record component of a 26.3 sampler, read through its accessor. */
   static Object comp(DensitySampler s, String name) {
      try {
         java.lang.reflect.Method m = s.getClass().getDeclaredMethod(name);
         m.setAccessible(true);
         return m.invoke(s);
      } catch (ReflectiveOperationException e) {
         throw new IllegalStateException("C2ME DFC: no component " + name + " on " + s.getClass().getName(), e);
      }
   }

   private static void addIfSampler(List<DensitySampler> out, Object o) {
      if (o instanceof DensitySampler d) out.add(d);
   }

   private static DensitySampler[] selectChildren(DensitySampler s) {
      String n = s.getClass().getName();
      List<DensitySampler> out = new ArrayList<>(3);
      if (n.equals(ST)) {
         addIfSampler(out, comp(s, "input")); addIfSampler(out, comp(s, "ifBelow")); addIfSampler(out, comp(s, "ifAbove"));
      } else if (n.startsWith(OP + "LerpFunction$")) {
         addIfSampler(out, comp(s, "alpha")); addIfSampler(out, comp(s, "first")); addIfSampler(out, comp(s, "second"));
      } else {
         addIfSampler(out, comp(s, "input")); addIfSampler(out, comp(s, "whenInRange")); addIfSampler(out, comp(s, "whenOutOfRange"));
      }
      return out.toArray(new DensitySampler[0]);
   }

   /** A select branch: a float component as a constant, a sampler component as its fused or leaf value. */
   private void branch(MethodVisitor mv, String owner, Object v) {
      if (v instanceof Float f) {
         mv.visitLdcInsn(f);
      } else {
         this.emit(mv, owner, (DensitySampler)v);
      }
   }

   private void emitSelect(MethodVisitor mv, String owner, DensitySampler s) {
      String n = s.getClass().getName();
      int v = this.local();
      Label second = new Label(), done = new Label();
      if (n.equals(ST)) {
         // v = input; v < threshold ? ifBelow : ifAbove   (fcmpg / ifge: NaN takes ifAbove, as in 26.3)
         this.emit(mv, owner, (DensitySampler)comp(s, "input")); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(comp(s, "threshold")); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGE, second);
         this.branch(mv, owner, comp(s, "ifBelow")); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(second);
         this.branch(mv, owner, comp(s, "ifAbove"));
         mv.visitLabel(done);
      } else if (n.startsWith(OP + "LerpFunction$")) {
         // a = alpha; a == 0 ? first : a == 1 ? second : Mth.lerp(a, first, second)
         Label notZero = new Label(), notOne = new Label();
         Object first = comp(s, "first"), sec = comp(s, "second");
         this.emit(mv, owner, (DensitySampler)comp(s, "alpha")); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCONST_0); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFNE, notZero);
         this.branch(mv, owner, first); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(notZero);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCONST_1); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFNE, notOne);
         this.branch(mv, owner, sec); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(notOne);
         mv.visitVarInsn(Opcodes.FLOAD, v); this.branch(mv, owner, first); this.branch(mv, owner, sec); mth(mv, "lerp", "(FFF)F");
         mv.visitLabel(done);
      } else {
         // RangeChoice: v = input; (v >= minInclusive && v < maxExclusive) ? whenInRange : whenOutOfRange
         this.emit(mv, owner, (DensitySampler)comp(s, "input")); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(comp(s, "minInclusive")); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFLT, second);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(comp(s, "maxExclusive")); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGE, second);
         this.branch(mv, owner, comp(s, "whenInRange")); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(second);
         this.branch(mv, owner, comp(s, "whenOutOfRange"));
         mv.visitLabel(done);
      }
   }

   // W3 (step 3, next ops after the selects): Pow (3 forms), the clamped Y/X/Z gradient (C2ME's YClampedGradientNode),
   // Round (2 forms). Same rule as the selects: matched by class name, components read once at compile time, and the
   // emitted code is each record's own sampleValue (javap -c of v30's classes).
   static final String POW = OP + "PowFunction$Sampler", POW_B = OP + "PowFunction$ConstBaseSampler", POW_E = OP + "PowFunction$ConstExponentSampler",
      ROUND = OP + "RoundFunction$Sampler", ROUND_I = OP + "RoundFunction$IntegerMultipleSampler",
      GRAD_C = "net.minecraft.world.level.levelgen.densityfunction.generator.GradientFunction$ClampedSampler",
      // W3 third batch: the other two gradients, Slice (4 forms), IntervalSelect's general form
      GRAD_R = "net.minecraft.world.level.levelgen.densityfunction.generator.GradientFunction$RepeatSampler",
      GRAD_M = "net.minecraft.world.level.levelgen.densityfunction.generator.GradientFunction$MirroredRepeatSampler",
      SLICE_X = OP + "SliceFunction$XSampler", SLICE_Y = OP + "SliceFunction$YSampler", SLICE_Z = OP + "SliceFunction$ZSampler",
      SLICE_XZ = OP + "SliceFunction$XzSampler", ISEL = OP + "IntervalSelectFunction$Sampler",
      DIST = "net.minecraft.world.level.levelgen.densityfunction.generator.DistanceToPointFunction$Sampler";

   private static boolean isNamedOp(DensitySampler s) {
      String n = s.getClass().getName();
      return n.equals(POW) || n.equals(POW_B) || n.equals(POW_E) || n.equals(ROUND) || n.equals(ROUND_I) || n.equals(GRAD_C)
         || n.equals(GRAD_R) || n.equals(GRAD_M) || n.equals(SLICE_X) || n.equals(SLICE_Y) || n.equals(SLICE_Z) || n.equals(SLICE_XZ)
         || n.equals(ISEL) || n.equals(DIST);
   }

   /** the local holding the coordinate a gradient's axis picks (Direction.Axis.choose(x, y, z)) */
   private int axisSlot(DensitySampler s) {
      String axis = ((Enum<?>)comp(s, "axis")).name();
      return axis.equals("X") ? this.cx : axis.equals("Y") ? this.cy : this.cz;
   }

   private int constLocal(MethodVisitor mv, Object intValue) {
      int l = this.local();
      mv.visitLdcInsn(intValue); mv.visitVarInsn(Opcodes.ISTORE, l);
      return l;
   }

   private static DensitySampler[] namedChildren(DensitySampler s) {
      String n = s.getClass().getName();
      List<DensitySampler> out = new ArrayList<>(2);
      if (n.startsWith(OP + "PowFunction$")) {
         addIfSampler(out, comp(s, "base")); addIfSampler(out, comp(s, "exponent"));
      } else if (n.equals(ROUND)) {
         addIfSampler(out, comp(s, "input")); addIfSampler(out, comp(s, "multiple"));
      } else if (n.equals(ROUND_I) || n.startsWith(OP + "SliceFunction$")) {
         addIfSampler(out, comp(s, "input"));
      } else if (n.equals(ISEL)) {
         addIfSampler(out, comp(s, "input"));
         for (DensitySampler d : (DensitySampler[])comp(s, "samplers")) out.add(d);
      }
      return out.toArray(new DensitySampler[0]);
   }

   /** a Pow operand: a double component as a constant, a sampler component as its float value widened (f2d) */
   private void powOperand(MethodVisitor mv, String owner, Object v) {
      if (v instanceof Double d) {
         mv.visitLdcInsn(d);
      } else {
         this.emit(mv, owner, (DensitySampler)v); mv.visitInsn(Opcodes.F2D);
      }
   }

   /** RoundFunction.roundToInteger(value on stack, type), the type fixed at compile time (FLOOR, ROUND, CEIL, TRUNCATE) */
   private void roundToInteger(MethodVisitor mv, int ordinal) {
      switch (ordinal) {
         case 0: mv.visitInsn(Opcodes.F2D); math(mv, "floor", "(D)D"); mv.visitInsn(Opcodes.D2F); return;
         case 1: math(mv, "round", "(F)I"); mv.visitInsn(Opcodes.I2F); return;
         case 2: mv.visitInsn(Opcodes.F2D); math(mv, "ceil", "(D)D"); mv.visitInsn(Opcodes.D2F); return;
         case 3: {
            // v > 0 ? floor(v) : ceil(v)
            int v = this.local();
            Label ceil = new Label(), done = new Label();
            mv.visitVarInsn(Opcodes.FSTORE, v);
            mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCONST_0); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFLE, ceil);
            mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.F2D); math(mv, "floor", "(D)D"); mv.visitInsn(Opcodes.D2F); mv.visitJumpInsn(Opcodes.GOTO, done);
            mv.visitLabel(ceil);
            mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.F2D); math(mv, "ceil", "(D)D"); mv.visitInsn(Opcodes.D2F);
            mv.visitLabel(done);
            return;
         }
         default: throw new IllegalStateException("C2ME DFC: unknown RoundFunction type ordinal " + ordinal);
      }
   }

   private void emitNamed(MethodVisitor mv, String owner, DensitySampler s) {
      String n = s.getClass().getName();
      if (n.startsWith(OP + "PowFunction$")) {
         // (float)Math.pow((double)base, (double)exponent), base evaluated first
         this.powOperand(mv, owner, comp(s, "base")); this.powOperand(mv, owner, comp(s, "exponent"));
         math(mv, "pow", "(DD)D"); mv.visitInsn(Opcodes.D2F);
      } else if (n.equals(ROUND)) {
         // v = input; m = multiple; m == 0 ? v : roundToInteger(v / m, type) * m   (both always sampled)
         int v = this.local(), m = this.local();
         Label nonZero = new Label(), done = new Label();
         this.emit(mv, owner, (DensitySampler)comp(s, "input")); mv.visitVarInsn(Opcodes.FSTORE, v);
         this.emit(mv, owner, (DensitySampler)comp(s, "multiple")); mv.visitVarInsn(Opcodes.FSTORE, m);
         mv.visitVarInsn(Opcodes.FLOAD, m); mv.visitInsn(Opcodes.FCONST_0); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFNE, nonZero);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(nonZero);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitVarInsn(Opcodes.FLOAD, m); mv.visitInsn(Opcodes.FDIV);
         this.roundToInteger(mv, ((Enum<?>)comp(s, "type")).ordinal());
         mv.visitVarInsn(Opcodes.FLOAD, m); mv.visitInsn(Opcodes.FMUL);
         mv.visitLabel(done);
      } else if (n.equals(ROUND_I)) {
         this.emit(mv, owner, (DensitySampler)comp(s, "input"));
         this.roundToInteger(mv, ((Enum<?>)comp(s, "type")).ordinal());
      } else if (n.startsWith(OP + "SliceFunction$")) {
         // input.sampleValue with the sliced coordinate(s) replaced by the record's constant(s)
         int sx = this.cx, sy = this.cy, sz = this.cz;
         if (n.equals(SLICE_X) || n.equals(SLICE_XZ)) this.cx = this.constLocal(mv, comp(s, "x"));
         if (n.equals(SLICE_Y)) this.cy = this.constLocal(mv, comp(s, "y"));
         if (n.equals(SLICE_Z) || n.equals(SLICE_XZ)) this.cz = this.constLocal(mv, comp(s, "z"));
         this.emit(mv, owner, (DensitySampler)comp(s, "input"));
         this.cx = sx; this.cy = sy; this.cz = sz;
      } else if (n.equals(ISEL)) {
         // v = input; samplers[first i with v < thresholds[i] (fcmpg / ifge), else samplers.length - 1]
         float[] th = (float[])comp(s, "thresholds");
         DensitySampler[] ss = (DensitySampler[])comp(s, "samplers");
         int v = this.local();
         Label done = new Label();
         this.emit(mv, owner, (DensitySampler)comp(s, "input")); mv.visitVarInsn(Opcodes.FSTORE, v);
         for (int i = 0; i < th.length; i++) {
            Label next = new Label();
            mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(th[i]); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGE, next);
            this.emit(mv, owner, ss[i]); mv.visitJumpInsn(Opcodes.GOTO, done);
            mv.visitLabel(next);
         }
         this.emit(mv, owner, ss[ss.length - 1]);
         mv.visitLabel(done);
      } else if (n.equals(DIST)) {
         // metric.compute((float)(px - x), (float)(py - y), (float)(pz - z)); DistanceMetric is an enum, so the metric
         // is its constant (getstatic) and compute is the same virtual call 26.3 makes
         String metric = ((Enum<?>)comp(s, "metric")).name();
         String dm = "net/minecraft/world/level/levelgen/densityfunction/DistanceMetric";
         mv.visitFieldInsn(Opcodes.GETSTATIC, dm, metric, "L" + dm + ";");
         mv.visitLdcInsn(comp(s, "x")); mv.visitVarInsn(Opcodes.ILOAD, this.cx); mv.visitInsn(Opcodes.ISUB); mv.visitInsn(Opcodes.I2F);
         mv.visitLdcInsn(comp(s, "y")); mv.visitVarInsn(Opcodes.ILOAD, this.cy); mv.visitInsn(Opcodes.ISUB); mv.visitInsn(Opcodes.I2F);
         mv.visitLdcInsn(comp(s, "z")); mv.visitVarInsn(Opcodes.ILOAD, this.cz); mv.visitInsn(Opcodes.ISUB); mv.visitInsn(Opcodes.I2F);
         mv.visitMethodInsn(Opcodes.INVOKEVIRTUAL, dm, "compute", "(FFF)F", false);
      } else if (n.equals(GRAD_R)) {
         // fromValue + (float)Math.floorMod(c - fromCoordinate, coordinateRange) * coordinateFactor
         mv.visitLdcInsn(comp(s, "fromValue"));
         mv.visitVarInsn(Opcodes.ILOAD, this.axisSlot(s)); mv.visitLdcInsn(comp(s, "fromCoordinate")); mv.visitInsn(Opcodes.ISUB);
         mv.visitLdcInsn(comp(s, "coordinateRange")); math(mv, "floorMod", "(II)I"); mv.visitInsn(Opcodes.I2F);
         mv.visitLdcInsn(comp(s, "coordinateFactor")); mv.visitInsn(Opcodes.FMUL);
         mv.visitInsn(Opcodes.FADD);
      } else if (n.equals(GRAD_M)) {
         // d = c - from; p = floorDiv(d, range); r = d - p * range;
         // (p & 1) == 0 ? fromValue + (float)r * factor : fromValue + (float)(range - r) * factor
         int d = this.local(), p = this.local(), r = this.local();
         Object range = comp(s, "coordinateRange");
         Label odd = new Label(), done = new Label();
         mv.visitVarInsn(Opcodes.ILOAD, this.axisSlot(s)); mv.visitLdcInsn(comp(s, "fromCoordinate")); mv.visitInsn(Opcodes.ISUB); mv.visitVarInsn(Opcodes.ISTORE, d);
         mv.visitVarInsn(Opcodes.ILOAD, d); mv.visitLdcInsn(range); math(mv, "floorDiv", "(II)I"); mv.visitVarInsn(Opcodes.ISTORE, p);
         mv.visitVarInsn(Opcodes.ILOAD, d); mv.visitVarInsn(Opcodes.ILOAD, p); mv.visitLdcInsn(range); mv.visitInsn(Opcodes.IMUL); mv.visitInsn(Opcodes.ISUB); mv.visitVarInsn(Opcodes.ISTORE, r);
         mv.visitVarInsn(Opcodes.ILOAD, p); mv.visitInsn(Opcodes.ICONST_1); mv.visitInsn(Opcodes.IAND); mv.visitJumpInsn(Opcodes.IFNE, odd);
         mv.visitLdcInsn(comp(s, "fromValue")); mv.visitVarInsn(Opcodes.ILOAD, r); mv.visitInsn(Opcodes.I2F);
         mv.visitLdcInsn(comp(s, "coordinateFactor")); mv.visitInsn(Opcodes.FMUL); mv.visitInsn(Opcodes.FADD); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(odd);
         mv.visitLdcInsn(comp(s, "fromValue")); mv.visitLdcInsn(range); mv.visitVarInsn(Opcodes.ILOAD, r); mv.visitInsn(Opcodes.ISUB); mv.visitInsn(Opcodes.I2F);
         mv.visitLdcInsn(comp(s, "coordinateFactor")); mv.visitInsn(Opcodes.FMUL); mv.visitInsn(Opcodes.FADD);
         mv.visitLabel(done);
      } else {
         // GradientFunction$ClampedSampler.compute(axis.choose(x, y, z)):
         // fromValue + (float)(Mth.clamp(c, minCoordinate, maxCoordinate) - fromCoordinate) * coordinateFactor
         int slot = this.axisSlot(s);
         mv.visitLdcInsn(comp(s, "fromValue"));
         mv.visitVarInsn(Opcodes.ILOAD, slot); mv.visitLdcInsn(comp(s, "minCoordinate")); mv.visitLdcInsn(comp(s, "maxCoordinate"));
         mth(mv, "clamp", "(III)I");
         mv.visitLdcInsn(comp(s, "fromCoordinate")); mv.visitInsn(Opcodes.ISUB); mv.visitInsn(Opcodes.I2F);
         mv.visitLdcInsn(comp(s, "coordinateFactor")); mv.visitInsn(Opcodes.FMUL);
         mv.visitInsn(Opcodes.FADD);
      }
   }

   /** W3 (browser bench, run s2b, 2026-12-25 19:10): fused sampleValue code is kept only for ops where the browser
    *  measured the compiled tree no slower than 26.3's (ratio <= 1.05, one run, 1000 calls, best of 3). These ops
    *  stay 26.3's own records (called as leaves; their sampler children are still compiled): Sub 1.094, Square 1.304,
    *  LeakyReLU 1.074, Negate 1.154, Log 1.067, Clamp 1.091, SingleThreshold 1.096, RangeChoice 1.117 (its three
    *  constant-branch forms with it), and Lerp 1.092 with its two constant forms, which also gave 149 of 256 values
    *  that differ from 26.3's in the browser (0 on the desktop JVM). The volume chain fusion is separate and
    *  bit-exact. */
   static boolean fusionKeptInBrowser(DensitySampler s) {
      String n = s.getClass().getName();
      return !(s instanceof BinaryFunction.SubSampler || s instanceof UnaryFunction.SquareSampler || s instanceof UnaryFunction.LeakyReLUSampler
         || s instanceof UnaryFunction.NegateSampler || s instanceof UnaryFunction.LogSampler || s instanceof ClampFunction.Sampler
         || n.equals(ST) || n.equals(RC) || n.equals(RC_C) || n.equals(RC_IN) || n.equals(RC_OUT)
         || n.equals(LERP) || n.equals(LERP_F) || n.equals(LERP_S));
   }

   static boolean isFusable(DensitySampler s) {
      return fusionKeptInBrowser(s) && isFusableOp(s);
   }

   static boolean isFusableOp(DensitySampler s) {
      return isSelect(s) || isNamedOp(s) || s instanceof BinaryFunction.AddSampler || s instanceof BinaryFunction.SubSampler || s instanceof BinaryFunction.MulSampler
         || s instanceof BinaryFunction.DivSampler || s instanceof BinaryFunction.MinSampler || s instanceof BinaryFunction.MaxSampler
         || s instanceof BinaryFunction.ConstAddSampler || s instanceof BinaryFunction.ConstSubSampler || s instanceof BinaryFunction.ConstMulSampler
         || s instanceof BinaryFunction.ConstDivSampler || s instanceof BinaryFunction.ConstMinSampler || s instanceof BinaryFunction.ConstMaxSampler
         || s instanceof UnaryFunction.AbsSampler || s instanceof UnaryFunction.SquareSampler || s instanceof UnaryFunction.CubeSampler
         || s instanceof UnaryFunction.SqrtSampler || s instanceof UnaryFunction.LeakyReLUSampler || s instanceof UnaryFunction.ReciprocalSampler
         || s instanceof UnaryFunction.NegateSampler || s instanceof UnaryFunction.SqueezeSampler || s instanceof UnaryFunction.LogSampler
         || s instanceof UnaryFunction.SignSampler || s instanceof ClampFunction.Sampler || s instanceof ConstantFunction.Sampler;
   }

   private static DensitySampler[] children(DensitySampler s) {
      if (s instanceof BinaryFunction.AddSampler b) return new DensitySampler[]{b.left(), b.right()};
      if (s instanceof BinaryFunction.SubSampler b) return new DensitySampler[]{b.left(), b.right()};
      if (s instanceof BinaryFunction.MulSampler b) return new DensitySampler[]{b.left(), b.right()};
      if (s instanceof BinaryFunction.DivSampler b) return new DensitySampler[]{b.left(), b.right()};
      if (s instanceof BinaryFunction.MinSampler b) return new DensitySampler[]{b.left(), b.right()};
      if (s instanceof BinaryFunction.MaxSampler b) return new DensitySampler[]{b.left(), b.right()};
      if (s instanceof BinaryFunction.ConstAddSampler b) return new DensitySampler[]{b.left()};
      if (s instanceof BinaryFunction.ConstSubSampler b) return new DensitySampler[]{b.right()};
      if (s instanceof BinaryFunction.ConstMulSampler b) return new DensitySampler[]{b.left()};
      if (s instanceof BinaryFunction.ConstDivSampler b) return new DensitySampler[]{b.right()};
      if (s instanceof BinaryFunction.ConstMinSampler b) return new DensitySampler[]{b.left()};
      if (s instanceof BinaryFunction.ConstMaxSampler b) return new DensitySampler[]{b.left()};
      if (s instanceof UnaryFunction.AbsSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.SquareSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.CubeSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.SqrtSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.LeakyReLUSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.ReciprocalSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.NegateSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.SqueezeSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.LogSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof UnaryFunction.SignSampler u) return new DensitySampler[]{u.input()};
      if (s instanceof ClampFunction.Sampler c) return new DensitySampler[]{c.input()};
      if (isSelect(s)) return selectChildren(s);
      if (isNamedOp(s)) return namedChildren(s);
      return new DensitySampler[0];
   }

   private static int countFusable(DensitySampler s) {
      if (!isFusable(s)) return 0;
      int n = 1;
      for (DensitySampler c : children(s)) n += countFusable(c);
      return n;
   }

   static int volumeChainLength(DensitySampler s) {
      int n = 0;
      for (DensitySampler c = s; isVolumeChainOp(c); c = children(c)[0]) n++;
      return n;
   }

   int volumeChains; // 1 when write() fused the root's element-wise chain into sampleVolume

   /** an op whose 26.3 sampleVolume is "sample the one child into the buffer, then one element-wise loop" */
   static boolean isVolumeChainOp(DensitySampler s) {
      return s instanceof UnaryFunction.AbsSampler || s instanceof UnaryFunction.SquareSampler || s instanceof UnaryFunction.CubeSampler
         || s instanceof UnaryFunction.SqrtSampler || s instanceof UnaryFunction.LeakyReLUSampler || s instanceof UnaryFunction.ReciprocalSampler
         || s instanceof UnaryFunction.NegateSampler || s instanceof UnaryFunction.SqueezeSampler || s instanceof UnaryFunction.LogSampler
         || s instanceof UnaryFunction.SignSampler || s instanceof BinaryFunction.ConstAddSampler || s instanceof BinaryFunction.ConstSubSampler
         || s instanceof BinaryFunction.ConstMulSampler || s instanceof BinaryFunction.ConstDivSampler || s instanceof BinaryFunction.ConstMinSampler
         || s instanceof BinaryFunction.ConstMaxSampler || s instanceof ClampFunction.Sampler;
   }

   /** the loop body of s.sampleVolume (v26.3, javap -c) on the float in local v */
   private static void volumeOp(MethodVisitor mv, DensitySampler s, int v) {
      Label a = new Label(), b = new Label();
      if (s instanceof UnaryFunction.AbsSampler) {
         mv.visitVarInsn(Opcodes.FLOAD, v); math(mv, "abs", "(F)F"); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.SquareSampler) {
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FMUL); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.CubeSampler) {
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FMUL);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FMUL); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.SqrtSampler) {
         mv.visitVarInsn(Opcodes.FLOAD, v); mth(mv, "sqrt", "(F)F"); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.LeakyReLUSampler u) {
         // v fcmpg 0 > 0 ? keep : v * negativeFactor   (NaN kept)
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCONST_0); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGT, a);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(u.negativeFactor()); mv.visitInsn(Opcodes.FMUL); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitLabel(a);
      } else if (s instanceof UnaryFunction.ReciprocalSampler) {
         mv.visitInsn(Opcodes.FCONST_1); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FDIV); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.NegateSampler) {
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FNEG); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.SqueezeSampler) {
         // c < -1 (fcmpg) ? -1 : c > 1 (fcmpl) ? 1 : c; then c / 2 - c * c * c / 24
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(-1.0F); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGE, a);
         mv.visitLdcInsn(-1.0F); mv.visitVarInsn(Opcodes.FSTORE, v); mv.visitJumpInsn(Opcodes.GOTO, b);
         mv.visitLabel(a);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCONST_1); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFLE, b);
         mv.visitInsn(Opcodes.FCONST_1); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitLabel(b);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCONST_2); mv.visitInsn(Opcodes.FDIV);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FMUL); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FMUL);
         mv.visitLdcInsn(24.0F); mv.visitInsn(Opcodes.FDIV); mv.visitInsn(Opcodes.FSUB); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.LogSampler) {
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.F2D); math(mv, "log", "(D)D"); mv.visitInsn(Opcodes.D2F); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof UnaryFunction.SignSampler) {
         mv.visitVarInsn(Opcodes.FLOAD, v); math(mv, "signum", "(F)F"); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof BinaryFunction.ConstAddSampler c) {
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(c.right()); mv.visitInsn(Opcodes.FADD); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof BinaryFunction.ConstSubSampler c) {
         mv.visitLdcInsn(c.left()); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FSUB); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof BinaryFunction.ConstMulSampler c) {
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(c.right()); mv.visitInsn(Opcodes.FMUL); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof BinaryFunction.ConstDivSampler c) {
         mv.visitLdcInsn(c.left()); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FDIV); mv.visitVarInsn(Opcodes.FSTORE, v);
      } else if (s instanceof BinaryFunction.ConstMinSampler c) {
         // r fcmpg v < 0 ? r : v
         mv.visitLdcInsn(c.right()); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGE, a);
         mv.visitLdcInsn(c.right()); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitLabel(a);
      } else if (s instanceof BinaryFunction.ConstMaxSampler c) {
         // r fcmpl v > 0 ? r : v
         mv.visitLdcInsn(c.right()); mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFLE, a);
         mv.visitLdcInsn(c.right()); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitLabel(a);
      } else if (s instanceof ClampFunction.Sampler c) {
         // v fcmpg min < 0 ? min : v fcmpl max > 0 ? max : v
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(c.min()); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGE, a);
         mv.visitLdcInsn(c.min()); mv.visitVarInsn(Opcodes.FSTORE, v); mv.visitJumpInsn(Opcodes.GOTO, b);
         mv.visitLabel(a);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(c.max()); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFLE, b);
         mv.visitLdcInsn(c.max()); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitLabel(b);
      } else {
         throw new IllegalStateException("not a volume chain op: " + s.getClass());
      }
   }

   private byte[] write(DensitySampler root, String name) {
      ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_FRAMES | ClassWriter.COMPUTE_MAXS);
      cw.visit(Opcodes.V25, Opcodes.ACC_PUBLIC | Opcodes.ACC_FINAL | Opcodes.ACC_SUPER, name, null, "java/lang/Object", new String[]{SAMPLER});
      cw.visitField(Opcodes.ACC_PRIVATE | Opcodes.ACC_FINAL, "leaves", "[L" + SAMPLER + ";", null, null).visitEnd();
      cw.visitField(Opcodes.ACC_PRIVATE | Opcodes.ACC_FINAL, "original", "L" + SAMPLER + ";", null, null).visitEnd();

      MethodVisitor init = cw.visitMethod(Opcodes.ACC_PUBLIC, "<init>", "([L" + SAMPLER + ";L" + SAMPLER + ";)V", null, null);
      init.visitCode();
      init.visitVarInsn(Opcodes.ALOAD, 0);
      init.visitMethodInsn(Opcodes.INVOKESPECIAL, "java/lang/Object", "<init>", "()V", false);
      init.visitVarInsn(Opcodes.ALOAD, 0);
      init.visitVarInsn(Opcodes.ALOAD, 1);
      init.visitFieldInsn(Opcodes.PUTFIELD, name, "leaves", "[L" + SAMPLER + ";");
      init.visitVarInsn(Opcodes.ALOAD, 0);
      init.visitVarInsn(Opcodes.ALOAD, 2);
      init.visitFieldInsn(Opcodes.PUTFIELD, name, "original", "L" + SAMPLER + ";");
      init.visitInsn(Opcodes.RETURN);
      init.visitMaxs(0, 0);
      init.visitEnd();

      MethodVisitor mv = cw.visitMethod(Opcodes.ACC_PUBLIC, "sampleValue", VALUE_DESC, null, null);
      mv.visitCode();
      this.emit(mv, name, root);
      mv.visitInsn(Opcodes.FRETURN);
      mv.visitMaxs(0, 0);
      mv.visitEnd();

      // W3 sampleVolume fusion, part 1: a root chain of element-wise ops (unary ops, constant-operand ops, clamp) over
      // one child. 26.3 samples the child into the buffer and then runs one loop per op over it; the generated method
      // samples the same child (26.3's own object, so every slice decision and cache below it stays 26.3's) and runs
      // one loop that applies the chain per element, each op the exact loop body of that record's sampleVolume.
      List<DensitySampler> chain = new ArrayList<>();
      DensitySampler base = root;
      while (isVolumeChainOp(base)) {
         chain.add(base);
         base = children(base)[0];
      }
      if (chain.size() >= 2) {
         int baseIdx = this.leaves.size();
         this.leaves.add(base);
         this.volumeChains++;
         VOLUME_FUSED.incrementAndGet();
         MethodVisitor fv = cw.visitMethod(Opcodes.ACC_PUBLIC, "sampleVolume", "(L" + CTX + ";L" + BUFFER + ";L" + VOLUME + ";)V", null, null);
         fv.visitCode();
         fv.visitVarInsn(Opcodes.ALOAD, 0);
         fv.visitFieldInsn(Opcodes.GETFIELD, name, "leaves", "[L" + SAMPLER + ";");
         fv.visitLdcInsn(baseIdx);
         fv.visitInsn(Opcodes.AALOAD);
         fv.visitVarInsn(Opcodes.ALOAD, 1);
         fv.visitVarInsn(Opcodes.ALOAD, 2);
         fv.visitVarInsn(Opcodes.ALOAD, 3);
         fv.visitMethodInsn(Opcodes.INVOKEINTERFACE, SAMPLER, "sampleVolume", "(L" + CTX + ";L" + BUFFER + ";L" + VOLUME + ";)V", true);
         fv.visitVarInsn(Opcodes.ALOAD, 2);
         fv.visitMethodInsn(Opcodes.INVOKESTATIC, CTX, "web263RawValues", "(L" + BUFFER + ";)[F", false);
         fv.visitVarInsn(Opcodes.ASTORE, 4);
         fv.visitVarInsn(Opcodes.ALOAD, 2);
         fv.visitMethodInsn(Opcodes.INVOKEVIRTUAL, BUFFER, "size", "()I", false);
         fv.visitVarInsn(Opcodes.ISTORE, 5);
         fv.visitInsn(Opcodes.ICONST_0);
         fv.visitVarInsn(Opcodes.ISTORE, 6);
         Label loop = new Label(), end = new Label();
         fv.visitLabel(loop);
         fv.visitVarInsn(Opcodes.ILOAD, 6); fv.visitVarInsn(Opcodes.ILOAD, 5); fv.visitJumpInsn(Opcodes.IF_ICMPGE, end);
         fv.visitVarInsn(Opcodes.ALOAD, 4); fv.visitVarInsn(Opcodes.ILOAD, 6); fv.visitInsn(Opcodes.FALOAD); fv.visitVarInsn(Opcodes.FSTORE, 7);
         for (int i = chain.size() - 1; i >= 0; i--) volumeOp(fv, chain.get(i), 7);
         fv.visitVarInsn(Opcodes.ALOAD, 4); fv.visitVarInsn(Opcodes.ILOAD, 6); fv.visitVarInsn(Opcodes.FLOAD, 7); fv.visitInsn(Opcodes.FASTORE);
         fv.visitIincInsn(6, 1);
         fv.visitJumpInsn(Opcodes.GOTO, loop);
         fv.visitLabel(end);
         fv.visitInsn(Opcodes.RETURN);
         fv.visitMaxs(0, 0);
         fv.visitEnd();
         cw.visitEnd();
         return cw.toByteArray();
      }

      // sampleVolume: 26.3's own batched tree
      MethodVisitor vol = cw.visitMethod(Opcodes.ACC_PUBLIC, "sampleVolume", "(L" + CTX + ";L" + BUFFER + ";L" + VOLUME + ";)V", null, null);
      vol.visitCode();
      vol.visitVarInsn(Opcodes.ALOAD, 0);
      vol.visitFieldInsn(Opcodes.GETFIELD, name, "original", "L" + SAMPLER + ";");
      vol.visitVarInsn(Opcodes.ALOAD, 1);
      vol.visitVarInsn(Opcodes.ALOAD, 2);
      vol.visitVarInsn(Opcodes.ALOAD, 3);
      vol.visitMethodInsn(Opcodes.INVOKEINTERFACE, SAMPLER, "sampleVolume", "(L" + CTX + ";L" + BUFFER + ";L" + VOLUME + ";)V", true);
      vol.visitInsn(Opcodes.RETURN);
      vol.visitMaxs(0, 0);
      vol.visitEnd();
      cw.visitEnd();
      return cw.toByteArray();
   }

   private int local() {
      return this.nextLocal++;
   }

   private void leaf(MethodVisitor mv, String owner, DensitySampler s) {
      Integer idx = this.leafIndex.get(s);
      if (idx == null) {
         idx = this.leaves.size();
         this.leaves.add(compileChildren(s, 0)); // fusable subtrees under a leaf record are compiled too
         this.leafIndex.put(s, idx);
         if (BENCH && !benched) benchLeaf(s);
      }
      mv.visitVarInsn(Opcodes.ALOAD, 0);
      mv.visitFieldInsn(Opcodes.GETFIELD, owner, "leaves", "[L" + SAMPLER + ";");
      mv.visitLdcInsn(idx);
      mv.visitInsn(Opcodes.AALOAD);
      mv.visitVarInsn(Opcodes.ALOAD, 1);
      mv.visitVarInsn(Opcodes.ILOAD, this.cx);
      mv.visitVarInsn(Opcodes.ILOAD, this.cy);
      mv.visitVarInsn(Opcodes.ILOAD, this.cz);
      mv.visitMethodInsn(Opcodes.INVOKEINTERFACE, SAMPLER, "sampleValue", VALUE_DESC, true);
   }

   private static void mth(MethodVisitor mv, String name, String desc) {
      mv.visitMethodInsn(Opcodes.INVOKESTATIC, MTH, name, desc, false);
   }

   private static void math(MethodVisitor mv, String name, String desc) {
      mv.visitMethodInsn(Opcodes.INVOKESTATIC, "java/lang/Math", name, desc, false);
   }

   /** Leaves the float value of sampler s at (x, y, z) on the stack, exactly as s.sampleValue would compute it. */
   private void emit(MethodVisitor mv, String owner, DensitySampler s) {
      if (!isFusable(s)) {
         this.leaf(mv, owner, s);
         return;
      }
      this.fused++;
      if (isSelect(s)) {
         this.emitSelect(mv, owner, s);
      } else if (isNamedOp(s)) {
         this.emitNamed(mv, owner, s);
      } else if (s instanceof ConstantFunction.Sampler c) {
         mv.visitLdcInsn(c.value());
      } else if (s instanceof BinaryFunction.AddSampler b) {
         this.emit(mv, owner, b.left()); this.emit(mv, owner, b.right()); mv.visitInsn(Opcodes.FADD);
      } else if (s instanceof BinaryFunction.SubSampler b) {
         this.emit(mv, owner, b.left()); this.emit(mv, owner, b.right()); mv.visitInsn(Opcodes.FSUB);
      } else if (s instanceof BinaryFunction.MulSampler b) {
         this.zeroShortCircuit(mv, owner, b.left(), b.right(), Opcodes.FMUL);
      } else if (s instanceof BinaryFunction.DivSampler b) {
         this.zeroShortCircuit(mv, owner, b.left(), b.right(), Opcodes.FDIV);
      } else if (s instanceof BinaryFunction.MinSampler b) {
         // left <= rightMin ? left : Math.min(left, right)
         int l = this.local();
         Label slow = new Label(), done = new Label();
         this.emit(mv, owner, b.left()); mv.visitVarInsn(Opcodes.FSTORE, l);
         mv.visitVarInsn(Opcodes.FLOAD, l); mv.visitLdcInsn(b.rightMinValue()); mv.visitInsn(Opcodes.FCMPG); mv.visitJumpInsn(Opcodes.IFGT, slow);
         mv.visitVarInsn(Opcodes.FLOAD, l); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(slow);
         mv.visitVarInsn(Opcodes.FLOAD, l); this.emit(mv, owner, b.right()); math(mv, "min", "(FF)F");
         mv.visitLabel(done);
      } else if (s instanceof BinaryFunction.MaxSampler b) {
         // left >= rightMax ? left : Math.max(left, right)
         int l = this.local();
         Label slow = new Label(), done = new Label();
         this.emit(mv, owner, b.left()); mv.visitVarInsn(Opcodes.FSTORE, l);
         mv.visitVarInsn(Opcodes.FLOAD, l); mv.visitLdcInsn(b.rightMaxValue()); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFLT, slow);
         mv.visitVarInsn(Opcodes.FLOAD, l); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(slow);
         mv.visitVarInsn(Opcodes.FLOAD, l); this.emit(mv, owner, b.right()); math(mv, "max", "(FF)F");
         mv.visitLabel(done);
      } else if (s instanceof BinaryFunction.ConstAddSampler b) {
         this.emit(mv, owner, b.left()); mv.visitLdcInsn(b.right()); mv.visitInsn(Opcodes.FADD);
      } else if (s instanceof BinaryFunction.ConstSubSampler b) {
         mv.visitLdcInsn(b.left()); this.emit(mv, owner, b.right()); mv.visitInsn(Opcodes.FSUB);
      } else if (s instanceof BinaryFunction.ConstMulSampler b) {
         this.emit(mv, owner, b.left()); mv.visitLdcInsn(b.right()); mv.visitInsn(Opcodes.FMUL);
      } else if (s instanceof BinaryFunction.ConstDivSampler b) {
         mv.visitLdcInsn(b.left()); this.emit(mv, owner, b.right()); mv.visitInsn(Opcodes.FDIV);
      } else if (s instanceof BinaryFunction.ConstMinSampler b) {
         this.emit(mv, owner, b.left()); mv.visitLdcInsn(b.right()); math(mv, "min", "(FF)F");
      } else if (s instanceof BinaryFunction.ConstMaxSampler b) {
         this.emit(mv, owner, b.left()); mv.visitLdcInsn(b.right()); math(mv, "max", "(FF)F");
      } else if (s instanceof UnaryFunction.AbsSampler u) {
         this.emit(mv, owner, u.input()); math(mv, "abs", "(F)F");
      } else if (s instanceof UnaryFunction.SquareSampler u) {
         this.emit(mv, owner, u.input()); mth(mv, "square", "(F)F");
      } else if (s instanceof UnaryFunction.CubeSampler u) {
         this.emit(mv, owner, u.input()); mth(mv, "cube", "(F)F");
      } else if (s instanceof UnaryFunction.SqrtSampler u) {
         this.emit(mv, owner, u.input()); mth(mv, "sqrt", "(F)F");
      } else if (s instanceof UnaryFunction.LeakyReLUSampler u) {
         // input > 0 ? input : input * negativeFactor
         int v = this.local();
         Label neg = new Label(), done = new Label();
         this.emit(mv, owner, u.input()); mv.visitVarInsn(Opcodes.FSTORE, v);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitInsn(Opcodes.FCONST_0); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFLE, neg);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitJumpInsn(Opcodes.GOTO, done);
         mv.visitLabel(neg);
         mv.visitVarInsn(Opcodes.FLOAD, v); mv.visitLdcInsn(u.negativeFactor()); mv.visitInsn(Opcodes.FMUL);
         mv.visitLabel(done);
      } else if (s instanceof UnaryFunction.ReciprocalSampler u) {
         mv.visitInsn(Opcodes.FCONST_1); this.emit(mv, owner, u.input()); mv.visitInsn(Opcodes.FDIV);
      } else if (s instanceof UnaryFunction.NegateSampler u) {
         this.emit(mv, owner, u.input()); mv.visitInsn(Opcodes.FNEG);
      } else if (s instanceof UnaryFunction.SqueezeSampler u) {
         // c = clamp(input, -1, 1); c / 2 - cube(c) / 24
         int c = this.local();
         this.emit(mv, owner, u.input()); mv.visitLdcInsn(-1.0F); mv.visitInsn(Opcodes.FCONST_1); mth(mv, "clamp", "(FFF)F");
         mv.visitVarInsn(Opcodes.FSTORE, c);
         mv.visitVarInsn(Opcodes.FLOAD, c); mv.visitInsn(Opcodes.FCONST_2); mv.visitInsn(Opcodes.FDIV);
         mv.visitVarInsn(Opcodes.FLOAD, c); mth(mv, "cube", "(F)F"); mv.visitLdcInsn(24.0F); mv.visitInsn(Opcodes.FDIV);
         mv.visitInsn(Opcodes.FSUB);
      } else if (s instanceof UnaryFunction.LogSampler u) {
         this.emit(mv, owner, u.input()); mv.visitInsn(Opcodes.F2D); math(mv, "log", "(D)D"); mv.visitInsn(Opcodes.D2F);
      } else if (s instanceof UnaryFunction.SignSampler u) {
         this.emit(mv, owner, u.input()); math(mv, "signum", "(F)F");
      } else if (s instanceof ClampFunction.Sampler c) {
         this.emit(mv, owner, c.input()); mv.visitLdcInsn(c.min()); mv.visitLdcInsn(c.max()); mth(mv, "clamp", "(FFF)F");
      } else {
         throw new IllegalStateException("unhandled fusable sampler " + s.getClass());
      }
   }

   /** left == 0 ? 0 : left OP right (26.3 MulSampler / DivSampler.sampleValue) */
   private void zeroShortCircuit(MethodVisitor mv, String owner, DensitySampler left, DensitySampler right, int op) {
      int l = this.local();
      Label nonZero = new Label(), done = new Label();
      this.emit(mv, owner, left); mv.visitVarInsn(Opcodes.FSTORE, l);
      mv.visitVarInsn(Opcodes.FLOAD, l); mv.visitInsn(Opcodes.FCONST_0); mv.visitInsn(Opcodes.FCMPL); mv.visitJumpInsn(Opcodes.IFNE, nonZero);
      mv.visitInsn(Opcodes.FCONST_0); mv.visitJumpInsn(Opcodes.GOTO, done);
      mv.visitLabel(nonZero);
      mv.visitVarInsn(Opcodes.FLOAD, l); this.emit(mv, owner, right); mv.visitInsn(op);
      mv.visitLabel(done);
   }
}
