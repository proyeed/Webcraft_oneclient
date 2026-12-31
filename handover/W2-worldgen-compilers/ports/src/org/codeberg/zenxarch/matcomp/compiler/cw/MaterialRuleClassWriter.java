package org.codeberg.zenxarch.matcomp.compiler.cw;

// W2 port (26.2 -> 26.3) of zmatcomp's MaterialRuleClassWriter: writes one class per hot program shape whose
// tryApply(x, y, z) is the program as straight-line bytecode (each condition a test + jump, each block result a
// return, each leaf rule a call + null check), so evaluating a column step is one call instead of one interface call
// per rule-tree node. Targets 26.3 RuleEvaluator / ConditionEvaluator / MaterialRuleContext (26.2: SurfaceRules$*).
// The class is defined as a hidden class next to compiler.ir.FlattenedMaterialRule (zmatcomp 26.2 used its own
// class loader); its fields are the per-chunk evaluator / constant arrays and the rule context.
import java.util.concurrent.atomic.AtomicInteger;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.Label;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

public final class MaterialRuleClassWriter {
   private static final String PKG = "org/codeberg/zenxarch/matcomp/compiler/ir/";
   private static final String RULE = "net/minecraft/world/level/levelgen/material/rule/RuleEvaluator";
   private static final String COND = "net/minecraft/world/level/levelgen/material/condition/ConditionEvaluator";
   private static final String CTX = "net/minecraft/world/level/levelgen/material/MaterialRuleContext";
   private static final String STATE = "net/minecraft/world/level/block/state/BlockState";
   private static final String HOLDER = "net/minecraft/core/Holder";
   private static final String HOLDER_SET = "net/minecraft/core/HolderSet";
   private static final AtomicInteger COUNTER = new AtomicInteger();

   private MaterialRuleClassWriter() {
   }

   public static byte[] compile(int[] program) {
      String name = PKG + "FlattenedBlockStateRule$" + COUNTER.incrementAndGet();
      ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_FRAMES | ClassWriter.COMPUTE_MAXS);
      cw.visit(Opcodes.V25, Opcodes.ACC_PUBLIC | Opcodes.ACC_FINAL | Opcodes.ACC_SUPER, name, null, "java/lang/Object", new String[]{RULE});
      cw.visitField(Opcodes.ACC_PRIVATE | Opcodes.ACC_FINAL, "c", "[L" + COND + ";", null, null).visitEnd();
      cw.visitField(Opcodes.ACC_PRIVATE | Opcodes.ACC_FINAL, "r", "[L" + RULE + ";", null, null).visitEnd();
      cw.visitField(Opcodes.ACC_PRIVATE | Opcodes.ACC_FINAL, "k", "[Ljava/lang/Object;", null, null).visitEnd();
      cw.visitField(Opcodes.ACC_PRIVATE | Opcodes.ACC_FINAL, "x", "L" + CTX + ";", null, null).visitEnd();

      MethodVisitor init = cw.visitMethod(Opcodes.ACC_PUBLIC, "<init>", "([L" + COND + ";[L" + RULE + ";[Ljava/lang/Object;L" + CTX + ";)V", null, null);
      init.visitCode();
      init.visitVarInsn(Opcodes.ALOAD, 0);
      init.visitMethodInsn(Opcodes.INVOKESPECIAL, "java/lang/Object", "<init>", "()V", false);
      putField(init, name, 1, "c", "[L" + COND + ";");
      putField(init, name, 2, "r", "[L" + RULE + ";");
      putField(init, name, 3, "k", "[Ljava/lang/Object;");
      putField(init, name, 4, "x", "L" + CTX + ";");
      init.visitInsn(Opcodes.RETURN);
      init.visitMaxs(0, 0);
      init.visitEnd();

