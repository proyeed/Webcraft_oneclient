import java.nio.file.*;
import org.objectweb.asm.ClassWriter;
import org.objectweb.asm.MethodVisitor;
import org.objectweb.asm.Opcodes;

/** Test helper: writes an empty public class (extends RuntimeException when the name ends in Exception) for a class
 *  Webcraft's trimmed engine-classes lack, so BlockState's static init can run on a desktop JVM. Test classpath only.
 *  Usage: StubGen <outDir> <internal/Name>... */
public class StubGen {
    public static void main(String[] a) throws Exception {
        for (int i = 1; i < a.length; i++) {
            String n = a[i], sup = n.endsWith("Exception") ? "java/lang/RuntimeException" : "java/lang/Object";
            ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_MAXS);
            cw.visit(Opcodes.V17, Opcodes.ACC_PUBLIC, n, null, sup, null);
            MethodVisitor mv = cw.visitMethod(Opcodes.ACC_PUBLIC, "<init>", "()V", null, null);
            mv.visitCode(); mv.visitVarInsn(Opcodes.ALOAD, 0); mv.visitMethodInsn(Opcodes.INVOKESPECIAL, sup, "<init>", "()V", false);
            mv.visitInsn(Opcodes.RETURN); mv.visitMaxs(0, 0); mv.visitEnd(); cw.visitEnd();
            Path p = Path.of(a[0], n + ".class"); Files.createDirectories(p.getParent()); Files.write(p, cw.toByteArray());
            System.out.println("stub " + n);
        }
    }
}
