// L1 offline replay, part 1 (JVM): Mojang's real 26.3 PathfindingContext constructor vs the same constructor with
// Lithium 0.25.3's two real WrapOperation handlers woven in, called the way Lithium's BlockStateBaseMixin calls it:
// new PathfindingContext(view, null).
//
// The weave follows what Mixin does for @WrapOperation: the call `mob.level()` / `mob.blockPosition()` becomes
// `this.wrapOperation$...(mob, (Operation) args -> ((Mob) args[0]).level())`, and the handler bodies are copied byte for
// byte from Lithium's PathfindingContextMixin.class. It is written by this tool, not by Sponge Mixin, so it shows what the
// woven constructor does on a JVM, not Mixin's exact bytes.
// shortcut: hand-made weave instead of Sponge Mixin's; upgrade by running Fabric's Mixin offline if the exact bytes matter.
//
// usage: java -cp <engine-all;libs...> L1Replay.java <engine-all dir> <PathfindingContextMixin.class> <out dir>
import java.lang.classfile.*;
import java.lang.classfile.instruction.InvokeInstruction;
import java.lang.constant.*;
import java.lang.invoke.LambdaMetafactory;
import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;

public class L1Replay {
    static final String PC = "net/minecraft/world/level/pathfinder/PathfindingContext";
    static final ClassDesc MOB = ClassDesc.ofInternalName("net/minecraft/world/entity/Mob");
    static final ClassDesc OP = ClassDesc.ofInternalName("com/llamalad7/mixinextras/injector/wrapoperation/Operation");
    static final ClassDesc OBJ = ConstantDescs.CD_Object, OBJA = OBJ.arrayType();
    static final ClassDesc THIS = ClassDesc.ofInternalName(PC);

