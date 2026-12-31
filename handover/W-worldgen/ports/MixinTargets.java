import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Task W audit tool: for every mixin listed in the given mixin configs of a mod jar (nested jars searched), print its
 * @Mixin targets and whether each target class exists in Webcraft's 26.3 engine classes.
 * Usage: MixinTargets <engine-classes dir> <jar> <config-name-substring>...
 */
public class MixinTargets {
    static Map<String, byte[]> entries = new HashMap<>();
    static void load(InputStream in) throws IOException {
        ZipInputStream z = new ZipInputStream(in);
        for (ZipEntry e; (e = z.getNextEntry()) != null; ) {
            byte[] b = z.readAllBytes();
            if (e.getName().endsWith(".jar")) load(new ByteArrayInputStream(b));
            else entries.put(e.getName(), b);
        }
    }
    public static void main(String[] a) throws Exception {
        Path eng = Path.of(a[0]);
        load(new FileInputStream(a[1]));
        for (String name : new TreeSet<>(entries.keySet())) {
            if (!name.endsWith(".mixins.json")) continue;
            boolean want = false;
            for (int i = 2; i < a.length; i++) want |= name.contains(a[i]);
            if (!want) continue;
            String json = new String(entries.get(name));
            String pkg = json.replaceAll("(?s).*\"package\"\\s*:\\s*\"([^\"]+)\".*", "$1").replace('.', '/');
            List<String> mixins = new ArrayList<>();
            for (String key : new String[]{"mixins", "client", "server"}) {
                int k = json.indexOf("\"" + key + "\"");
                if (k < 0) continue;
                int s = json.indexOf('[', k), t = json.indexOf(']', s);
                for (String m : json.substring(s + 1, t).split(",")) { m = m.trim().replace("\"", ""); if (!m.isEmpty()) mixins.add(m); }
            }
            System.out.println("== " + name + " (" + mixins.size() + ")");
            for (String m : mixins) {
                byte[] b = entries.get(pkg + "/" + m.replace('.', '/') + ".class");
                if (b == null) { System.out.println("   " + m + "  (class missing)"); continue; }
                ClassNode cn = new ClassNode(); new ClassReader(b).accept(cn, ClassReader.SKIP_CODE);
                List<String> targets = new ArrayList<>();
                List<AnnotationNode> anns = new ArrayList<>();
                if (cn.invisibleAnnotations != null) anns.addAll(cn.invisibleAnnotations);
                if (cn.visibleAnnotations != null) anns.addAll(cn.visibleAnnotations);
                boolean pseudo = false;
                for (AnnotationNode an : anns) {
                    if (an.desc.endsWith("/Pseudo;")) pseudo = true;
                    if (!an.desc.equals("Lorg/spongepowered/asm/mixin/Mixin;") || an.values == null) continue;
                    for (int i = 0; i < an.values.size(); i += 2) {
                        Object v = an.values.get(i + 1);
                        if (an.values.get(i).equals("value")) for (Object t : (List<?>) v) targets.add(((Type) t).getInternalName());
                        if (an.values.get(i).equals("targets")) for (Object t : (List<?>) v) targets.add(((String) t).replace('.', '/'));
                    }
                }
                StringBuilder sb = new StringBuilder();
                boolean allOk = true;
                for (String t : targets) {
                    boolean ok = Files.exists(eng.resolve("port").resolve(t + ".class")) || Files.exists(eng.resolve(t + ".class"));
                    if (!ok && !t.startsWith("net/minecraft") && !t.startsWith("com/mojang")) ok = true; // mod or library target
                    allOk &= ok;
                    sb.append(ok ? " " : " MISSING:").append(t);
                }
                System.out.println("   " + (allOk ? "ok      " : "NOTARGET") + (pseudo ? " pseudo" : "") + " " + m + " ->" + sb);
            }
        }
    }
}
