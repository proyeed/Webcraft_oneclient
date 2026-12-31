import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Retargets a 26.2 mixin class to Webcraft's 26.3 classes, driven by a small spec file.
 * Usage: PortMixin in.class out.class spec.txt
 *
 * Spec lines (one edit each, '#' starts a comment, fields split on whitespace):
 *   str  OLD NEW                 replace substring OLD by NEW in every annotation string value
 *                                (injector method=, @At target=, @Accessor/@Invoker value, @Mixin targets=)
 *   exact OLD NEW                replace annotation string values equal to OLD by NEW
 *   type OLD NEW                 replace annotation Class values (internal names) e.g. @Mixin(value=X.class)
 *   args NAME NEWDESC MAP        change handler method NAME to NEWDESC. MAP is a comma list with one item
 *                                per OLD parameter: the index of the NEW parameter it becomes, or '-' to drop
 *                                it (loads of a dropped parameter become 0/null). Later locals shift.
 *   rename OLD NEW               rename a member (field or method) declared in the mixin class, and every
 *                                field/method instruction in the class that uses it on the mixin class itself
 *   fdesc NAME NEWDESC           change a declared field's descriptor (and the instructions that use it)
 *   insn OWNER NAME DESC NOWNER NNAME NDESC   rewrite a method/field instruction reference
 *   drop NAME                    delete method NAME (all descriptors) from the mixin class
 *   disable                      point every injector of the class at a missing method so the loader
 *                                leaves the mixin out (same as PortDisableMixin)
 *   require N                    fail unless at least N edits happened (default 1)
 */
