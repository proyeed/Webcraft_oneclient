import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** LO1 sa-rf: per-injector match counts of a mixin class against Webcraft's port Minecraft (and Mojang 26.3), using
 *  FitCheck's own matcher (FitCheck.count / select / rl). Also says whether each match sits inside a catch handler
 *  (Webcraft's renderFrame error path) or on the normal path.
 *  usage: java -cp asm;asm-tree;fc;. RfCount <engine dir> <vanilla 26.3 jar> <relocations.json> <mixin.class>... */
public class RfCount {
    public static void main(String[] a) throws Exception {
        FitCheck.engine = Paths.get(a[0]); FitCheck.vanilla = new ZipFile(a[1]);
        Matcher rm = Pattern.compile("\"([^\"]+)\"\\s*:\\s*\"([^\"]+)\"").matcher(Files.readString(Paths.get(a[2])));
        while (rm.find()) FitCheck.reloc.put(rm.group(1), rm.group(2));
        for (int k = 3; k < a.length; k++) {
            ClassNode mx = FitCheck.read(Files.readAllBytes(Paths.get(a[k])));
            System.out.println("== " + mx.name + "  (" + a[k] + ")");
            ClassNode port = FitCheck.port("net/minecraft/client/Minecraft"), moj = FitCheck.mojang("net/minecraft/client/Minecraft");
            for (MethodNode m : mx.methods) for (AnnotationNode an : FitCheck.anns(m.visibleAnnotations, m.invisibleAnnotations)) {
                String simple = an.desc.substring(an.desc.lastIndexOf('/') + 1, an.desc.length() - 1);
                if (!FitCheck.INJ.contains(simple)) continue;
                for (Object so : FitCheck.list(an, "method")) for (Object ao : FitCheck.list(an, "at")) {
                    AnnotationNode at = (AnnotationNode) ao;
                    String where = FitCheck.val(at, "value") + (FitCheck.val(at, "target") != null ? " " + FitCheck.rl((String) FitCheck.val(at, "target")) : "")
                            + (FitCheck.val(at, "args") != null ? " " + FitCheck.list(at, "args") : "");
                    System.out.println("  @" + simple + " " + m.name + " method=" + so + " at=" + where);
                    for (String[] side : new String[][]{{"webcraft-port", "P"}, {"mojang-26.3", "M"}}) {
                        ClassNode c = side[1].equals("P") ? port : moj;
                        List<MethodNode> ms = FitCheck.select(c, (String) so);
                        if (ms.isEmpty()) { System.out.println("     " + side[0] + ": no method " + so); continue; }
                        for (MethodNode tm : ms) {
                            int n = FitCheck.count(tm, at);
                            System.out.println("     " + side[0] + ": " + tm.name + tm.desc + " matches=" + n + (side[1].equals("P") ? handlerInfo(tm, at) : ""));
                        }
                    }
                }
            }
        }
    }

    /** for INVOKE/FIELD/CONSTANT matches: list the bytecode offsets and whether each is inside a catch handler region */
    static String handlerInfo(MethodNode tm, AnnotationNode at) {
        String v = (String) FitCheck.val(at, "value"); if (v == null || v.equals("HEAD")) return "";
        Set<AbstractInsnNode> inHandler = new HashSet<>();
        for (TryCatchBlockNode tc : tm.tryCatchBlocks) {
            // handler code: from the handler label up to the next return/athrow/goto
            for (AbstractInsnNode i = tc.handler; i != null; i = i.getNext()) {
                inHandler.add(i); int op = i.getOpcode();
                if (op == Opcodes.ATHROW || (op >= Opcodes.IRETURN && op <= Opcodes.RETURN)) break;
            }
        }
        List<String> out = new ArrayList<>(); int idx = 0;
        for (AbstractInsnNode i : tm.instructions) {
            idx++;
            boolean hit = false;
            if (i instanceof MethodInsnNode mi && ("INVOKE".equals(v) || "INVOKE_ASSIGN".equals(v))) {
                String t = FitCheck.rl((String) FitCheck.val(at, "target"));
                hit = t != null && (t.equals("L" + mi.owner + ";" + mi.name + mi.desc) || t.equals(mi.name + mi.desc));
            } else if (i instanceof FieldInsnNode fi && "FIELD".equals(v)) {
                String t = FitCheck.rl((String) FitCheck.val(at, "target")); Object op = FitCheck.val(at, "opcode");
                hit = t != null && t.equals("L" + fi.owner + ";" + fi.name + ":" + fi.desc) && (op == null || (Integer) op == fi.getOpcode());
            } else if (i instanceof LdcInsnNode l && "CONSTANT".equals(v)) {
                List<Object> args = FitCheck.list(at, "args"); String s = args.isEmpty() ? "" : String.valueOf(args.get(0));
                hit = s.startsWith("stringValue=") && s.substring(12).equals(l.cst);
            }
            if (hit) out.add("insn#" + idx + (inHandler.contains(i) ? " (catch handler / error path)" : " (normal path)"));
        }
        return out.isEmpty() ? "" : "  " + out;
    }
}
