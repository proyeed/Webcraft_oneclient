import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** MIX2: the hand edits on top of Remap's output (beta.93 member shapes). usage: Edit <remapped-dir> <out-dir>
 *  Each edit is listed in HANDOVER.md section 2 with the javap evidence it rests on. */
public class Edit {
    static final String P = "org/polyfrost/polydium/";
    static ClassNode read(Path p) throws Exception { ClassNode n = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(n, 0); return n; }
    static void write(ClassNode n, Path out) throws Exception { write(n, out, true); }
    static void write(ClassNode n, Path out, boolean frames) throws Exception {
        ClassWriter w = new ClassWriter(frames ? ClassWriter.COMPUTE_MAXS | ClassWriter.COMPUTE_FRAMES : ClassWriter.COMPUTE_MAXS) {
            @Override protected String getCommonSuperClass(String a, String b) { return "java/lang/Object"; } };
        n.accept(w); Path o = out.resolve(n.name + ".class"); Files.createDirectories(o.getParent()); Files.write(o, w.toByteArray());
        System.out.println("wrote " + o);
    }
    static MethodNode method(ClassNode c, String name) { for (MethodNode m : c.methods) if (m.name.equals(name)) return m; throw new IllegalStateException(c.name + " has no " + name); }
    static AnnotationNode ann(String d) { return new AnnotationNode(d); }
    static FieldNode shadowField(int acc, String name, String desc, boolean fin) {
        FieldNode f = new FieldNode(acc, name, desc, null, null);
        f.visibleAnnotations = new ArrayList<>(List.of(ann("Lorg/spongepowered/asm/mixin/Shadow;")));
        if (fin) f.visibleAnnotations.add(ann("Lorg/spongepowered/asm/mixin/Final;"));
        return f;
    }
    /** drop parameter #idx from a method's descriptor, its parameter annotations and its LVT/LVTT entry */
    static void dropParam(MethodNode m, int idx, int slot) {
        Type[] a = Type.getArgumentTypes(m.desc); List<Type> l = new ArrayList<>(Arrays.asList(a)); l.remove(idx);
        m.desc = Type.getMethodDescriptor(Type.getReturnType(m.desc), l.toArray(new Type[0])); m.signature = null;
        if (m.invisibleParameterAnnotations != null) { List<List<AnnotationNode>> p = new ArrayList<>(Arrays.asList(m.invisibleParameterAnnotations)); p.remove(idx);
            m.invisibleParameterAnnotations = p.toArray(new List[0]); m.invisibleAnnotableParameterCount = p.size(); }
        if (m.visibleParameterAnnotations != null) { List<List<AnnotationNode>> p = new ArrayList<>(Arrays.asList(m.visibleParameterAnnotations)); p.remove(idx);
            m.visibleParameterAnnotations = p.toArray(new List[0]); m.visibleAnnotableParameterCount = p.size(); }
        if (m.localVariables != null) m.localVariables.removeIf(v -> v.index >= slot);
    }

