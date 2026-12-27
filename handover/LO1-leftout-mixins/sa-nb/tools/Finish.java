import java.io.*;
import java.net.*;
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import org.objectweb.asm.util.CheckClassAdapter;

/** sa-nb: drop the compile-stub InnerClasses entry for DecoratedPotRenderer$SideSprite (26.3's engine class lists none),
 *  then verify each class with ASM's SimpleVerifier against eng90 + the NBTac jar.
 *  usage: java -cp asm;asm-tree;asm-analysis;asm-util;. Finish <in dir> <out dir> <classpath dirs/jars ;-separated> <class>... */
public class Finish {
    public static void main(String[] a) throws Exception {
        Path in = Paths.get(a[0]), out = Paths.get(a[1]);
        List<URL> urls = new ArrayList<>(); for (String p : a[2].split(";")) urls.add(Paths.get(p).toUri().toURL());
        for (int i = 3; i < a.length; i++) {
            byte[] b = Files.readAllBytes(in.resolve(a[i] + ".class"));
            ClassNode n = new ClassNode(); new ClassReader(b).accept(n, 0);
            n.innerClasses.removeIf(ic -> ic.name.equals("net/minecraft/client/renderer/blockentity/DecoratedPotRenderer$SideSprite"));
            ClassWriter w = new ClassWriter(0); n.accept(w); byte[] o = w.toByteArray();
            Path op = out.resolve(a[i] + ".class"); Files.createDirectories(op.getParent()); Files.write(op, o);
            List<URL> u2 = new ArrayList<>(); u2.add(out.toUri().toURL()); u2.addAll(urls);
            ClassLoader cl = new URLClassLoader(u2.toArray(new URL[0]), null);
            StringWriter sw = new StringWriter();
            CheckClassAdapter.verify(new ClassReader(o), cl, false, new PrintWriter(sw));
            System.out.println(a[i] + " " + o.length + " bytes, verify: " + (sw.toString().isEmpty() ? "OK" : sw));
        }
    }
}