public class PortMixin implements Opcodes {
    static int changes = 0;
    static final Map<String, String> retype = new HashMap<>();

    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, ClassReader.EXPAND_FRAMES);
        int require = 1;
        for (String raw : Files.readAllLines(Path.of(args[2]))) {
            String line = raw.strip();
            int hash = line.indexOf(" #");
            if (line.startsWith("#") || line.isEmpty()) continue;
            if (hash > 0) line = line.substring(0, hash).strip();
            String[] f = line.split("\\s+");
            for (int i = 0; i < f.length; i++) f[i] = f[i].replace("\\s", " "); // '\s' in a spec field stands for one space
            int before = changes;
            switch (f[0]) {
                case "str" -> annotations(node, v -> v instanceof String s && s.contains(f[1]) ? s.replace(f[1], f[2]) : v);
                case "exact" -> annotations(node, v -> f[1].equals(v) ? f[2] : v);
                case "type" -> annotations(node, v -> v instanceof Type t && t.getSort() == Type.OBJECT && t.getInternalName().equals(f[1]) ? Type.getObjectType(f[2]) : v);
                case "args" -> args(node, f[1], f[2], f[3]);
                case "rename" -> rename(node, f[1], f[2]);
                case "fdesc" -> fdesc(node, f[1], f[2]);
                case "insn" -> insn(node, f[1], f[2], f[3], f[4], f[5], f[6]);
                case "callins" -> { // callins OWNER NAME OLDDESC NEWDESC INSN[,INSN...] [after]: new descriptor at each call, the listed
                    // instructions inserted right before it (after it with "after"). INSN: aload:N | swap | getfield:OWNER:NAME:DESC | invokestatic:OWNER:NAME:DESC
                    for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions.toArray())
                        if (in instanceof MethodInsnNode mi && mi.owner.equals(f[1]) && mi.name.equals(f[2]) && mi.desc.equals(f[3])) {
                            InsnList l = new InsnList();
                            for (String s : f[5].split(",")) {
                                String[] p = s.split(":");
                                switch (p[0]) {
                                    case "aload" -> l.add(new VarInsnNode(ALOAD, Integer.parseInt(p[1])));
                                    case "swap" -> l.add(new InsnNode(SWAP));
                                    case "getfield" -> l.add(new FieldInsnNode(GETFIELD, p[1], p[2], p[3]));
                                    case "invokestatic" -> l.add(new MethodInsnNode(INVOKESTATIC, p[1], p[2], p[3], false));
                                    default -> throw new IllegalArgumentException("callins insn " + s);
                                }
                            }
                            if (f.length > 6 && f[6].equals("after")) m.instructions.insert(mi, l); else m.instructions.insertBefore(mi, l); mi.desc = f[4]; changes++;
                        }
                }
                case "replcall" -> { // replcall OWNER NAME DESC INSN[,INSN...]: replace each such call by the listed instructions
                    // INSN: invokevirtual|invokeinterface|invokestatic:OWNER:NAME:DESC | getstatic:OWNER:NAME:DESC | checkcast:TYPE
                    for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions.toArray())
                        if (in instanceof MethodInsnNode mi && mi.owner.equals(f[1]) && mi.name.equals(f[2]) && mi.desc.equals(f[3])) {
                            InsnList l = new InsnList();
                            for (String s : f[4].split(",")) {
                                String[] p = s.split(":");
                                switch (p[0]) {
                                    case "invokevirtual" -> l.add(new MethodInsnNode(INVOKEVIRTUAL, p[1], p[2], p[3], false));
                                    case "invokeinterface" -> l.add(new MethodInsnNode(INVOKEINTERFACE, p[1], p[2], p[3], true));
                                    case "invokestatic" -> l.add(new MethodInsnNode(INVOKESTATIC, p[1], p[2], p[3], false));
                                    case "getstatic" -> l.add(new FieldInsnNode(GETSTATIC, p[1], p[2], p[3]));
                                    case "checkcast" -> l.add(new TypeInsnNode(CHECKCAST, p[1]));
                                    default -> throw new IllegalArgumentException("replcall insn " + s);
                                }
                            }
                            m.instructions.insertBefore(mi, l); m.instructions.remove(mi); changes++;
                        }
                }
                case "scall" -> { // scall OWNER NAME DESC NOWNER NNAME NDESC: an instance/static call becomes INVOKESTATIC NOWNER.NNAME (receiver is the first argument)
                    for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions)
                        if (in instanceof MethodInsnNode mi && mi.owner.equals(f[1]) && mi.name.equals(f[2]) && mi.desc.equals(f[3])) {
                            mi.setOpcode(INVOKESTATIC); mi.owner = f[4]; mi.name = f[5]; mi.desc = f[6]; mi.itf = false; changes++;
                        }
                }
                case "drop" -> { if (node.methods.removeIf(m -> m.name.equals(f[1]))) changes++; }
                case "atvalue" -> atValue(node, f[1], f[2]);
                case "callarg" -> callArg(node, f[1], f[2], f[3], f[4], f.length > 5 ? f[5] : "none");
                case "callnull" -> callNull(node, f[1], f[2], f[3]);
                case "hstr" -> { // hstr HANDLER OLD NEW: substring replace in the annotation strings of one handler method only
                    for (MethodNode m : node.methods) if (m.name.equals(f[1])) for (List<AnnotationNode> l : Arrays.asList(m.visibleAnnotations, m.invisibleAnnotations))
                        if (l != null) for (AnnotationNode a : l) walk(a, v -> v instanceof String s && s.contains(f[2]) ? s.replace(f[2], f[3]) : v); }
                case "makestatic" -> { // makestatic NAME: instance handler that never uses 'this' -> static (target method became static)
                    for (MethodNode m : node.methods) if (m.name.equals(f[1]) && (m.access & ACC_STATIC) == 0) {
                        for (AbstractInsnNode in : m.instructions.toArray()) {
                            if (in instanceof VarInsnNode vi) { if (vi.var == 0) throw new IllegalStateException("handler uses this"); vi.var--; }
                            else if (in instanceof IincInsnNode ii) ii.var--;
                            else if (in instanceof FrameNode fr && fr.type == F_NEW && fr.local != null && !fr.local.isEmpty()) { fr.local = new ArrayList<>(fr.local.subList(1, fr.local.size())); }
                        }
                        if (m.localVariables != null) { m.localVariables.removeIf(lv -> lv.index == 0); for (LocalVariableNode lv : m.localVariables) lv.index--; }
                        m.access |= ACC_STATIC; changes++;
                    } }
                case "prepend" -> { // prepend HANDLER call SLOT OWNER NAME DESC | prepend HANDLER decfield SLOT OWNER FIELD
                    for (MethodNode m : node.methods) if (m.name.equals(f[1])) {
                        InsnList l = new InsnList();
                        int slot = Integer.parseInt(f[3]);
                        if (f[2].equals("call")) { l.add(new VarInsnNode(ALOAD, slot)); l.add(new MethodInsnNode(INVOKEVIRTUAL, f[4], f[5], f[6], false)); }
                        else if (f[2].equals("decfield")) { l.add(new VarInsnNode(ALOAD, slot)); l.add(new InsnNode(DUP)); l.add(new FieldInsnNode(GETFIELD, f[4], f[5], "I"));
                            l.add(new InsnNode(ICONST_1)); l.add(new InsnNode(ISUB)); l.add(new FieldInsnNode(PUTFIELD, f[4], f[5], "I")); }
                        else throw new IllegalArgumentException("prepend kind " + f[2]);
                        AbstractInsnNode first = m.instructions.getFirst();
                        while (first instanceof LabelNode || first instanceof LineNumberNode || first instanceof FrameNode) first = first.getNext();
                        m.instructions.insertBefore(first, l); changes++;
                    } }
                case "atordinal" -> { // atordinal HANDLER N: set ordinal=N on the handler's @At (other keys kept)
                    for (MethodNode m : node.methods) if (m.name.equals(f[1])) for (List<AnnotationNode> l : Arrays.asList(m.visibleAnnotations, m.invisibleAnnotations)) if (l != null)
                        for (AnnotationNode a : l) { List<AnnotationNode> ats = new ArrayList<>(); collectAts(a, ats);
                            for (AnnotationNode at : ats) { int oi = at.values.indexOf("ordinal");
                                if (oi >= 0 && oi % 2 == 0) at.values.set(oi + 1, Integer.valueOf(f[2])); else { at.values.add("ordinal"); at.values.add(Integer.valueOf(f[2])); }
                                changes++; } } }
                case "droplastarrayarg" -> { // droplastarrayarg HANDLER N: Operation.call(new Object[N]{...}) -> new Object[N-1], dropping element N-1
                    int n = Integer.parseInt(f[2]);
                    for (MethodNode m : node.methods) if (m.name.equals(f[1])) for (AbstractInsnNode in : m.instructions.toArray()) {
                        if (in instanceof IntInsnNode ii && ii.operand == n && in.getNext() instanceof TypeInsnNode t && t.getOpcode() == ANEWARRAY) { ii.operand = n - 1; changes++; }
                        if (in.getOpcode() == DUP && in.getNext() instanceof IntInsnNode ix && ix.operand == n - 1 && ix.getNext() != null && ix.getNext().getNext() != null
                                && ix.getNext().getNext().getOpcode() == AASTORE) {
                            AbstractInsnNode v = ix.getNext(), st = v.getNext();
                            m.instructions.remove(in); m.instructions.remove(ix); m.instructions.remove(v); m.instructions.remove(st); changes++;
                        }
                    } }
                case "callpopto" -> { // callpopto OWNER NAME DESC NOWNER NNAME NDESC itf|virt: drop the call's last argument, call NOWNER.NNAME instead
                    for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions.toArray())
                        if (in instanceof MethodInsnNode mi && mi.owner.equals(f[1]) && mi.name.equals(f[2]) && mi.desc.equals(f[3])) {
                            m.instructions.insertBefore(mi, new InsnNode(POP));
                            m.instructions.set(mi, new MethodInsnNode(f[7].equals("itf") ? INVOKEINTERFACE : INVOKEVIRTUAL, f[4], f[5], f[6], f[7].equals("itf")));
                            changes++; } }
                case "fieldnull" -> { // fieldnull NAME: drop a @Shadow field that 26.3 removed; reads of this.NAME become null
                    if (node.fields.removeIf(fl -> fl.name.equals(f[1]))) changes++;
                    for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions.toArray())
                        if (in instanceof FieldInsnNode fi && fi.getOpcode() == GETFIELD && fi.owner.equals(node.name) && fi.name.equals(f[1])) {
                            InsnList l = new InsnList(); l.add(new InsnNode(POP)); l.add(new InsnNode(ACONST_NULL));
                            m.instructions.insertBefore(fi, l); m.instructions.remove(fi); changes++; } }
                case "atset" -> { // atset HANDLER VALUE TARGET [ORDINAL]: replace the handler's single @At with value=VALUE target=TARGET
                    for (MethodNode m : node.methods) if (m.name.equals(f[1])) for (List<AnnotationNode> l : Arrays.asList(m.visibleAnnotations, m.invisibleAnnotations)) if (l != null)
                        for (AnnotationNode a : l) { List<AnnotationNode> ats = new ArrayList<>(); collectAts(a, ats);
                            for (AnnotationNode at : ats) { at.values = new ArrayList<>(List.of("value", f[2], "target", f[3])); if (f.length > 4) { at.values.add("ordinal"); at.values.add(Integer.valueOf(f[4])); } changes++; } } }
                case "booltodepth" -> { // booltodepth OWNER OLDDESC NEWDESC FMTOWNER DEPTHFIELD: (..,Z useDepth,GpuFormat color) -> (..,GpuFormat color,GpuFormat depth|null)
                    for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions.toArray())
                        if (in instanceof MethodInsnNode mi && mi.getOpcode() == INVOKESPECIAL && mi.owner.equals(f[1]) && mi.name.equals("<init>") && mi.desc.equals(f[2])) {
                            AbstractInsnNode color = mi.getPrevious(), bool = color.getPrevious();
                            if (!(color instanceof FieldInsnNode) || (bool.getOpcode() != ICONST_0 && bool.getOpcode() != ICONST_1)) throw new IllegalStateException("unexpected ctor args");
                            m.instructions.insert(color, bool.getOpcode() == ICONST_1 ? new FieldInsnNode(GETSTATIC, f[4], f[5], "L" + f[4] + ";") : new InsnNode(ACONST_NULL));
                            m.instructions.remove(bool); mi.desc = f[3]; changes++;
                        } }
                case "droptype" -> { for (List<AnnotationNode> l : Arrays.asList(node.visibleAnnotations, node.invisibleAnnotations)) if (l != null) for (AnnotationNode a : l)
                        for (int i = 1; a.values != null && i < a.values.size(); i += 2) if (a.values.get(i) instanceof List<?> vl)
                            if (vl.removeIf(o -> o instanceof Type t && t.getInternalName().equals(f[1]))) changes++; }
                case "delcall" -> { for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions.toArray())
                        if (in instanceof MethodInsnNode mi && mi.owner.equals(f[1]) && mi.name.equals(f[2]) && mi.desc.equals(f[3])) { m.instructions.remove(mi); changes++; } }
                case "indy" -> { for (MethodNode m : node.methods) for (AbstractInsnNode in : m.instructions)
                        if (in instanceof InvokeDynamicInsnNode id) for (int i = 0; i < id.bsmArgs.length; i++)
                            if (id.bsmArgs[i] instanceof Handle h && h.getOwner().equals(node.name) && h.getName().equals(f[1])) {
                                id.bsmArgs[i] = new Handle(h.getTag(), h.getOwner(), h.getName(), f[3], h.isInterface()); id.desc = f[2]; changes++; } }
                case "wraparg" -> wrapArg(node, f[1], Integer.parseInt(f[2]));
                case "disable" -> annotations(node, null);
                case "require" -> { require = Integer.parseInt(f[1]); changes++; }
                case "retype" -> { retype.put(f[1], f[2]); changes++; } // retype OLD NEW: every reference to class OLD (descriptors, signatures, frames, casts) becomes NEW, applied when the class is written
                default -> throw new IllegalArgumentException("unknown spec op " + f[0]);
            }
            if (changes == before) throw new IllegalStateException("spec line had no effect: " + line);
        }
        if (changes < require) throw new IllegalStateException("too few changes " + changes);
        ClassWriter w = new ClassWriter(ClassWriter.COMPUTE_MAXS);
        node.accept(retype.isEmpty() ? w : new org.objectweb.asm.commons.ClassRemapper(w, new org.objectweb.asm.commons.SimpleRemapper(retype)));
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok " + node.name + " changes=" + changes);
    }

    interface Fn { Object apply(Object v); }

    /** Applies fn to every annotation value of the class, fields and methods; fn==null means disable. */
    static void annotations(ClassNode n, Fn fn) {
        List<List<AnnotationNode>> all = new ArrayList<>();
        all.add(n.visibleAnnotations); all.add(n.invisibleAnnotations);
        for (FieldNode f : n.fields) { all.add(f.visibleAnnotations); all.add(f.invisibleAnnotations); }
        for (MethodNode m : n.methods) {
            all.add(m.visibleAnnotations); all.add(m.invisibleAnnotations);
            for (List<AnnotationNode>[] pa : Arrays.asList(m.visibleParameterAnnotations, m.invisibleParameterAnnotations))
                if (pa != null) all.addAll(Arrays.asList(pa));
        }
        for (List<AnnotationNode> list : all) if (list != null) for (AnnotationNode a : list) {
            if (fn == null) {
                if (a.desc.startsWith("Lorg/spongepowered/asm/mixin/") && a.desc.contains("/injection/") || a.desc.startsWith("Lcom/llamalad7/mixinextras/injector/"))
                    for (int i = 0; a.values != null && i < a.values.size(); i += 2)
                        if ("method".equals(a.values.get(i))) { a.values.set(i + 1, new ArrayList<>(List.of("webcraft$notInBrowser"))); changes++; }
            } else walk(a, fn);
        }
    }

    static void walk(AnnotationNode a, Fn fn) {
        if (a.values == null) return;
        for (int i = 1; i < a.values.size(); i += 2) a.values.set(i, value(a.values.get(i), fn));
    }

    @SuppressWarnings("unchecked")
    static Object value(Object v, Fn fn) {
        if (v instanceof AnnotationNode an) { walk(an, fn); return an; }
        if (v instanceof List<?> l) {
            List<Object> out = new ArrayList<>();
            for (Object o : l) out.add(value(o, fn));
            return out;
        }
        if (v instanceof String[]) return v; // enum value
        Object r = fn.apply(v);
        if (!Objects.equals(r, v)) changes++;
        return r;
    }

    static void args(ClassNode n, String name, String newDesc, String map) {
        for (MethodNode m : n.methods) {
            if (!m.name.equals(name)) continue;
            boolean isStatic = (m.access & ACC_STATIC) != 0;
            Type[] oldA = Type.getArgumentTypes(m.desc), newA = Type.getArgumentTypes(newDesc);
            String[] mp = map.split(",");
            if (mp.length != oldA.length) continue; // an overload with another parameter count
            int base = isStatic ? 0 : 1;
            int[] oldSlot = new int[oldA.length], newSlot = new int[newA.length];
            int s = base; for (int i = 0; i < oldA.length; i++) { oldSlot[i] = s; s += oldA[i].getSize(); } int oldEnd = s;
            s = base; for (int i = 0; i < newA.length; i++) { newSlot[i] = s; s += newA[i].getSize(); } int newEnd = s;
            int[] target = new int[oldA.length];
            for (int i = 0; i < mp.length; i++) target[i] = mp[i].equals("-") ? -1 : Integer.parseInt(mp[i]);
            java.util.function.IntUnaryOperator remap = v -> {
                if (v < base) return v;
                if (v >= oldEnd) return v - oldEnd + newEnd;
                for (int i = 0; i < oldA.length; i++) if (oldSlot[i] == v) return target[i] < 0 ? -1 : newSlot[target[i]];
                throw new IllegalStateException("slot inside a parameter " + v);
            };
            for (AbstractInsnNode in : m.instructions.toArray()) {
                if (in instanceof VarInsnNode vi) {
                    int r = remap.applyAsInt(vi.var);
                    if (r >= 0) {
                        // a parameter whose type changed (e.g. float -> object) needs the matching load/store opcode
                        for (int i = 0; i < oldA.length; i++) if (oldSlot[i] == vi.var && target[i] >= 0) {
                            Type nt = newA[target[i]], ot = oldA[i];
                            if (nt.getOpcode(ILOAD) != ot.getOpcode(ILOAD))
                                vi.setOpcode(vi.getOpcode() >= ISTORE ? nt.getOpcode(ISTORE) : nt.getOpcode(ILOAD));
                        }
                        vi.var = r; continue;
                    }
                    if (vi.getOpcode() >= ISTORE) throw new IllegalStateException("store to dropped parameter in " + name);
                    m.instructions.set(vi, switch (vi.getOpcode()) {
                        case ILOAD -> new InsnNode(ICONST_0); case LLOAD -> new InsnNode(LCONST_0);
                        case FLOAD -> new InsnNode(FCONST_0); case DLOAD -> new InsnNode(DCONST_0);
                        default -> new InsnNode(ACONST_NULL); });
                } else if (in instanceof IincInsnNode ii) {
                    int r = remap.applyAsInt(ii.var); if (r < 0) throw new IllegalStateException("iinc dropped"); ii.var = r;
                } else if (in instanceof FrameNode fr && fr.local != null && fr.type == F_NEW) {
                    List<Object> loc = new ArrayList<>(fr.local);
                    int head = base + oldA.length;
                    if (loc.size() >= head) {
                        List<Object> nl = new ArrayList<>(loc.subList(0, base));
                        for (Type t : newA) nl.add(frameType(t));
                        nl.addAll(loc.subList(head, loc.size()));
                        fr.local = nl;
                    }
                }
            }
            if (m.localVariables != null) {
                m.localVariables.removeIf(lv -> remap.applyAsInt(lv.index) < 0);
                for (LocalVariableNode lv : m.localVariables) lv.index = remap.applyAsInt(lv.index);
            }
            m.visibleParameterAnnotations = remapParams(m.visibleParameterAnnotations, target, newA.length);
            m.invisibleParameterAnnotations = remapParams(m.invisibleParameterAnnotations, target, newA.length);
            m.visibleAnnotableParameterCount = 0; m.invisibleAnnotableParameterCount = 0;
            m.parameters = null;
            m.signature = null;
            m.desc = newDesc;
            changes++;
        }
    }

    @SuppressWarnings("unchecked")
    static List<AnnotationNode>[] remapParams(List<AnnotationNode>[] pa, int[] target, int n) {
        if (pa == null) return null;
        List<AnnotationNode>[] out = new List[n];
        for (int i = 0; i < pa.length && i < target.length; i++) if (target[i] >= 0) out[target[i]] = pa[i];
        return out;
    }

    static Object frameType(Type t) {
        return switch (t.getSort()) {
            case Type.BOOLEAN, Type.BYTE, Type.CHAR, Type.SHORT, Type.INT -> INTEGER;
            case Type.FLOAT -> FLOAT; case Type.LONG -> LONG; case Type.DOUBLE -> DOUBLE;
            default -> t.getSort() == Type.ARRAY ? t.getDescriptor() : t.getInternalName();
        };
    }

    static void rename(ClassNode n, String from, String to) {
        for (FieldNode f : n.fields) if (f.name.equals(from)) { f.name = to; changes++; }
        for (MethodNode m : n.methods) {
            if (m.name.equals(from)) { m.name = to; changes++; }
            for (AbstractInsnNode in : m.instructions) {
                if (in instanceof FieldInsnNode fi && fi.owner.equals(n.name) && fi.name.equals(from)) { fi.name = to; changes++; }
                if (in instanceof MethodInsnNode mi && mi.owner.equals(n.name) && mi.name.equals(from)) { mi.name = to; changes++; }
                if (in instanceof InvokeDynamicInsnNode id) for (int i = 0; i < id.bsmArgs.length; i++)
                    if (id.bsmArgs[i] instanceof Handle h && h.getOwner().equals(n.name) && h.getName().equals(from)) {
                        id.bsmArgs[i] = new Handle(h.getTag(), h.getOwner(), to, h.getDesc(), h.isInterface()); changes++; }
            }
        }
    }

    static void fdesc(ClassNode n, String name, String desc) {
        for (FieldNode f : n.fields) if (f.name.equals(name)) { f.desc = desc; f.signature = null; changes++; }
        for (MethodNode m : n.methods) for (AbstractInsnNode in : m.instructions)
            if (in instanceof FieldInsnNode fi && fi.owner.equals(n.name) && fi.name.equals(name)) { fi.desc = desc; changes++; }
    }

    /** atvalue TARGETSUBSTR VALUE: set value= of every @At whose target= contains TARGETSUBSTR (e.g. INVOKE -> FIELD). */
    static void atValue(ClassNode n, String targetPart, String value) {
        List<AnnotationNode> ats = new ArrayList<>();
        for (MethodNode m : n.methods) for (List<AnnotationNode> l : Arrays.asList(m.visibleAnnotations, m.invisibleAnnotations))
            if (l != null) for (AnnotationNode a : l) collectAts(a, ats);
        for (AnnotationNode at : ats) {
            int ti = at.values.indexOf("target");
            if (ti < 0 || ti % 2 != 0 || !(at.values.get(ti + 1) instanceof String t) || !t.contains(targetPart)) continue;
            int vi = at.values.indexOf("value");
            if (vi >= 0 && vi % 2 == 0) { at.values.set(vi + 1, value); changes++; }
        }
    }

    static void collectAts(AnnotationNode a, List<AnnotationNode> out) {
        if (a.desc.equals("Lorg/spongepowered/asm/mixin/injection/At;")) out.add(a);
        if (a.values == null) return;
        for (int i = 1; i < a.values.size(); i += 2) {
            Object v = a.values.get(i);
            if (v instanceof AnnotationNode an) collectAts(an, out);
            if (v instanceof List<?> l) for (Object o : l) if (o instanceof AnnotationNode an) collectAts(an, out);
        }
    }

    /** wraparg NAME SLOT: in a @WrapMethod handler, make every 'new Object[0]' passed to Operation.call carry the
     *  reference argument in local SLOT (for a wrapped method that gained one parameter). */
    static void wrapArg(ClassNode n, String name, int slot) {
        for (MethodNode m : n.methods) {
            if (!m.name.equals(name)) continue;
            for (AbstractInsnNode in : m.instructions.toArray()) {
                if (in.getOpcode() == ICONST_0 && in.getNext() instanceof TypeInsnNode t && t.getOpcode() == ANEWARRAY && t.desc.equals("java/lang/Object")) {
                    InsnList l = new InsnList();
                    l.add(new InsnNode(ICONST_1)); l.add(new TypeInsnNode(ANEWARRAY, "java/lang/Object"));
                    l.add(new InsnNode(DUP)); l.add(new InsnNode(ICONST_0)); l.add(new VarInsnNode(ALOAD, slot)); l.add(new InsnNode(AASTORE));
                    m.instructions.insertBefore(in, l);
                    m.instructions.remove(t); m.instructions.remove(in);
                    changes++;
                }
            }
        }
    }

    /** callarg OWNER NAME OLDDESC NEWDESC [fconst0|fconst1|listof|none]: change a method's descriptor at every call
     *  (and its declaration when OWNER is this class), inserting the named instruction right before each call. */
    static void callArg(ClassNode n, String owner, String name, String od, String nd, String pre) {
        if (owner.equals(n.name)) for (MethodNode m : n.methods)
            if (m.name.equals(name) && m.desc.equals(od)) { m.desc = nd; m.signature = null; changes++; }
        for (MethodNode m : n.methods) for (AbstractInsnNode in : m.instructions.toArray())
            if (in instanceof MethodInsnNode mi && mi.owner.equals(owner) && mi.name.equals(name) && mi.desc.equals(od)) {
                mi.desc = nd; changes++;
                AbstractInsnNode p = switch (pre) {
                    case "fconst0" -> new InsnNode(FCONST_0); case "fconst1" -> new InsnNode(FCONST_1);
                    case "listof" -> new MethodInsnNode(INVOKESTATIC, "java/util/List", "of", "([Ljava/lang/Object;)Ljava/util/List;", true);
                    default -> null; };
                if (pre.startsWith("cast:")) m.instructions.insert(mi, new TypeInsnNode(CHECKCAST, pre.substring(5)));
                else if (pre.equals("partialtick")) { // the real frame partial tick: Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(true)
                    InsnList l = new InsnList();
                    l.add(new MethodInsnNode(INVOKESTATIC, "net/minecraft/client/Minecraft", "getInstance", "()Lnet/minecraft/client/Minecraft;", false));
                    l.add(new MethodInsnNode(INVOKEVIRTUAL, "net/minecraft/client/Minecraft", "getDeltaTracker", "()Lnet/minecraft/client/DeltaTracker;", false));
                    l.add(new InsnNode(ICONST_1));
                    l.add(new MethodInsnNode(INVOKEINTERFACE, "net/minecraft/client/DeltaTracker", "getGameTimeDeltaPartialTick", "(Z)F", true));
                    m.instructions.insertBefore(mi, l); }
                else if (p != null) m.instructions.insertBefore(mi, p);
            }
    }

    /** callnull OWNER NAME DESC: replace an argument-less static call returning an object by null. */
    static void callNull(ClassNode n, String owner, String name, String desc) {
        for (MethodNode m : n.methods) for (AbstractInsnNode in : m.instructions.toArray())
            if (in instanceof MethodInsnNode mi && mi.getOpcode() == INVOKESTATIC && mi.owner.equals(owner) && mi.name.equals(name) && mi.desc.equals(desc)) {
                m.instructions.set(mi, new InsnNode(ACONST_NULL)); changes++; }
    }

    static void insn(ClassNode n, String o, String nm, String d, String no, String nn, String nd) {
        for (MethodNode m : n.methods) for (AbstractInsnNode in : m.instructions) {
            if (in instanceof MethodInsnNode mi && mi.owner.equals(o) && mi.name.equals(nm) && mi.desc.equals(d)) { mi.owner = no; mi.name = nn; mi.desc = nd; changes++; }
            if (in instanceof FieldInsnNode fi && fi.owner.equals(o) && fi.name.equals(nm) && fi.desc.equals(d)) { fi.owner = no; fi.name = nn; fi.desc = nd; changes++; }
        }
    }
}