    public static void main(String[] a) throws Exception {
        Path in = Paths.get(a[0]), out = Paths.get(a[1]);

        // 1. MixinSkipFirstMainClear: 26.2 render(DeltaTracker, boolean advanceGameTime) -> 26.3 render()V.
        //    @Local(argsOnly) boolean advanceGameTime has no 26.3 source; 26.3 extract(DeltaTracker, boolean) stores
        //    isGameLoadFinished && advanceGameTime && level != null into GameRenderState.shouldRenderLevel, the value
        //    render() itself uses to decide renderLevel(). The handler reads that instead of minecraft.*.
        {
            ClassNode c = read(in.resolve(P + "mixin/client/perf/MixinSkipFirstMainClear.class"));
            c.fields.removeIf(f -> f.name.equals("minecraft"));
            c.fields.add(shadowField(ACC_PRIVATE | ACC_FINAL, "gameRenderState", "Lnet/minecraft/client/renderer/state/GameRenderState;", true));
            MethodNode m = method(c, "polydium$skipClearBeforeLevel");
            dropParam(m, 6, 8);
            m.signature = "(Lcom/mojang/renderpearl/api/commands/CommandEncoder;Lcom/mojang/renderpearl/api/textures/GpuTexture;Lorg/joml/Vector4fc;Lcom/mojang/renderpearl/api/textures/GpuTexture;DLcom/llamalad7/mixinextras/injector/wrapoperation/Operation<Ljava/lang/Void;>;)V";
            for (AnnotationNode an : m.visibleAnnotations) if (an.desc.endsWith("WrapOperation;")) for (int k = 0; k < an.values.size(); k += 2)
                if (an.values.get(k).equals("method")) an.values.set(k + 1, new ArrayList<>(List.of("render()V")));
            InsnList b = new InsnList(); LabelNode call = new LabelNode();
            b.add(new VarInsnNode(ALOAD, 0));
            b.add(new FieldInsnNode(GETFIELD, c.name, "gameRenderState", "Lnet/minecraft/client/renderer/state/GameRenderState;"));
            b.add(new FieldInsnNode(GETFIELD, "net/minecraft/client/renderer/state/GameRenderState", "shouldRenderLevel", "Z"));
            b.add(new JumpInsnNode(IFEQ, call));
            b.add(new MethodInsnNode(INVOKESTATIC, P + "client/perf/MainClearCompat", "worldClearReplaced", "()Z", false));
            b.add(new JumpInsnNode(IFNE, call));
            b.add(new InsnNode(RETURN));
            b.add(call);
            b.add(new VarInsnNode(ALOAD, 7)); b.add(new InsnNode(ICONST_5)); b.add(new TypeInsnNode(ANEWARRAY, "java/lang/Object"));
            for (int i = 0; i < 5; i++) { b.add(new InsnNode(DUP)); b.add(new InsnNode(ICONST_0 + i));
                if (i == 4) { b.add(new VarInsnNode(DLOAD, 5)); b.add(new MethodInsnNode(INVOKESTATIC, "java/lang/Double", "valueOf", "(D)Ljava/lang/Double;", false)); }
                else b.add(new VarInsnNode(ALOAD, i + 1));
                b.add(new InsnNode(AASTORE)); }
            b.add(new MethodInsnNode(INVOKEINTERFACE, "com/llamalad7/mixinextras/injector/wrapoperation/Operation", "call", "([Ljava/lang/Object;)Ljava/lang/Object;", true));
            b.add(new InsnNode(POP)); b.add(new InsnNode(RETURN));
            m.instructions = b; m.tryCatchBlocks = new ArrayList<>(); m.localVariables = null; m.maxLocals = 8;
            write(c, out);
        }

        // 2. MixinVulkanLegacyDevice: 26.2 VulkanDevice(..., Set<String> enabledExtensions, ...) -> 26.3 ctor has no Set;
        //    the enabled device extensions are FeatureSet enabledFeatures.extensions() (ctor arg 3, stored in the field).
        {
            ClassNode c = read(in.resolve(P + "mixin/client/perf/vulkan/MixinVulkanLegacyDevice.class"));
            c.fields.add(shadowField(ACC_PRIVATE | ACC_FINAL, "enabledFeatures", "Lcom/mojang/renderpearl/backend/vulkan/init/FeatureSet;", true));
            MethodNode m = method(c, "polydium$detectExtensions");
            dropParam(m, 1, 2);
            InsnList pre = new InsnList();
            pre.add(new VarInsnNode(ALOAD, 0));
            pre.add(new FieldInsnNode(GETFIELD, c.name, "enabledFeatures", "Lcom/mojang/renderpearl/backend/vulkan/init/FeatureSet;"));
            pre.add(new MethodInsnNode(INVOKEVIRTUAL, "com/mojang/renderpearl/backend/vulkan/init/FeatureSet", "extensions", "()Ljava/util/Set;", false));
            pre.add(new VarInsnNode(ASTORE, 2));
            m.instructions.insert(pre); m.maxLocals = 3;
            write(c, out);
        }

        // 3. MixinVulkanLegacyPipeline: 26.2 layout() -> VulkanBindGroupLayout.handle(); 26.3 VulkanRenderPipeline keeps the
        //    handle itself in 'private final long descriptorSetLayout' (no VulkanBindGroupLayout class in beta.93).
        {
            ClassNode c = read(in.resolve(P + "mixin/client/perf/vulkan/MixinVulkanLegacyPipeline.class"));
            c.methods.removeIf(x -> x.name.equals("layout"));
            c.fields.add(shadowField(ACC_PRIVATE | ACC_FINAL, "descriptorSetLayout", "J", true));
            MethodNode m = method(c, "polydium$descriptorSetLayout");
            InsnList b = new InsnList();
            b.add(new VarInsnNode(ALOAD, 0)); b.add(new FieldInsnNode(GETFIELD, c.name, "descriptorSetLayout", "J")); b.add(new InsnNode(LRETURN));
            m.instructions = b; m.localVariables = null;
            write(c, out);
        }

        // 4. VulkanDeferral.replaced: 26.2 RenderPassDescriptor.create(label) + three field writes -> 26.3 record ctor.
        {
            ClassNode c = read(in.resolve(P + "client/perf/VulkanDeferral.class"));
            MethodNode m = method(c, "replaced");
            String R = "com/mojang/renderpearl/api/commands/RenderPassDescriptor";
            InsnList b = new InsnList();
            b.add(new TypeInsnNode(NEW, R)); b.add(new InsnNode(DUP));
            b.add(new VarInsnNode(ALOAD, 0)); b.add(new MethodInsnNode(INVOKEVIRTUAL, R, "label", "()Ljava/util/function/Supplier;", false));
            b.add(new VarInsnNode(ALOAD, 1)); b.add(new VarInsnNode(ALOAD, 2)); b.add(new VarInsnNode(ALOAD, 3));
            b.add(new MethodInsnNode(INVOKESPECIAL, R, "<init>", "(Ljava/util/function/Supplier;Ljava/util/List;L" + R + "$Attachment;Lcom/mojang/renderpearl/api/commands/RenderPass$RenderArea;)V", false));
            b.add(new InsnNode(ARETURN));
            m.instructions = b; m.localVariables = null; m.tryCatchBlocks = new ArrayList<>();
            write(c, out, false); // straight-line body; every other method keeps its own frames
        }
        // 5. MixinVulkanDeferral and VulkanDeferral$Host need no hand edit: the only beta.93 difference is the package of
        //    CheckpointExtension$CheckpointStorage (com/mojang/blaze3d/vulkan/checkpoints -> renderpearl/backend/vulkan/checkpoints)
        //    and RenderPassBackend (blaze3d/systems -> renderpearl/backend/api), which Remap's map.txt already applies.
        for (String s : new String[]{"mixin/client/perf/vulkan/MixinVulkanDeferral", "client/perf/VulkanDeferral$Host"}) {
            Path o = out.resolve(P + s + ".class"); Files.createDirectories(o.getParent()); Files.copy(in.resolve(P + s + ".class"), o, StandardCopyOption.REPLACE_EXISTING);
            System.out.println("copied " + o);
        }
    }
}