    public static void main(String[] a) throws Exception {
        Path eng = Path.of(a[0]), mixinFile = Path.of(a[1]), out = Path.of(a[2]);
        byte[] plain = Files.readAllBytes(eng.resolve(PC + ".class"));
        byte[] mixin = Files.readAllBytes(mixinFile);
        ClassLoader app = L1Replay.class.getClassLoader();
        ClassFile cf = ClassFile.of(ClassFile.ClassHierarchyResolverOption.of(
            ClassHierarchyResolver.ofClassLoading(app).orElse(ClassHierarchyResolver.defaultResolver())));
        ClassModel pm = cf.parse(plain), mm = cf.parse(mixin);
        Map<String, MethodModel> handlers = new HashMap<>();
        for (MethodModel m : mm.methods()) handlers.put(m.methodName().stringValue(), m);
        String hW = "wrapOperation$zzz000$lithium$getWorldIfNonNull", hB = "wrapOperation$zzz000$lithium$getBlockPosIfNonNull";
        MethodTypeDesc tW = MethodTypeDesc.of(ClassDesc.ofInternalName("net/minecraft/world/level/Level"), MOB, OP);
        MethodTypeDesc tB = MethodTypeDesc.of(ClassDesc.ofInternalName("net/minecraft/core/BlockPos"), MOB, OP);
        MethodTypeDesc sam = MethodTypeDesc.of(OBJ, OBJA);
        DirectMethodHandleDesc lmf = MethodHandleDesc.ofMethod(DirectMethodHandleDesc.Kind.STATIC,
            ClassDesc.of("java.lang.invoke.LambdaMetafactory"), "metafactory",
            MethodTypeDesc.of(ConstantDescs.CD_CallSite, ConstantDescs.CD_MethodHandles_Lookup, ConstantDescs.CD_String,
                ConstantDescs.CD_MethodType, ConstantDescs.CD_MethodType, ConstantDescs.CD_MethodHandle, ConstantDescs.CD_MethodType));
        int[] sites = {0};
        ClassTransform weaveCtor = (cb, ce) -> {
            if (ce instanceof MethodModel m && m.methodName().stringValue().equals("<init>")) {
                cb.transformMethod(m, (mb, me) -> {
                    if (me instanceof CodeModel code) {
                        mb.transformCode(code, (b, e) -> {
                            if (e instanceof InvokeInstruction ii && ii.owner().asInternalName().equals("net/minecraft/world/entity/Mob")
                                && (ii.name().stringValue().equals("level") || ii.name().stringValue().equals("blockPosition"))) {
                                boolean lvl = ii.name().stringValue().equals("level");
                                int tmp = b.allocateLocal(TypeKind.REFERENCE);
                                b.astore(tmp).aload(0).aload(tmp);
                                b.invokedynamic(DynamicCallSiteDesc.of(lmf, "call", MethodTypeDesc.of(OP),
                                    sam, MethodHandleDesc.ofMethod(DirectMethodHandleDesc.Kind.STATIC, THIS,
                                        lvl ? "lambda$l1$level" : "lambda$l1$blockPosition", sam), sam));
                                b.invokevirtual(THIS, lvl ? hW : hB, lvl ? tW : tB);
                                sites[0]++;
                            } else b.with(e);
                        });
                    } else mb.with(me);
                });
            } else cb.with(ce);
        };
        byte[] woven = cf.transformClass(pm, weaveCtor.andThen(ClassTransform.endHandler(cb -> {
            // the two handlers, bodies copied from Lithium's PathfindingContextMixin.class
            for (String[] h : new String[][]{{"getWorldIfNonNull", hW}, {"getBlockPosIfNonNull", hB}}) {
                MethodModel src = handlers.get(h[0]);
                cb.withMethod(h[1], src.methodTypeSymbol(), ClassFile.ACC_PRIVATE, mb -> {
                    CodeModel c = src.code().orElseThrow();
                    mb.withCode(b -> { for (CodeElement e : c) b.with(e); });
                });
            }
            for (String[] l : new String[][]{{"lambda$l1$level", "level", "net/minecraft/world/level/Level"},
                                             {"lambda$l1$blockPosition", "blockPosition", "net/minecraft/core/BlockPos"}}) {
                cb.withMethod(l[0], sam, ClassFile.ACC_PRIVATE | ClassFile.ACC_STATIC | ClassFile.ACC_SYNTHETIC, mb -> mb.withCode(b ->
                    b.aload(0).iconst_0().aaload().checkcast(MOB)
                     .invokevirtual(MOB, l[1], MethodTypeDesc.of(ClassDesc.ofInternalName(l[2]))).areturn()));
            }
        })));
        Files.createDirectories(out.resolve(PC).getParent());
        Files.write(out.resolve("woven-PathfindingContext.class"), woven);
        Files.write(out.resolve("plain-PathfindingContext.class"), plain);
        System.out.println("weave: " + sites[0] + " call site(s) wrapped in <init>, woven class " + woven.length + " bytes (plain " + plain.length + ")");

        // run both, each in its own loader so the woven class is the one defined for PathfindingContext
        for (String which : new String[]{"plain (Mojang, what Webcraft runs today)", "woven (Lithium's handlers in the ctor)"}) {
            byte[] bytes = which.startsWith("plain") ? plain : woven;
            ClassLoader l = new ClassLoader(app) {
                Class<?> mine;
                @Override protected Class<?> loadClass(String n, boolean r) throws ClassNotFoundException {
                    if (n.equals(PC.replace('/', '.'))) { synchronized (this) { if (mine == null) mine = defineClass(n, bytes, 0, bytes.length); return mine; } }
                    return super.loadClass(n, r);
                }
            };
            Class<?> k = l.loadClass(PC.replace('/', '.'));
            Constructor<?> ctor = k.getConstructor(l.loadClass("net.minecraft.world.level.CollisionGetter"), l.loadClass("net.minecraft.world.entity.Mob"));
            Class<?> cg = l.loadClass("net.minecraft.world.level.CollisionGetter");
            Object view = java.lang.reflect.Proxy.newProxyInstance(l, new Class<?>[]{cg}, (p, m, x) -> m.getName().equals("toString") ? "SingleBlockView-stand-in" : null);
            int npe = 0, ok = 0; Object last = null; long t0 = System.nanoTime(); String first = null;
            for (int i = 0; i < 28000; i++) {
                try { last = ctor.newInstance(view, null); ok++; }
                catch (InvocationTargetException e) { if (e.getCause() instanceof NullPointerException) { npe++; if (first == null) first = e.getCause().getMessage(); } else throw e; }
            }
            long ms = (System.nanoTime() - t0) / 1_000_000;
            System.out.println(which + ": 28000 calls new PathfindingContext(view, null mob): completed=" + ok + " NPE=" + npe + " (" + ms + " ms on this JVM)");
            if (first != null) System.out.println("  first NPE: " + first);
            if (last != null) for (String f : new String[]{"level", "cache", "mobPosition", "mutablePos"}) {
                Field fd = k.getDeclaredField(f); fd.setAccessible(true);
                Object v = fd.get(last);
                System.out.println("  field " + f + " = " + (v == null ? "null" : v == view ? "the view passed in" : v.getClass().getSimpleName()));
            }
        }
    }
}
