import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.tree.analysis.*;
import org.objectweb.asm.util.CheckClassAdapter;

/** P1: Polydium MixinQuadParticleBatchWrite.polydium$reuseRotatedCorner: add 26.3 QuadParticleRenderState.renderVertex
 *  (vanilla's own per-corner Vector3f.rotate call) to the injector's method list, next to Sodium's sodium$emitVertices.
 *  Only the annotation's method array changes; the code is copied as is (ClassWriter(0), no frame recompute).
 *  usage: P1Port <in.class> <out.class> */
public class P1Port {
    static final String RV = "renderVertex(Lcom/mojang/blaze3d/vertex/VertexConsumer;Lorg/joml/Quaternionf;FFFFFFFFII)V";
    static String text(MethodNode m) {
        org.objectweb.asm.util.Textifier t = new org.objectweb.asm.util.Textifier();
        org.objectweb.asm.util.TraceMethodVisitor v = new org.objectweb.asm.util.TraceMethodVisitor(t);
        m.instructions.accept(v); java.io.StringWriter w = new java.io.StringWriter(); t.print(new java.io.PrintWriter(w));
        return m.name + m.desc + m.access + w;
    }
    public static void main(String[] a) throws Exception {
        byte[] in = Files.readAllBytes(Paths.get(a[0]));
        ClassNode cn = new ClassNode(); new ClassReader(in).accept(cn, 0);
        int changed = 0;
        for (MethodNode m : cn.methods) {
            if (!m.name.equals("polydium$reuseRotatedCorner")) continue;
            for (AnnotationNode an : m.visibleAnnotations == null ? List.<AnnotationNode>of() : m.visibleAnnotations) {
                if (!an.desc.equals("Lcom/llamalad7/mixinextras/injector/wrapoperation/WrapOperation;")) continue;
                for (int i = 0; i < an.values.size(); i += 2) if (an.values.get(i).equals("method")) {
                    @SuppressWarnings("unchecked") List<Object> ms = new ArrayList<>((List<Object>) an.values.get(i + 1));
                    System.out.println("before method=" + ms);
                    if (!ms.contains(RV)) ms.add(RV);
                    an.values.set(i + 1, ms); changed++;
                    System.out.println("after  method=" + ms);
                }
            }
        }
        if (changed != 1) throw new IllegalStateException("expected 1 change, got " + changed);
        ClassWriter cw = new ClassWriter(0); cn.accept(cw);
        byte[] out = cw.toByteArray();
        // ASM verify: structure + per-method bytecode analysis (types resolved loosely, as the classes are not on the path)
        ClassNode vn = new ClassNode(); new ClassReader(out).accept(vn, 0);
        int ok = 0;
        for (MethodNode m : vn.methods) { if (m.instructions.size() == 0) continue; new Analyzer<>(new BasicVerifier()).analyze(vn.name, m); ok++; }
        // SimpleVerifier (real type checks, needs the classes on the path) on the injector the port retargets
        for (MethodNode m : vn.methods) if (m.name.equals("polydium$reuseRotatedCorner"))
            new Analyzer<>(new SimpleVerifier()).analyze(vn.name, m);
        // every method's bytecode is the same as in the jar (only the annotation changed)
        ClassNode on = new ClassNode(); new ClassReader(in).accept(on, 0);
        int same = 0;
        for (int i = 0; i < on.methods.size(); i++) if (text(on.methods.get(i)).equals(text(vn.methods.get(i)))) same++;
        System.out.println("ASM BasicVerifier: " + ok + " methods with code analysed, no errors; SimpleVerifier polydium$reuseRotatedCorner: no errors");
        System.out.println("bytecode identical to the jar: " + same + "/" + on.methods.size() + " methods; fields " + on.fields.size() + "/" + vn.fields.size());
        Files.write(Paths.get(a[1]), out);
        System.out.println("wrote " + a[1] + " " + out.length + " bytes (in " + in.length + ")");
    }
}
