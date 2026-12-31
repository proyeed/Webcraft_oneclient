import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;

/** AwtRefs <prefix> <jar>... : lists every member reference (owner.name desc) to classes under prefix (e.g. java/awt/),
 *  in all classes of the jars and their nested jars, with the number of referencing classes and one example class. */
public class AwtRefs {
    static Map<String, Set<String>> refs = new TreeMap<>();
    static String prefix;
    public static void main(String[] a) throws Exception {
        prefix = a[0];
        for (int i = 1; i < a.length; i++) scan(new ZipInputStream(new FileInputStream(a[i])), new File(a[i]).getName());
        for (var e : refs.entrySet()) System.out.println(e.getValue().size() + "\t" + e.getKey() + "\t" + e.getValue().iterator().next());
    }
    static void scan(ZipInputStream z, String where) throws IOException {
        ZipEntry en;
        while ((en = z.getNextEntry()) != null) {
            byte[] b = z.readAllBytes();
            if (en.getName().endsWith(".jar")) scan(new ZipInputStream(new ByteArrayInputStream(b)), en.getName());
            else if (en.getName().endsWith(".class")) {
                try {
                    String cn = en.getName();
                    new ClassReader(b).accept(new ClassVisitor(Opcodes.ASM9) {
                        String self;
                        public void visit(int v, int acc, String name, String sig, String sup, String[] itf) {
                            self = name;
                            if (sup != null && sup.startsWith(prefix)) add(sup + " <extends>", name);
                            if (itf != null) for (String s : itf) if (s.startsWith(prefix)) add(s + " <implements>", name);
                        }
                        public MethodVisitor visitMethod(int acc, String n, String d, String s, String[] ex) {
                            return new MethodVisitor(Opcodes.ASM9) {
                                public void visitMethodInsn(int op, String o, String nm, String ds, boolean itf) { if (o.startsWith(prefix)) add(o + "." + nm + ds, self); }
                                public void visitFieldInsn(int op, String o, String nm, String ds) { if (o.startsWith(prefix)) add(o + "." + nm + " " + ds, self); }
                                public void visitTypeInsn(int op, String t) { if (t.startsWith(prefix)) add(t + " <type op " + op + ">", self); }
                                public void visitLdcInsn(Object v) { if (v instanceof Type t && t.getInternalName().startsWith(prefix)) add(t.getInternalName() + " <class literal>", self); }
                            };
                        }
                    }, ClassReader.SKIP_DEBUG | ClassReader.SKIP_FRAMES);
                } catch (Exception ex) { }
            }
        }
    }
    static void add(String k, String c) { refs.computeIfAbsent(k, x -> new TreeSet<>()).add(c); }
}
