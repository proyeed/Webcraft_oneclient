import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * PolyPlus 2.4.1 lobby.MixinInitialScreens.polyplus$keepAccessibilityOnCard: a @ModifyExpressionValue on the
 * Options.onboardAccessibility read inside Gui.addInitialScreens (hides vanilla's accessibility onboarding while
 * PolyPlus's startup card shows its own). Transforming addInitialScreens makes Webcraft run Mojang's body for it as
 * mod code, and that body's Minecraft.multiplayerBan() call is refused ("is not for mods"), so the title screen and
 * the PolyPlus lobby never opened.
 * Same behaviour, other hook: two @Inject handlers on Gui.buildInitialScreens (which calls addInitialScreens
 * synchronously). At HEAD, when the flag is set and StartupAccessibility.replacesVanilla(), the flag is cleared; at
 * RETURN it is restored. addInitialScreens keeps Webcraft's own body. The original handler is removed.
 * Usage: PortInitialScreens in.class out.class
 */
public class PortInitialScreens implements Opcodes {
    static final String CIR = "org/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable";
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        if (!node.methods.removeIf(m -> m.name.equals("polyplus$keepAccessibilityOnCard"))) throw new IllegalStateException("handler not found");
        FieldNode f = new FieldNode(ACC_PRIVATE | ACC_STATIC, "polyplus$webcraftMaskedOnboarding", "Z", null, null);
        f.visibleAnnotations = new ArrayList<>(List.of(new AnnotationNode("Lorg/spongepowered/asm/mixin/Unique;")));
        node.fields.add(f);
        String hdesc = "(Lnet/minecraft/client/GameLoadCookie;L" + CIR + ";)V";
        // HEAD
        MethodNode head = handler("polyplus$webcraftMaskOnboarding", hdesc, "HEAD");
        InsnList i = head.instructions;
        LabelNode skip = new LabelNode();
        options(i); i.add(new FieldInsnNode(GETFIELD, "net/minecraft/client/Options", "onboardAccessibility", "Z")); i.add(new JumpInsnNode(IFEQ, skip));
        i.add(new MethodInsnNode(INVOKESTATIC, "org/polyfrost/polyplus/client/gui/lobbyshell/StartupAccessibility", "replacesVanilla", "()Z", false));
        i.add(new JumpInsnNode(IFEQ, skip));
        options(i); i.add(new InsnNode(ICONST_0)); i.add(new FieldInsnNode(PUTFIELD, "net/minecraft/client/Options", "onboardAccessibility", "Z"));
        i.add(new InsnNode(ICONST_1)); i.add(new FieldInsnNode(PUTSTATIC, node.name, f.name, "Z"));
        i.add(skip); i.add(new FrameNode(F_SAME, 0, null, 0, null));
        i.add(new InsnNode(RETURN));
        head.maxStack = 2; head.maxLocals = 3;
        // RETURN
        MethodNode ret = handler("polyplus$webcraftRestoreOnboarding", hdesc, "RETURN");
        i = ret.instructions;
        LabelNode none = new LabelNode();
        i.add(new FieldInsnNode(GETSTATIC, node.name, f.name, "Z")); i.add(new JumpInsnNode(IFEQ, none));
        options(i); i.add(new InsnNode(ICONST_1)); i.add(new FieldInsnNode(PUTFIELD, "net/minecraft/client/Options", "onboardAccessibility", "Z"));
        i.add(new InsnNode(ICONST_0)); i.add(new FieldInsnNode(PUTSTATIC, node.name, f.name, "Z"));
        i.add(none); i.add(new FrameNode(F_SAME, 0, null, 0, null));
        i.add(new InsnNode(RETURN));
        ret.maxStack = 2; ret.maxLocals = 3;
        node.methods.add(head); node.methods.add(ret);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok MixinInitialScreens: onboarding mask moved to Gui.buildInitialScreens HEAD/RETURN");
    }
    static void options(InsnList i) {
        i.add(new MethodInsnNode(INVOKESTATIC, "net/minecraft/client/Minecraft", "getInstance", "()Lnet/minecraft/client/Minecraft;", false));
        i.add(new FieldInsnNode(GETFIELD, "net/minecraft/client/Minecraft", "options", "Lnet/minecraft/client/Options;"));
    }
    static MethodNode handler(String name, String desc, String at) {
        MethodNode m = new MethodNode(ASM9, ACC_PRIVATE, name, desc, null, null);
        AnnotationNode inj = new AnnotationNode("Lorg/spongepowered/asm/mixin/injection/Inject;");
        AnnotationNode a = new AnnotationNode("Lorg/spongepowered/asm/mixin/injection/At;");
        a.values = new ArrayList<>(List.of("value", at));
        inj.values = new ArrayList<>(List.of("method", new ArrayList<>(List.of("buildInitialScreens")), "at", new ArrayList<>(List.of(a))));
        m.visibleAnnotations = new ArrayList<>(List.of(inj));
        return m;
    }
}
