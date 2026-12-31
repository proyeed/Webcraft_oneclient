import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * MissingRefs <engineDir> <classPrefix> <jar>... : static 26.2 -> 26.3 check. For every method/field reference from
 * classes whose name starts with classPrefix to net/minecraft/* or com/mojang/*, report it when Webcraft's engine
 * classes (extracted under engineDir) do not have that member in the owner or its supertypes.
 */
public class MissingRefs {
    static Path eng;
    static Map<String, ClassNode> cache = new HashMap<>();
    static ClassNode load(String n) {
        if (cache.containsKey(n)) return cache.get(n);
        ClassNode c = null;
        Path p = eng.resolve(n + ".class");
        if (Files.exists(p)) {
            try { c = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(c, ClassReader.SKIP_CODE); } catch (IOException e) { c = null; }
        }
        cache.put(n, c);
        return c;
    }
    static boolean has(String owner, String name, String desc, boolean field, int depth) {
        if (depth > 30) return false;
        ClassNode c = load(owner);
        if (c == null) return owner.startsWith("java/");
        if (field) { for (FieldNode f : c.fields) if (f.name.equals(name) && f.desc.equals(desc)) return true; }
        else for (MethodNode m : c.methods) if (m.name.equals(name) && m.desc.equals(desc)) return true;
        if (c.superName != null && !c.superName.startsWith("java/") && has(c.superName, name, desc, field, depth + 1)) return true;
        if (c.interfaces != null) for (String i : c.interfaces) if (has(i, name, desc, field, depth + 1)) return true;
        if (c.superName != null && c.superName.startsWith("java/")) {
            try {
                Class<?> k = Class.forName(c.superName.replace('/', '.'));
                for (; k != null; k = k.getSuperclass()) {
                    if (field) { for (var f : k.getDeclaredFields()) if (f.getName().equals(name)) return true; }
                    else for (var m : k.getDeclaredMethods()) if (m.getName().equals(name) && Type.getMethodDescriptor(m).equals(desc)) return true;
                }
            } catch (Throwable t) { return true; }
        }
        return false;
    }
    static Map<String, Set<String>> missing = new TreeMap<>();
    static String prefix;
    public static void main(String[] a) throws Exception {
        eng = Path.of(a[0]); prefix = a[1];
        for (int i = 2; i < a.length; i++) scan(new ZipInputStream(new FileInputStream(a[i])));
        for (var e : missing.entrySet()) System.out.println(e.getKey() + "\t<- " + String.join(", ", e.getValue()));
        System.out.println("missing refs: " + missing.size());
    }
    static void scan(ZipInputStream z) throws IOException {
        ZipEntry en;
        while ((en = z.getNextEntry()) != null) {
            byte[] b = z.readAllBytes();
            if (en.getName().endsWith(".jar")) { scan(new ZipInputStream(new ByteArrayInputStream(b))); continue; }
            if (!en.getName().endsWith(".class") || !en.getName().startsWith(prefix)) continue;
            ClassNode c = new ClassNode();
            try { new ClassReader(b).accept(c, ClassReader.SKIP_DEBUG | ClassReader.SKIP_FRAMES); } catch (Exception ex) { continue; }
            boolean mixin = c.invisibleAnnotations != null && c.invisibleAnnotations.stream().anyMatch(x -> x.desc.contains("spongepowered/asm/mixin/Mixin"));
            if (mixin) continue; // shadow members are checked by the mixin loader itself
            for (MethodNode m : c.methods) for (AbstractInsnNode insn : m.instructions) {
                String owner = null, name = null, desc = null; boolean field = false;
                if (insn instanceof MethodInsnNode mi) { owner = mi.owner; name = mi.name; desc = mi.desc; }
                else if (insn instanceof FieldInsnNode fi) { owner = fi.owner; name = fi.name; desc = fi.desc; field = true; }
                if (owner == null || !(owner.startsWith("net/minecraft/") || owner.startsWith("com/mojang/"))) continue;
                if (owner.startsWith("[")) continue;
                if (!has(owner, name, desc, field, 0)) {
                    String k = (load(owner) == null ? "CLASS? " : "") + owner + (field ? "." : "::") + name + " " + desc;
                    missing.computeIfAbsent(k, x -> new TreeSet<>()).add(c.name.substring(c.name.lastIndexOf('/') + 1));
                }
            }
        }
    }
}
