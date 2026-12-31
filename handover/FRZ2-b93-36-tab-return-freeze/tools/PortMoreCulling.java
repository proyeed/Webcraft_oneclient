// FRZ2: port of More Culling 1.9.2 BlockStateBase_cullShapeMixin for Webcraft's 26.3 BlockStateBase.
// Webcraft's port of BlockStateBase.initCache() fills occlusionShapesByFace lazily (web263LazyCache, pending bit 8):
// the array is built the first time getFaceOcclusionShape(Direction) is called. On a desktop PC initCache() builds it
// at once. More Culling's moreculling$initCustomCullingShape() copies the @Shadow field directly, so on Webcraft it copied
// null and moreculling$getFaceCullingShape threw "Array access on null" during section tessellation.
// The port adds, at the start of moreculling$initCustomCullingShape(), one call of the public 26.3 API
//   this.asState().getFaceOcclusionShape(Direction.DOWN)   (result dropped)
// which runs Webcraft's pending web263InitOcclusionFaces() exactly once, so the field holds the same array as on a PC
// when the mod reads it. Nothing else in the class changes.
// usage: java -cp asm.jar;asm-tree.jar;. PortMoreCulling <in.class> <out.class>
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
import java.nio.file.*;

public class PortMoreCulling {
    public static void main(String[] a) throws Exception {
        byte[] in = Files.readAllBytes(Path.of(a[0]));
        ClassNode cn = new ClassNode();
        new ClassReader(in).accept(cn, 0);
        String owner = "ca/fxco/moreculling/mixin/models/cullshape/BlockStateBase_cullShapeMixin";
        if (!cn.name.equals(owner)) throw new IllegalStateException("not the mixin: " + cn.name);
        int done = 0;
        for (MethodNode m : cn.methods) {
            if (!m.name.equals("moreculling$initCustomCullingShape") || !m.desc.equals("()V")) continue;
            InsnList pre = new InsnList();
            pre.add(new VarInsnNode(Opcodes.ALOAD, 0));
            pre.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL, owner, "asState", "()Lnet/minecraft/world/level/block/state/BlockState;", false));
            pre.add(new FieldInsnNode(Opcodes.GETSTATIC, "net/minecraft/core/Direction", "DOWN", "Lnet/minecraft/core/Direction;"));
            pre.add(new MethodInsnNode(Opcodes.INVOKEVIRTUAL, "net/minecraft/world/level/block/state/BlockState", "getFaceOcclusionShape",
                    "(Lnet/minecraft/core/Direction;)Lnet/minecraft/world/phys/shapes/VoxelShape;", false));
            pre.add(new InsnNode(Opcodes.POP));
            m.instructions.insert(pre);
            m.maxStack = Math.max(m.maxStack, 2);
            done++;
        }
        if (done != 1) throw new IllegalStateException("moreculling$initCustomCullingShape found " + done + " times");
        ClassWriter cw = new ClassWriter(0); // frames unchanged: the insert is straight-line code at offset 0 with an empty stack after it
        cn.accept(cw);
        Files.write(Path.of(a[1]), cw.toByteArray());
        System.out.println("ported " + a[0] + " -> " + a[1] + " (" + in.length + " -> " + cw.toByteArray().length + " bytes)");
    }
}
