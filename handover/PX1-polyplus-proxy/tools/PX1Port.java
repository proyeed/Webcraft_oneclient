import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;

/**
 * PX1Port <polyplus.jar> <NET1Http.class> <PX1Ws.class> <out dir>
 * PolyPlus's Ktor CIOEngine with:
 *  - every static net1$ method of NET1's NET1Http (unchanged, owner renamed), as NET1's port has them;
 *  - every static px1$ method of PX1Ws (owner renamed);
 *  - execute(HttpRequestData, Continuation) delegating to px1$execute (which calls net1$execute for plain HTTP);
 *  - java/lang/Runnable added to its interfaces, with run() calling px1$pump() (the WebSocket byte pump thread).
 * Everything else in CIOEngine is byte-for-byte the jar's. Supersedes NET1's port for the same original class.
 */
public class PX1Port {
    static final String ENGINE = "org/polyfrost/polyplus/libs/ktor/client/engine/cio/CIOEngine";
    static final String EXEC_DESC = "(Lorg/polyfrost/polyplus/libs/ktor/client/request/HttpRequestData;Lkotlin/coroutines/Continuation;)Ljava/lang/Object;";
    static final String HOOK_DESC = "(Lorg/polyfrost/polyplus/libs/ktor/client/engine/HttpClientEngine;Lorg/polyfrost/polyplus/libs/ktor/client/request/HttpRequestData;Lkotlin/coroutines/Continuation;)Ljava/lang/Object;";

    static int copy(ClassNode eng, byte[] helperBytes, String prefix) {
        Map<String, String> map = new HashMap<>();
        map.put("webcraft/compat/NET1Http", ENGINE);
        map.put("webcraft/compat/PX1Ws", ENGINE);
        ClassNode helper = new ClassNode();
        new ClassReader(helperBytes).accept(new ClassRemapper(helper, new SimpleRemapper(map)), 0);
        int n = 0;
        for (MethodNode m : helper.methods) {
            if ((m.access & Opcodes.ACC_STATIC) == 0 || !m.name.startsWith(prefix)) continue;
            for (MethodNode x : eng.methods) if (x.name.equals(m.name) && x.desc.equals(m.desc)) throw new IllegalStateException("clash " + m.name);
            m.access = (m.access & ~(Opcodes.ACC_PUBLIC | Opcodes.ACC_PROTECTED)) | Opcodes.ACC_PRIVATE | Opcodes.ACC_STATIC;
            eng.methods.add(m); n++;
        }
        for (FieldNode f : helper.fields)
            if ((f.access & Opcodes.ACC_STATIC) != 0 && f.value == null) throw new IllegalStateException("non-constant static field " + f.name);
        return n;
    }

    public static void main(String[] a) throws Exception {
        byte[] orig;
        try (ZipFile z = new ZipFile(a[0])) { try (InputStream in = z.getInputStream(z.getEntry(ENGINE + ".class"))) { orig = in.readAllBytes(); } }
        ClassNode eng = new ClassNode();
        new ClassReader(orig).accept(eng, 0);
        for (MethodNode m : eng.methods) if (m.name.equals("run") && m.desc.equals("()V")) throw new IllegalStateException("CIOEngine already has run()");
        if (eng.interfaces.contains("java/lang/Runnable")) throw new IllegalStateException("already Runnable");
        int n1 = copy(eng, Files.readAllBytes(Paths.get(a[1])), "net1$");
        int n2 = copy(eng, Files.readAllBytes(Paths.get(a[2])), "px1$");

        MethodNode exec = null;
        for (MethodNode m : eng.methods) if (m.name.equals("execute") && m.desc.equals(EXEC_DESC)) exec = m;
        if (exec == null) throw new IllegalStateException("CIOEngine.execute not found");
        int oldInsns = exec.instructions.size();
        exec.instructions.clear(); exec.tryCatchBlocks.clear();
        if (exec.localVariables != null) exec.localVariables.clear();
        exec.visibleLocalVariableAnnotations = null; exec.invisibleLocalVariableAnnotations = null;
        exec.instructions.add(new VarInsnNode(Opcodes.ALOAD, 0));
        exec.instructions.add(new VarInsnNode(Opcodes.ALOAD, 1));
        exec.instructions.add(new VarInsnNode(Opcodes.ALOAD, 2));
        exec.instructions.add(new MethodInsnNode(Opcodes.INVOKESTATIC, ENGINE, "px1$execute", HOOK_DESC, false));
        exec.instructions.add(new InsnNode(Opcodes.ARETURN));

        eng.interfaces.add("java/lang/Runnable");
        MethodNode run = new MethodNode(Opcodes.ACC_PUBLIC, "run", "()V", null, null);
        run.instructions.add(new MethodInsnNode(Opcodes.INVOKESTATIC, ENGINE, "px1$pump", "()V", false));
        run.instructions.add(new InsnNode(Opcodes.RETURN));
        eng.methods.add(run);

        ClassWriter cw = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        eng.accept(cw);
        byte[] out = cw.toByteArray();
        ClassNode chk = new ClassNode();
        new ClassReader(out).accept(chk, 0);
        int verified = 0;
        for (MethodNode m : chk.methods) {
            if ((m.access & (Opcodes.ACC_ABSTRACT | Opcodes.ACC_NATIVE)) != 0) continue;
            new Analyzer<>(new BasicVerifier()).analyze(chk.name, m); verified++;
            if (m.name.startsWith("net1$") || m.name.startsWith("px1$"))
                for (AbstractInsnNode n : m.instructions) if (n instanceof InvokeDynamicInsnNode) throw new IllegalStateException("indy in " + m.name);
        }
        Path p = Paths.get(a[3], ENGINE + ".class");
        Files.createDirectories(p.getParent());
        Files.write(p, out);
        System.out.println("CIOEngine: execute " + oldInsns + " insns -> 5 (px1$execute); copied " + n1 + " net1$ + " + n2 + " px1$ methods; Runnable + run(); BasicVerifier ok on "
                + verified + " methods; " + orig.length + " -> " + out.length + " bytes; " + p);
    }
}
