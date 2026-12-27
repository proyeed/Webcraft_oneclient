import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;

/**
 * NET1Port <polyplus.jar> <NET1Http.class> <out dir>
 * Writes out/<CIOEngine path>.class: PolyPlus's Ktor CIOEngine with execute(HttpRequestData, Continuation)
 * delegating to net1$execute(this, data, continuation), and every static method of NET1Http copied in
 * (owner renamed to CIOEngine). Everything else in CIOEngine is byte-for-byte the jar's.
 */
public class NET1Port {
    static final String ENGINE = "org/polyfrost/polyplus/libs/ktor/client/engine/cio/CIOEngine";
    static final String HELPER = "webcraft/compat/NET1Http";
    static final String EXEC_DESC = "(Lorg/polyfrost/polyplus/libs/ktor/client/request/HttpRequestData;Lkotlin/coroutines/Continuation;)Ljava/lang/Object;";
    static final String NET1_DESC = "(Lorg/polyfrost/polyplus/libs/ktor/client/engine/HttpClientEngine;Lorg/polyfrost/polyplus/libs/ktor/client/request/HttpRequestData;Lkotlin/coroutines/Continuation;)Ljava/lang/Object;";

    public static void main(String[] a) throws Exception {
        byte[] orig;
        try (ZipFile z = new ZipFile(a[0])) {
            ZipEntry e = z.getEntry(ENGINE + ".class");
            try (InputStream in = z.getInputStream(e)) { orig = in.readAllBytes(); }
        }
        ClassNode eng = new ClassNode();
        new ClassReader(orig).accept(eng, 0);

        ClassNode helper = new ClassNode();
        new ClassReader(Files.readAllBytes(Paths.get(a[1]))).accept(new ClassRemapper(helper,
                new SimpleRemapper(Collections.singletonMap(HELPER, ENGINE))), 0);

        int copied = 0;
        for (MethodNode m : helper.methods) {
            if ((m.access & Opcodes.ACC_STATIC) == 0 || !m.name.startsWith("net1$")) continue;
            for (MethodNode x : eng.methods) if (x.name.equals(m.name)) throw new IllegalStateException("clash " + m.name);
            m.access = (m.access & ~(Opcodes.ACC_PUBLIC | Opcodes.ACC_PROTECTED)) | Opcodes.ACC_PRIVATE | Opcodes.ACC_STATIC;
            eng.methods.add(m);
            copied++;
        }
        for (FieldNode f : helper.fields) {
            if ((f.access & Opcodes.ACC_STATIC) != 0 && f.value == null) throw new IllegalStateException("non-constant static field " + f.name);
        }

        MethodNode exec = null;
        for (MethodNode m : eng.methods) if (m.name.equals("execute") && m.desc.equals(EXEC_DESC)) exec = m;
        if (exec == null) throw new IllegalStateException("CIOEngine.execute not found");
        int oldInsns = exec.instructions.size();
        exec.instructions.clear();
        exec.tryCatchBlocks.clear();
        if (exec.localVariables != null) exec.localVariables.clear();
        exec.visibleLocalVariableAnnotations = null;
        exec.invisibleLocalVariableAnnotations = null;
        InsnList il = exec.instructions;
        il.add(new VarInsnNode(Opcodes.ALOAD, 0));
        il.add(new VarInsnNode(Opcodes.ALOAD, 1));
        il.add(new VarInsnNode(Opcodes.ALOAD, 2));
        il.add(new MethodInsnNode(Opcodes.INVOKESTATIC, ENGINE, "net1$execute", NET1_DESC, false));
        il.add(new InsnNode(Opcodes.ARETURN));

        ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        eng.accept(cw);
        byte[] out = cw.toByteArray();

        // verify every method of the result
        ClassNode chk = new ClassNode();
        new ClassReader(out).accept(chk, 0);
        int verified = 0;
        for (MethodNode m : chk.methods) {
            if ((m.access & (Opcodes.ACC_ABSTRACT | Opcodes.ACC_NATIVE)) != 0) continue;
            new Analyzer<>(new BasicVerifier()).analyze(chk.name, m);
            verified++;
        }
        for (MethodNode m : chk.methods)
            for (AbstractInsnNode n : m.instructions)
                if (n instanceof InvokeDynamicInsnNode && m.name.startsWith("net1$")) throw new IllegalStateException("indy in " + m.name);

        Path p = Paths.get(a[2], ENGINE + ".class");
        Files.createDirectories(p.getParent());
        Files.write(p, out);
        System.out.println("CIOEngine: execute " + oldInsns + " insns -> 5; copied " + copied + " net1$ methods; BasicVerifier ok on "
                + verified + " methods; " + orig.length + " -> " + out.length + " bytes; " + p);
    }
}
