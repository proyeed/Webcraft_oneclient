import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/**
 * Removes named injector handler methods from a mixin class, so only that one injection is skipped and the rest of
 * the mixin still applies (no "left out" error). Usage: PortRemoveInjector in.class out.class name1,name2
 *
 * Used for PolyPlus 2.4.1 lobby.MixinInitialScreens.polyplus$keepAccessibilityOnCard (@ModifyExpressionValue in
 * Gui.addInitialScreens): with it applied, Webcraft runs Mojang's addInitialScreens body as mod code, whose
 * Minecraft.multiplayerBan() call is refused ("SecurityException: ... multiplayerBan is not for mods"). That aborted
 * Gui.buildInitialScreens, so the title screen (and PolyPlus's lobby, which replaces it) never opened. The handler only
 * hides vanilla's accessibility onboarding while PolyPlus's own startup card shows it.
 */
public class PortRemoveInjector implements Opcodes {
    public static void main(String[] args) throws Exception {
        ClassNode node = new ClassNode(ASM9);
        new ClassReader(Files.readAllBytes(Path.of(args[0]))).accept(node, 0);
        Set<String> names = new HashSet<>(Arrays.asList(args[2].split(",")));
        int before = node.methods.size();
        node.methods.removeIf(m -> names.contains(m.name));
        int removed = before - node.methods.size();
        if (removed != names.size()) throw new IllegalStateException("removed=" + removed);
        ClassWriter w = new ClassWriter(0);
        node.accept(w);
        Files.write(Path.of(args[1]), w.toByteArray());
        System.out.println("ok " + node.name + " removed=" + removed);
    }
}
