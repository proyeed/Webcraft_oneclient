import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Rewrites calls to 26.2 API members that Webcraft's 26.3 runtime does not have. Usage:
 *   PortCallFix in.class out.class rule[,rule...]
 * Rules:
 *   precompile  GpuDevice.precompilePipeline(RenderPipeline) followed by CompiledRenderPipeline.isValid() becomes
 *               "true" (26.3 RenderPearl has no synchronous precompile; it compiles each pipeline on first use).
 *               A precompile whose result is dropped (POP) is removed.
 *   refresh     Window.getRefreshRate()I becomes 60 (26.3's Window has no refresh-rate getter; the browser gives
 *               no reliable display rate either).
 * Fails if no call was rewritten.
 */
public class PortCallFix implements Opcodes {
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        Set<String> rules = new HashSet<>(Arrays.asList(args[2].split(",")));
        int changed = 0;
        for (MethodNode m : node.methods) {
            for (AbstractInsnNode insn : m.instructions.toArray()) {
                if (!(insn instanceof MethodInsnNode mi)) continue;
                if (rules.contains("precompile") && mi.name.equals("precompilePipeline") && mi.desc.endsWith(")Lcom/mojang/blaze3d/pipeline/CompiledRenderPipeline;")
                        && Type.getArgumentTypes(mi.desc).length == 1) {
                    AbstractInsnNode next = mi.getNext();
                    while (next != null && next.getOpcode() < 0) next = next.getNext();
                    InsnList r = new InsnList();
                    r.add(new InsnNode(POP)); r.add(new InsnNode(POP));
                    if (next instanceof MethodInsnNode nv && nv.name.equals("isValid") && nv.desc.equals("()Z")) {
                        r.add(new InsnNode(ICONST_1)); m.instructions.remove(nv);
                    } else if (next != null && next.getOpcode() == POP) {
                        m.instructions.remove(next);
                    } else throw new IllegalStateException("precompile result used in " + m.name);
                    m.instructions.insertBefore(mi, r); m.instructions.remove(mi); changed++;
                } else if (rules.contains("keeplobby") && m.name.equals("tick") && mi.name.equals("cannotRun") && mi.desc.equals("()Z")
                        && mi.owner.equals("org/polyfrost/polyplus/client/lobby/LobbyScene")) {
                    // keeplobby: PolyPlusLobbyScreen.tick() no longer swaps the lobby for the vanilla title screen when the
                    // 3D backdrop scene cannot run; the lobby UI then draws over its flat dark background (extractRenderState).
                    InsnList r = new InsnList();
                    r.add(new InsnNode(POP)); r.add(new InsnNode(ICONST_0));
                    m.instructions.insertBefore(mi, r); m.instructions.remove(mi); changed++;
                } else if (rules.contains("createplayer") && mi.owner.equals("net/minecraft/client/multiplayer/MultiPlayerGameMode") && mi.name.equals("createPlayer")
                        && mi.desc.equals("(Lnet/minecraft/client/multiplayer/ClientLevel;Lnet/minecraft/stats/StatsCounter;Lnet/minecraft/client/ClientRecipeBook;)Lnet/minecraft/client/player/LocalPlayer;")) {
                    // createplayer: 26.3 added an ItemActivation parameter; pass a fresh one, as ClientPacketListener does.
                    InsnList r = new InsnList();
                    r.add(new TypeInsnNode(NEW, "net/minecraft/client/player/ItemActivation"));
                    r.add(new InsnNode(DUP));
                    r.add(new MethodInsnNode(INVOKESPECIAL, "net/minecraft/client/player/ItemActivation", "<init>", "()V", false));
                    m.instructions.insertBefore(mi, r);
                    mi.desc = "(Lnet/minecraft/client/multiplayer/ClientLevel;Lnet/minecraft/stats/StatsCounter;Lnet/minecraft/client/ClientRecipeBook;Lnet/minecraft/client/player/ItemActivation;)Lnet/minecraft/client/player/LocalPlayer;";
                    m.maxStack += 2; changed++;
                } else if (rules.contains("refresh") && mi.name.equals("getRefreshRate") && mi.desc.equals("()I")
                        && mi.owner.equals("com/mojang/blaze3d/platform/Window")) {
                    InsnList r = new InsnList();
                    r.add(new InsnNode(POP)); r.add(new IntInsnNode(BIPUSH, 60));
                    m.instructions.insertBefore(mi, r); m.instructions.remove(mi); changed++;
                }
            }
        }
        if (rules.contains("worldreg")) {
            // worldreg: 26.3 renamed RegistryDataLoader.WORLDGEN_REGISTRIES to WORLD_REGISTRIES (same list type).
            // The 26.2 name resolved to a missing field (null), so PolyPlus's lobby registries never loaded.
            for (MethodNode m : node.methods)
                for (AbstractInsnNode insn : m.instructions.toArray())
                    if (insn instanceof FieldInsnNode f && f.owner.equals("net/minecraft/resources/RegistryDataLoader") && f.name.equals("WORLDGEN_REGISTRIES")) {
                        f.name = "WORLD_REGISTRIES"; changed++;
                    } else if (insn instanceof FieldInsnNode f && f.owner.equals("net/minecraft/server/RegistryLayer") && f.name.equals("WORLDGEN")) {
                        f.name = "WORLD"; changed++; // 26.3 renamed RegistryLayer.WORLDGEN to WORLD
                    }
        }
        if (rules.contains("extractcamera")) {
            // extractcamera: 26.3 GameRenderer.extractCamera(DeltaTracker, float cameraEntityPartialTicks) dropped the
            // 26.2 partialTicks argument. The @Invoker in GameRendererAccessor gets the 26.3 descriptor, and call sites
            // drop their middle float (the 26.2 partialTicks) before calling it.
            String acc = "org/polyfrost/polyplus/mixin/client/access/GameRendererAccessor";
            String oldD = "(Lnet/minecraft/client/DeltaTracker;FF)V", newD = "(Lnet/minecraft/client/DeltaTracker;F)V";
            for (MethodNode m : node.methods) {
                if (node.name.equals(acc) && m.name.equals("polyplus$extractCamera") && m.desc.equals(oldD)) { m.desc = newD; m.signature = null; changed++; }
                for (AbstractInsnNode insn : m.instructions.toArray())
                    if (insn instanceof MethodInsnNode mi && mi.owner.equals(acc) && mi.name.equals("polyplus$extractCamera") && mi.desc.equals(oldD)) {
                        InsnList r = new InsnList();
                        r.add(new InsnNode(SWAP)); r.add(new InsnNode(POP));
                        m.instructions.insertBefore(mi, r);
                        mi.desc = newD; changed++;
                    }
            }
        }
        if (rules.contains("texturetarget")) {
            // texturetarget: 26.2 TextureTarget(String, int, int, boolean useDepth, GpuFormat color) became 26.3
            // TextureTarget(String, int, int, GpuFormat color, GpuFormat depth): depth is D32_FLOAT when useDepth, else
            // null (as 26.3's own targets do). The two arguments are swapped and the boolean turned into the format.
            String tt = "com/mojang/blaze3d/pipeline/TextureTarget";
            String fmt = null;
            for (MethodNode m : node.methods)
                for (AbstractInsnNode insn : m.instructions.toArray())
                    if (insn instanceof MethodInsnNode mi && mi.getOpcode() == INVOKESPECIAL && mi.owner.equals(tt) && mi.name.equals("<init>")
                            && mi.desc.startsWith("(Ljava/lang/String;IIZL") && mi.desc.endsWith(";)V")) {
                        fmt = mi.desc.substring("(Ljava/lang/String;IIZL".length(), mi.desc.length() - 3);
                        InsnList r = new InsnList();
                        r.add(new InsnNode(SWAP));
                        r.add(new MethodInsnNode(INVOKESTATIC, node.name, "webcraft$depthFormat", "(Z)L" + fmt + ";", (node.access & ACC_INTERFACE) != 0));
                        m.instructions.insertBefore(mi, r);
                        mi.desc = "(Ljava/lang/String;IIL" + fmt + ";L" + fmt + ";)V";
                        m.maxStack += 1; changed++;
                    }
            if (fmt != null) {
                MethodNode h = new MethodNode(ASM9, ((node.access & ACC_INTERFACE) != 0 ? ACC_PUBLIC : ACC_PRIVATE) | ACC_STATIC | ACC_SYNTHETIC,
                        "webcraft$depthFormat", "(Z)L" + fmt + ";", null, null);
                LabelNode none = new LabelNode();
                h.instructions.add(new VarInsnNode(ILOAD, 0)); h.instructions.add(new JumpInsnNode(IFEQ, none));
                h.instructions.add(new FieldInsnNode(GETSTATIC, fmt, "D32_FLOAT", "L" + fmt + ";")); h.instructions.add(new InsnNode(ARETURN));
                h.instructions.add(none); h.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
                h.instructions.add(new InsnNode(ACONST_NULL)); h.instructions.add(new InsnNode(ARETURN));
                h.maxStack = 1; h.maxLocals = 1;
                node.methods.add(h);
            }
        }
        if (rules.contains("renderhead")) {
            // renderhead: 26.3 GameRenderer.render() takes no arguments (26.2: render(DeltaTracker, boolean)). The
            // @Inject handler polyplus$renderPlayerPreviews(DeltaTracker, boolean, CallbackInfo) keeps its body; a new
            // handler with the 26.3 shape (CallbackInfo) carries the @Inject and calls it with (null, false, ci). The
            // body never reads the first two arguments.
            for (MethodNode m : new java.util.ArrayList<>(node.methods)) {
                if (!m.name.equals("polyplus$renderPlayerPreviews") || !m.desc.equals("(Lnet/minecraft/client/DeltaTracker;ZLorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")) continue;
                MethodNode h = new MethodNode(ASM9, ACC_PRIVATE, "polyplus$renderPlayerPreviews$webcraft", "(Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V", null, null);
                h.visibleAnnotations = m.visibleAnnotations; h.invisibleAnnotations = m.invisibleAnnotations;
                m.visibleAnnotations = new java.util.ArrayList<>(java.util.List.of(new AnnotationNode("Lorg/spongepowered/asm/mixin/Unique;")));
                m.invisibleAnnotations = null;
                h.instructions.add(new VarInsnNode(ALOAD, 0)); h.instructions.add(new InsnNode(ACONST_NULL)); h.instructions.add(new InsnNode(ICONST_0));
                h.instructions.add(new VarInsnNode(ALOAD, 1));
                h.instructions.add(new MethodInsnNode(INVOKESPECIAL, node.name, m.name, m.desc, false));
                h.instructions.add(new InsnNode(RETURN));
                h.maxStack = 4; h.maxLocals = 2;
                node.methods.add(h); changed++;
            }
        }
        if (rules.contains("optionsscreen") || rules.contains("links")) {
            for (MethodNode m : node.methods)
                for (AbstractInsnNode insn : m.instructions.toArray()) {
                    if (!(insn instanceof MethodInsnNode mi)) continue;
                    // optionsscreen: 26.3 OptionsScreen(Screen, Options) dropped the 26.2 boolean argument.
                    if (rules.contains("optionsscreen") && mi.owner.equals("net/minecraft/client/gui/screens/options/OptionsScreen") && mi.name.equals("<init>")
                            && mi.desc.equals("(Lnet/minecraft/client/gui/screens/Screen;Lnet/minecraft/client/Options;Z)V")) {
                        m.instructions.insertBefore(mi, new InsnNode(POP));
                        mi.desc = "(Lnet/minecraft/client/gui/screens/Screen;Lnet/minecraft/client/Options;)V"; changed++;
                    }
                    // links: 26.3 link screens take java.net.URI where 26.2 took String; convert with URI.create.
                    if (rules.contains("links")) {
                        String uc = "(Ljava/lang/String;)Ljava/net/URI;";
                        if (mi.owner.equals("net/minecraft/client/gui/screens/ConfirmLinkScreen") && mi.name.equals("<init>")
                                && mi.desc.equals("(Lit/unimi/dsi/fastutil/booleans/BooleanConsumer;Ljava/lang/String;Z)V")) {
                            InsnList r = new InsnList();
                            r.add(new InsnNode(SWAP)); r.add(new MethodInsnNode(INVOKESTATIC, "java/net/URI", "create", uc, false)); r.add(new InsnNode(SWAP));
                            m.instructions.insertBefore(mi, r);
                            mi.desc = "(Lit/unimi/dsi/fastutil/booleans/BooleanConsumer;Ljava/net/URI;Z)V"; changed++;
                        } else if ((mi.owner.equals("net/minecraft/client/gui/screens/PrivacyConfirmLinkScreen") && mi.name.equals("<init>")
                                && mi.desc.equals("(Lit/unimi/dsi/fastutil/booleans/BooleanConsumer;Ljava/lang/String;)V"))
                                || (mi.owner.equals("net/minecraft/client/gui/screens/ConfirmLinkScreen") && mi.name.equals("confirmLinkNow")
                                && mi.desc.equals("(Lnet/minecraft/client/gui/screens/Screen;Ljava/lang/String;)V"))) {
                            m.instructions.insertBefore(mi, new MethodInsnNode(INVOKESTATIC, "java/net/URI", "create", uc, false));
                            mi.desc = mi.desc.replace("Ljava/lang/String;)V", "Ljava/net/URI;)V"); changed++;
                        }
                    }
                }
        }
        if (rules.contains("chunkpacket")) changed += chunkPacket(node);
        if (rules.contains("stacking")) changed += stacking(node);
        if (changed == 0) throw new IllegalStateException("nothing rewritten in " + node.name);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok " + node.name + " calls=" + changed);
    }

    static final String CLCPD = "net/minecraft/network/protocol/game/ClientboundLevelChunkPacketData";
    static final String CCC = "net/minecraft/client/multiplayer/ClientChunkCache";

    /**
     * chunkpacket: 26.2 ClientChunkCache.replaceWithPacketData(x, z, FriendlyByteBuf, Map, Consumer) with
     * data.getBlockEntitiesTagsConsumer(x, z) became 26.3 replaceWithPacketData(x, z, ClientboundLevelChunkPacketData).
     * The Consumer argument now carries the packet data itself (helper webcraft$chunkData) and the call goes through
     * webcraft$replaceChunk, which calls the 26.3 method; the buffer and heightmaps arguments are dropped (26.3 reads
     * them from the packet data).
     */
    static int chunkPacket(ClassNode node) {
        boolean itf = (node.access & ACC_INTERFACE) != 0;
        int n = 0;
        for (MethodNode m : node.methods)
            for (AbstractInsnNode insn : m.instructions.toArray()) {
                if (!(insn instanceof MethodInsnNode mi)) continue;
                if (mi.owner.equals(CLCPD) && mi.name.equals("getBlockEntitiesTagsConsumer") && mi.desc.equals("(II)Ljava/util/function/Consumer;")) {
                    m.instructions.set(mi, new MethodInsnNode(INVOKESTATIC, node.name, "webcraft$chunkData", "(L" + CLCPD + ";II)Ljava/lang/Object;", itf)); n++;
                } else if (mi.owner.equals(CCC) && mi.name.equals("replaceWithPacketData")
                        && mi.desc.equals("(IILnet/minecraft/network/FriendlyByteBuf;Ljava/util/Map;Ljava/util/function/Consumer;)Lnet/minecraft/world/level/chunk/LevelChunk;")) {
                    m.instructions.set(mi, new MethodInsnNode(INVOKESTATIC, node.name, "webcraft$replaceChunk",
                            "(L" + CCC + ";IILnet/minecraft/network/FriendlyByteBuf;Ljava/util/Map;Ljava/lang/Object;)Lnet/minecraft/world/level/chunk/LevelChunk;", itf)); n++;
                }
            }
        if (n == 0) return 0;
        int acc = (itf ? ACC_PUBLIC : ACC_PRIVATE) | ACC_STATIC | ACC_SYNTHETIC;
        MethodNode a = new MethodNode(ASM9, acc, "webcraft$chunkData", "(L" + CLCPD + ";II)Ljava/lang/Object;", null, null);
        a.instructions.add(new VarInsnNode(ALOAD, 0)); a.instructions.add(new InsnNode(ARETURN));
        a.maxStack = 1; a.maxLocals = 3;
        MethodNode b = new MethodNode(ASM9, acc, "webcraft$replaceChunk",
                "(L" + CCC + ";IILnet/minecraft/network/FriendlyByteBuf;Ljava/util/Map;Ljava/lang/Object;)Lnet/minecraft/world/level/chunk/LevelChunk;", null, null);
        b.instructions.add(new VarInsnNode(ALOAD, 0)); b.instructions.add(new VarInsnNode(ILOAD, 1)); b.instructions.add(new VarInsnNode(ILOAD, 2));
        b.instructions.add(new VarInsnNode(ALOAD, 5)); b.instructions.add(new TypeInsnNode(CHECKCAST, CLCPD));
        b.instructions.add(new MethodInsnNode(INVOKEVIRTUAL, CCC, "replaceWithPacketData", "(IIL" + CLCPD + ";)Lnet/minecraft/world/level/chunk/LevelChunk;", false));
        b.instructions.add(new InsnNode(ARETURN));
        b.maxStack = 4; b.maxLocals = 6;
        node.methods.add(a); node.methods.add(b);
        return n;
    }

    static final String SGRS = "org/polyfrost/compose/minecraft/render/blaze/StackingGuiRenderState";

    /**
     * stacking: PolyCompose casts GuiGraphicsExtractor.guiRenderState to its mixin interface StackingGuiRenderState
     * (render.Mixin_GuiRenderStateStacking). Webcraft's GuiRenderState instances do not carry that interface, so the
     * cast threw ClassCastException and every overlay/screen frame with Compose content failed. The cast now yields
     * null when the interface is missing and setStacking() on null is skipped; stacking only merges draw nodes.
     */
    static int stacking(ClassNode node) {
        boolean itf = (node.access & ACC_INTERFACE) != 0;
        int n = 0;
        for (MethodNode m : node.methods) {
            for (AbstractInsnNode insn : m.instructions.toArray()) {
                if (insn instanceof TypeInsnNode t && t.getOpcode() == CHECKCAST && t.desc.equals(SGRS)) {
                    m.instructions.set(t, new MethodInsnNode(INVOKESTATIC, node.name, "webcraft$asStacking", "(Ljava/lang/Object;)L" + SGRS + ";", itf)); n++;
                } else if (insn instanceof MethodInsnNode mi && mi.owner.equals(SGRS) && mi.name.equals("polycompose$setStacking") && mi.getOpcode() == INVOKEINTERFACE) {
                    m.instructions.set(mi, new MethodInsnNode(INVOKESTATIC, node.name, "webcraft$setStacking", "(L" + SGRS + ";Z)V", itf)); n++;
                }
            }
        }
        if (n == 0) return 0;
        int acc = (itf ? ACC_PUBLIC : ACC_PRIVATE) | ACC_STATIC | ACC_SYNTHETIC;
        MethodNode as = new MethodNode(ASM9, acc, "webcraft$asStacking", "(Ljava/lang/Object;)L" + SGRS + ";", null, null);
        LabelNode no = new LabelNode();
        as.instructions.add(new VarInsnNode(ALOAD, 0));
        as.instructions.add(new TypeInsnNode(INSTANCEOF, SGRS));
        as.instructions.add(new JumpInsnNode(IFEQ, no));
        as.instructions.add(new VarInsnNode(ALOAD, 0));
        as.instructions.add(new TypeInsnNode(CHECKCAST, SGRS));
        as.instructions.add(new InsnNode(ARETURN));
        as.instructions.add(no);
        as.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
        as.instructions.add(new InsnNode(ACONST_NULL));
        as.instructions.add(new InsnNode(ARETURN));
        as.maxStack = 1; as.maxLocals = 1;
        MethodNode set = new MethodNode(ASM9, acc, "webcraft$setStacking", "(L" + SGRS + ";Z)V", null, null);
        LabelNode skip = new LabelNode();
        set.instructions.add(new VarInsnNode(ALOAD, 0));
        set.instructions.add(new JumpInsnNode(IFNULL, skip));
        set.instructions.add(new VarInsnNode(ALOAD, 0));
        set.instructions.add(new VarInsnNode(ILOAD, 1));
        set.instructions.add(new MethodInsnNode(INVOKEINTERFACE, SGRS, "polycompose$setStacking", "(Z)V", true));
        set.instructions.add(skip);
        set.instructions.add(new FrameNode(F_SAME, 0, null, 0, null));
        set.instructions.add(new InsnNode(RETURN));
        set.maxStack = 2; set.maxLocals = 2;
        node.methods.add(as); node.methods.add(set);
        return n;
    }
}
