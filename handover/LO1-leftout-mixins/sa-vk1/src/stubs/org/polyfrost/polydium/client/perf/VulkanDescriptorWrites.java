package org.polyfrost.polydium.client.perf;
// compile-only stub: the real C6-relocated class has these signatures after gpu-relocations.json (blaze3d -> renderpearl)
public final class VulkanDescriptorWrites {
    public static boolean closed(com.mojang.renderpearl.api.textures.GpuTextureView v) { throw new AssertionError(); }
    public static long writes(org.lwjgl.system.MemoryStack s, int n) { throw new AssertionError(); }
    public static long write(long writes, int i) { throw new AssertionError(); }
    public static void uniformBuffer(org.lwjgl.system.MemoryStack s, long w, com.mojang.renderpearl.api.buffers.GpuBufferSlice b) { throw new AssertionError(); }
    public static void imageSampler(org.lwjgl.system.MemoryStack s, long w, long sampler, long view) { throw new AssertionError(); }
    public static void texelBuffer(org.lwjgl.system.MemoryStack s, long w, com.mojang.renderpearl.api.buffers.GpuBufferSlice b, int format,
            com.mojang.renderpearl.backend.vulkan.VulkanDevice d, com.mojang.renderpearl.backend.vulkan.VulkanCommandEncoder e) { throw new AssertionError(); }
    public static void push(org.lwjgl.vulkan.VkCommandBuffer c, long layout, int n, long writes) { throw new AssertionError(); }
}