      MethodVisitor mv = cw.visitMethod(Opcodes.ACC_PUBLIC, "tryApply", "(III)L" + STATE + ";", null, null);
      mv.visitCode();
      Label[] at = new Label[program.length + 1];
      for (int i = 0; i < at.length; i++) at[i] = new Label();
      int pc = 0;
      while (pc < program.length) {
         mv.visitLabel(at[pc]);
         int op = program[pc];
         int idx = program[pc + 1];
         switch (op) {
            case 0: { // MATERIAL_RULE: s = r[idx].tryApply(x, y, z); if (s != null) return s;
               Label next = at[pc + 2];
               loadElement(mv, name, "r", "[L" + RULE + ";", idx);
               mv.visitVarInsn(Opcodes.ILOAD, 1);
               mv.visitVarInsn(Opcodes.ILOAD, 2);
               mv.visitVarInsn(Opcodes.ILOAD, 3);
               mv.visitMethodInsn(Opcodes.INVOKEINTERFACE, RULE, "tryApply", "(III)L" + STATE + ";", true);
               mv.visitVarInsn(Opcodes.ASTORE, 4);
               mv.visitVarInsn(Opcodes.ALOAD, 4);
               mv.visitJumpInsn(Opcodes.IFNULL, next);
               mv.visitVarInsn(Opcodes.ALOAD, 4);
               mv.visitInsn(Opcodes.ARETURN);
               pc += 2;
               break;
            }
            case 1: // STATE_RULE: return (BlockState)k[idx];
               loadElement(mv, name, "k", "[Ljava/lang/Object;", idx);
               mv.visitTypeInsn(Opcodes.CHECKCAST, STATE);
               mv.visitInsn(Opcodes.ARETURN);
               pc += 2;
               break;
            case 3: // CONDITION
            case 6: // NOT_CONDITION
               loadElement(mv, name, "c", "[L" + COND + ";", idx);
               mv.visitMethodInsn(Opcodes.INVOKEINTERFACE, COND, "test", "()Z", true);
               mv.visitJumpInsn(op == 3 ? Opcodes.IFEQ : Opcodes.IFNE, at[program[pc + 2]]);
               pc += 3;
               break;
            case 4: // BIOME_CONDITION
            case 7: // NOT_BIOME_CONDITION
               loadElement(mv, name, "k", "[Ljava/lang/Object;", idx);
               mv.visitTypeInsn(Opcodes.CHECKCAST, HOLDER_SET);
               loadBiome(mv, name);
               mv.visitMethodInsn(Opcodes.INVOKEINTERFACE, HOLDER_SET, "contains", "(L" + HOLDER + ";)Z", true);
               mv.visitJumpInsn(op == 4 ? Opcodes.IFEQ : Opcodes.IFNE, at[program[pc + 2]]);
               pc += 3;
               break;
            case 5: // SINGLE_BIOME_CONDITION
            case 8: // NOT_SINGLE_BIOME_CONDITION
               loadBiome(mv, name);
               loadElement(mv, name, "k", "[Ljava/lang/Object;", idx);
               mv.visitJumpInsn(op == 5 ? Opcodes.IF_ACMPNE : Opcodes.IF_ACMPEQ, at[program[pc + 2]]);
               pc += 3;
               break;
            default:
               throw new IllegalStateException("Bad material rule opcode " + op + " at " + pc);
         }
      }
      mv.visitLabel(at[program.length]);
      mv.visitInsn(Opcodes.ACONST_NULL);
      mv.visitInsn(Opcodes.ARETURN);
      mv.visitMaxs(0, 0);
      mv.visitEnd();
      cw.visitEnd();
      return cw.toByteArray();
   }

   private static void putField(MethodVisitor mv, String owner, int local, String field, String desc) {
      mv.visitVarInsn(Opcodes.ALOAD, 0);
      mv.visitVarInsn(Opcodes.ALOAD, local);
      mv.visitFieldInsn(Opcodes.PUTFIELD, owner, field, desc);
   }

   private static void loadElement(MethodVisitor mv, String owner, String field, String desc, int index) {
      mv.visitVarInsn(Opcodes.ALOAD, 0);
      mv.visitFieldInsn(Opcodes.GETFIELD, owner, field, desc);
      mv.visitLdcInsn(index);
      mv.visitInsn(Opcodes.AALOAD);
   }

   private static void loadBiome(MethodVisitor mv, String owner) {
      mv.visitVarInsn(Opcodes.ALOAD, 0);
      mv.visitFieldInsn(Opcodes.GETFIELD, owner, "x", "L" + CTX + ";");
      mv.visitMethodInsn(Opcodes.INVOKEVIRTUAL, CTX, "getBiome", "()L" + HOLDER + ";", false);
   }
}
