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
// is past the right side's range). Samplers it does not fuse (noise, caches, interpolation, splines, the beardifier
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

   private final List<DensitySampler> leaves = new ArrayList<>();
   private final Map<DensitySampler, Integer> leafIndex = new IdentityHashMap<>();
   private int fused;
   private int nextLocal = 5; // 0 this, 1 context, 2 x, 3 y, 4 z

   private BytecodeGen() {
   }

   /** The C2ME-compiled sampler for 26.3's compiled sampler tree, or the tree itself when nothing would be fused. */
   public static DensitySampler compile(DensitySampler original) {
      if (original == null) {
         return null;
      }
      if (!isFusable(original)) {
         // W2 (browser run d6: no tree was compiled): 26.3's tree roots are mostly non-fused samplers (interpolation,
         // caches, splines, range choice) with arithmetic subtrees below. Those records are rebuilt with their
         // fusable sampler children compiled; nothing else in the record changes. CachingDensitySampler is kept as is
         // (its input is compiled by the prepareCache hook and its identity is the cache slot).
         return compileChildren(original, 0);
      }
      if (countFusable(original) < 2) {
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
            LOGGER.info("Compiled {} density function trees (last: {} ops fused, {} leaves)", n, gen.fused, gen.leaves.size());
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
               DensitySampler nc = isFusable(child) ? compile(child) : compileChildren(child, depth + 1);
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

   static boolean isFusable(DensitySampler s) {
      return s instanceof BinaryFunction.AddSampler || s instanceof BinaryFunction.SubSampler || s instanceof BinaryFunction.MulSampler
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
      return new DensitySampler[0];
   }

   private static int countFusable(DensitySampler s) {
      if (!isFusable(s)) return 0;
      int n = 1;
      for (DensitySampler c : children(s)) n += countFusable(c);
      return n;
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
      }
      mv.visitVarInsn(Opcodes.ALOAD, 0);
      mv.visitFieldInsn(Opcodes.GETFIELD, owner, "leaves", "[L" + SAMPLER + ";");
      mv.visitLdcInsn(idx);
      mv.visitInsn(Opcodes.AALOAD);
      mv.visitVarInsn(Opcodes.ALOAD, 1);
      mv.visitVarInsn(Opcodes.ILOAD, 2);
      mv.visitVarInsn(Opcodes.ILOAD, 3);
      mv.visitVarInsn(Opcodes.ILOAD, 4);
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
      if (s instanceof ConstantFunction.Sampler c) {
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
