import java.lang.reflect.*;
import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;

/** MIX2 offline test of the ported MixinSkipFirstMainClear handler (the real ported bytes, run on a plain JVM).
 *  The test loads the port with ACC_ABSTRACT cleared (test only) so it can be allocated, gives it a real 26.3
 *  GameRenderState (beta.93 engine class), and calls polydium$skipClearBeforeLevel with an Operation that counts.
 *  MainClearCompat is Polydium's own class; FabricLoader / IrisApi are test stubs driven by system properties.
 *  usage: java -Dmix2.iris=<true|false> -Dmix2.pack=<true|false> -cp ... SkipClearTest <ported MixinSkipFirstMainClear.class> */
public class SkipClearTest {
    public static void main(String[] a) throws Exception {
        byte[] b = Files.readAllBytes(Paths.get(a[0]));
        ClassNode n = new ClassNode(); new ClassReader(b).accept(n, 0); n.access &= ~Opcodes.ACC_ABSTRACT;
        ClassWriter w = new ClassWriter(0); n.accept(w); byte[] t = w.toByteArray();
        ClassLoader parent = SkipClearTest.class.getClassLoader();
        ClassLoader cl = new ClassLoader(parent) { { defineClass(n.name.replace('/', '.'), t, 0, t.length); } };
        Class<?> mx = Class.forName(n.name.replace('/', '.'), true, cl);
        Object inst = mx.getConstructor().newInstance();
        Class<?> grsC = Class.forName("net.minecraft.client.renderer.state.GameRenderState", false, parent);
        Object grs = unsafe().allocateInstance(grsC);
        Field gf = mx.getDeclaredField("gameRenderState"); gf.setAccessible(true); gf.set(inst, grs);
        Field srl = grsC.getField("shouldRenderLevel");
        Class<?> opC = Class.forName("com.llamalad7.mixinextras.injector.wrapoperation.Operation", false, parent);
        int[] calls = {0}; Object[][] lastArgs = {null};
        Object op = Proxy.newProxyInstance(parent, new Class<?>[]{opC}, (p, m, args) -> {
            if (m.getName().equals("call")) { calls[0]++; lastArgs[0] = (Object[]) args[0]; return null; }
            return m.getName().equals("hashCode") ? 0 : m.getName().equals("equals") ? false : "op"; });
        Method h = null; for (Method m : mx.getDeclaredMethods()) if (m.getName().equals("polydium$skipClearBeforeLevel")) h = m;
        h.setAccessible(true);
        boolean iris = Boolean.getBoolean("mix2.iris"), pack = Boolean.getBoolean("mix2.pack");
        int fail = 0;
        for (boolean renderLevel : new boolean[]{false, true}) {
            srl.setBoolean(grs, renderLevel); calls[0] = 0; lastArgs[0] = null;
            Object enc = "encoder", col = "colorTex", clr = "clearColor", dep = "depthTex";
            // handler params: (CommandEncoder, GpuTexture, Vector4fc, GpuTexture, double, Operation); proxies stand in for the GPU objects
            Object[] args = {proxy(h.getParameterTypes()[0]), proxy(h.getParameterTypes()[1]), proxy(h.getParameterTypes()[2]), proxy(h.getParameterTypes()[3]), 1.0d, op};
            h.invoke(inst, args);
            boolean expectSkip = renderLevel && !(iris && pack);
            boolean skipped = calls[0] == 0;
            boolean argsOk = skipped || (lastArgs[0].length == 5 && lastArgs[0][0] == args[0] && lastArgs[0][1] == args[1] && lastArgs[0][2] == args[2] && lastArgs[0][3] == args[3] && Double.valueOf(1.0d).equals(lastArgs[0][4]));
            boolean ok = skipped == expectSkip && argsOk && calls[0] <= 1;
            if (!ok) fail++;
            System.out.println((ok ? "PASS" : "FAIL") + "  iris=" + iris + " packInUse=" + pack + " shouldRenderLevel=" + renderLevel
                + " -> " + (skipped ? "first main clear skipped" : "original clear called x" + calls[0] + (argsOk ? " with the same 5 args" : " with WRONG args"))
                + " (expected " + (expectSkip ? "skip" : "clear") + ")");
        }
        System.out.println(fail == 0 ? "ALL PASS" : fail + " FAILED"); System.exit(fail == 0 ? 0 : 1);
    }
    static Object proxy(Class<?> c) {
        if (!c.isInterface()) return null; // GpuTexture is an abstract class in 26.3: forwarded as null
        return Proxy.newProxyInstance(c.getClassLoader(), new Class<?>[]{c}, (p, m, x) -> m.getName().equals("hashCode") ? System.identityHashCode(p) : m.getName().equals("equals") ? p == x[0] : null);
    }
    static sun.misc.Unsafe unsafe() throws Exception { Field f = sun.misc.Unsafe.class.getDeclaredField("theUnsafe"); f.setAccessible(true); return (sun.misc.Unsafe) f.get(null); }
}
