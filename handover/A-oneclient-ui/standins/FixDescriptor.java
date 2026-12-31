import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** Build step: STBTTVertex$Buffer.get(I)Ljava/lang/Object; -> get(I)Lorg/lwjgl/system/Struct; (in place). */
public class FixDescriptor {
    public static void main(String[] a) throws Exception {
        Path p = Path.of(a[0]);
        ClassNode n = new ClassNode();
        new ClassReader(Files.readAllBytes(p)).accept(n, 0);
        int c = 0;
        for (MethodNode m : n.methods)
            if (m.name.equals("get") && m.desc.equals("(I)Ljava/lang/Object;")) { m.desc = "(I)Lorg/lwjgl/system/Struct;"; c++; }
        if (c != 1) throw new IllegalStateException("get(I) not found");
        ClassWriter w = new ClassWriter(0);
        n.accept(w);
        Files.write(p, w.toByteArray());
        System.out.println("descriptor fixed in " + p.getFileName());
    }
}
