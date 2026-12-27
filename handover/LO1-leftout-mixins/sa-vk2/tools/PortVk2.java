import java.nio.file.*;
import java.util.*;
import org.objectweb.asm.*;
import org.objectweb.asm.commons.*;
import org.objectweb.asm.tree.*;

/** sa-vk2: build the ported Polydium vulkan mixins from C6's relocated bytes (reloc/) plus javac output (out/).
 *  usage: java -cp asm;asm-tree;asm-commons;. PortVk2 <sa-vk2 dir> */
public class PortVk2 {
    static final String PKG = "org/polyfrost/polydium/mixin/client/perf/vulkan/";
    static ClassNode read(Path p) throws Exception { ClassNode n = new ClassNode(); new ClassReader(Files.readAllBytes(p)).accept(n, 0); return n; }
    static byte[] write(ClassNode n) { ClassWriter w = new ClassWriter(ClassWriter.COMPUTE_MAXS); n.accept(w); return w.toByteArray(); }
    static MethodNode m(ClassNode c, String name) { for (MethodNode x : c.methods) if (x.name.equals(name)) return x; throw new RuntimeException("no " + name + " in " + c.name); }
    static void replace(ClassNode dst, ClassNode src, String... names) {
        for (String nm : names) { MethodNode s = m(src, nm); int i = dst.methods.indexOf(m(dst, nm)); dst.methods.set(i, s); }
    }
    public static void main(String[] a) throws Exception {
        Path d = Paths.get(a[0]), rel = d.resolve("reloc"), out = d.resolve("out/" + PKG), dst = d.resolve("ported");
        Files.createDirectories(dst);
        // 1. TransientHeapPlacement: handler arg Object -> the 26.3 parameter type of freeVulkanBlock
        { ClassNode c = read(rel.resolve("MixinTransientHeapPlacement.class"));
          MethodNode h = m(c, "polydium$forgetFreedBlock");
          String va = "Lcom/mojang/renderpearl/backend/vulkan/VulkanTransientMemory$VulkanAllocation;";
          h.desc = "(" + va + "Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V"; h.signature = null;
          if (h.localVariables != null) for (LocalVariableNode lv : h.localVariables) if (lv.index == 1) { lv.desc = va; lv.signature = null; }
          boolean has = false; for (InnerClassNode ic : c.innerClasses) if (ic.name.equals("com/mojang/renderpearl/backend/vulkan/VulkanTransientMemory$VulkanAllocation")) has = true;
          if (!has) c.innerClasses.add(new InnerClassNode("com/mojang/renderpearl/backend/vulkan/VulkanTransientMemory$VulkanAllocation", "com/mojang/renderpearl/backend/vulkan/VulkanTransientMemory", "VulkanAllocation", Opcodes.ACC_FINAL | Opcodes.ACC_STATIC));
          Files.write(dst.resolve("MixinTransientHeapPlacement.class"), write(c)); }
        // 2. BlitLayout: 26.2 blaze3d API names -> 26.3 renderpearl names (the class-level part of the move C6 did not scope)
        { ClassNode c = read(rel.resolve("MixinVulkanBlitLayout.class"));
          Map<String, String> map = new HashMap<>();
          map.put("com/mojang/blaze3d/systems/CommandEncoderBackend", "com/mojang/renderpearl/backend/api/CommandEncoderBackend");
          map.put("com/mojang/blaze3d/textures/GpuTextureView", "com/mojang/renderpearl/api/textures/GpuTextureView");
          map.put("com/mojang/blaze3d/textures/GpuTexture", "com/mojang/renderpearl/api/textures/GpuTexture");
          ClassNode n = new ClassNode(); c.accept(new ClassRemapper(n, new SimpleRemapper(map)));
          Files.write(dst.resolve("MixinVulkanBlitLayout.class"), write(n)); }
        // 3. SampledAttachment: bindTexture -> setUniform(int, Object) with TextureViewAndSampler
        { ClassNode c = read(rel.resolve("MixinVulkanSampledAttachment.class")), s = read(out.resolve("MixinVulkanSampledAttachment.class"));
          replace(c, s, "polydium$checkSampledAttachment");
          Files.write(dst.resolve("MixinVulkanSampledAttachment.class"), write(c)); }
        // 4. CheckpointsOff: both handlers onto 26.3 createDevice(GpuDebugOptions)
        { ClassNode c = read(rel.resolve("MixinVulkanCheckpointsOff.class")), s = read(out.resolve("MixinVulkanCheckpointsOff.class"));
          replace(c, s, "polydium$hideCheckpointExtensions", "polydium$requireSync2");
          Files.write(dst.resolve("MixinVulkanCheckpointsOff.class"), write(c)); }
        // 5. LegacyFeatures: every member except the constructor comes from the 26.3 source (the 26.2 shadows do not exist in 26.3)
        { ClassNode c = read(rel.resolve("MixinVulkanLegacyFeatures.class")), s = read(out.resolve("MixinVulkanLegacyFeatures.class"));
          MethodNode init = m(c, "<init>");
          c.fields = s.fields; c.methods = new ArrayList<>(); c.methods.add(init);
          for (MethodNode x : s.methods) if (!x.name.equals("<init>")) c.methods.add(x);
          c.signature = s.signature;
          Files.write(dst.resolve("MixinVulkanLegacyFeatures.class"), write(c)); }
        System.out.println("ported 5 classes");
    }
}
