import java.nio.file.*;
import java.util.*;
import java.util.stream.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** SdlCalls ENGINE_DIR PREFIX : list every call site (caller class.method -> owner.name desc) whose owner starts with
 *  PREFIX (e.g. org/lwjgl/sdl/ or org/lwjgl/glfw/), in classes under ENGINE_DIR (port\ copies win). */
public class SdlCalls {
    public static void main(String[] a) throws Exception {
        Path root = Paths.get(a[0]); String pre = a[1];
        Map<String, Path> cls = new TreeMap<>();
        try (Stream<Path> s = Files.walk(root)) {
            for (Path p : (Iterable<Path>) s.filter(x -> x.toString().endsWith(".class"))::iterator) {
                String rel = root.relativize(p).toString().replace('\\', '/');
                boolean port = rel.startsWith("port/");
                String key = port ? rel.substring(5) : rel;
                if (port || !cls.containsKey(key)) cls.put(key, p);
            }
        }
        for (Map.Entry<String, Path> e : cls.entrySet()) {
            if (e.getKey().startsWith("org/lwjgl/")) continue;
            ClassNode c = new ClassNode();
            new ClassReader(Files.readAllBytes(e.getValue())).accept(c, ClassReader.SKIP_FRAMES);
            for (MethodNode m : c.methods) for (AbstractInsnNode i : m.instructions) {
                if (i instanceof MethodInsnNode mi && mi.owner.startsWith(pre))
                    System.out.println(c.name + "." + m.name + m.desc + " -> " + mi.owner + "." + mi.name + mi.desc
                        + (e.getValue().toString().contains("\\port\\") ? " [port]" : ""));
            }
        }
    }
}
