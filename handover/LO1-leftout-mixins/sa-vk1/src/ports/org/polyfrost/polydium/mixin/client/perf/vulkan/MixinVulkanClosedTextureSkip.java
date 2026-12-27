package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import com.mojang.renderpearl.api.pipeline.BindGroupLayout;
import com.mojang.renderpearl.api.pipeline.UniformType;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPass;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPipeline;
import com.mojang.renderpearl.util.TextureViewAndSampler;
import it.unimi.dsi.fastutil.objects.ReferenceList;
import java.util.List;
import org.lwjgl.vulkan.VkCommandBuffer;
import org.polyfrost.polydium.client.perf.VulkanDescriptorWrites;
import org.polyfrost.polydium.client.perf.VulkanDynamicState;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/** 26.3 port: 26.2 kept sampled textures in HashMap<String,TextureViewAndSampler> textures and the layout in
 *  VulkanBindGroupLayout.entries(); 26.3 keeps every descriptor by binding slot in ReferenceList<Object> uniforms,
 *  described by VulkanRenderPipeline.uniforms() (BindGroupLayout.UniformDescription). SAMPLED_IMAGE -> COMBINED_IMAGE_SAMPLER. */
@Mixin(VulkanRenderPass.class)
public abstract class MixinVulkanClosedTextureSkip {
    @Shadow private boolean anyDescriptorDirty;
    @Shadow protected VulkanRenderPipeline pipeline;
    @Shadow @Final protected ReferenceList<Object> uniforms;
    @Unique private boolean polydium$skipDraw;

    @WrapWithCondition(method = {"drawIndexed(IIIII)V", "multiDrawIndexed(Ljava/nio/IntBuffer;III)V", "drawIndexedIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V", "draw(IIII)V", "multiDraw(Ljava/nio/IntBuffer;III)V", "drawIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V"},
        at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanRenderPass;pushDescriptors()V"))
    private boolean polydium$refuseClosedTextures(VulkanRenderPass self) {
        polydium$skipDraw = anyDescriptorDirty && polydium$samplesClosedTexture();
        if (polydium$skipDraw) VulkanDynamicState.forgetDescriptors();
        return !polydium$skipDraw;
    }

    @Unique
    private boolean polydium$samplesClosedTexture() {
        List<BindGroupLayout.UniformDescription> entries = pipeline.uniforms();
        for (int i = 0; i < entries.size(); i++) {
            if (entries.get(i).type() == UniformType.COMBINED_IMAGE_SAMPLER
                    && uniforms.get(i) instanceof TextureViewAndSampler t && VulkanDescriptorWrites.closed(t.view())) return true;
        }
        return false;
    }

    @WrapWithCondition(method = "drawIndexed(IIIII)V", at = @At(value = "INVOKE", target = "Lorg/lwjgl/vulkan/VK12;vkCmdDrawIndexed(Lorg/lwjgl/vulkan/VkCommandBuffer;IIIII)V"))
    private boolean polydium$drawIndexed(VkCommandBuffer c, int a, int b, int d, int e, int f) { return !polydium$skipDraw; }

    @WrapWithCondition(method = "multiDrawIndexed(Ljava/nio/IntBuffer;III)V", at = @At(value = "INVOKE", target = "Lorg/lwjgl/vulkan/EXTMultiDraw;nvkCmdDrawMultiIndexedEXT(Lorg/lwjgl/vulkan/VkCommandBuffer;IJIIIJ)V"))
    private boolean polydium$multiDrawIndexed(VkCommandBuffer c, int a, long b, int d, int e, int f, long g) { return !polydium$skipDraw; }

    @WrapWithCondition(method = "draw(IIII)V", at = @At(value = "INVOKE", target = "Lorg/lwjgl/vulkan/VK12;vkCmdDraw(Lorg/lwjgl/vulkan/VkCommandBuffer;IIII)V"))
    private boolean polydium$draw(VkCommandBuffer c, int a, int b, int d, int e) { return !polydium$skipDraw; }

    @WrapWithCondition(method = "multiDraw(Ljava/nio/IntBuffer;III)V", at = @At(value = "INVOKE", target = "Lorg/lwjgl/vulkan/EXTMultiDraw;nvkCmdDrawMultiEXT(Lorg/lwjgl/vulkan/VkCommandBuffer;IJIII)V"))
    private boolean polydium$multiDraw(VkCommandBuffer c, int a, long b, int d, int e, int f) { return !polydium$skipDraw; }

    @WrapWithCondition(method = {"drawIndexedIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V", "drawIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V"},
        at = {@At(value = "INVOKE", target = "Lorg/lwjgl/vulkan/VK12;vkCmdDrawIndexedIndirect(Lorg/lwjgl/vulkan/VkCommandBuffer;JJII)V"),
              @At(value = "INVOKE", target = "Lorg/lwjgl/vulkan/VK12;vkCmdDrawIndirect(Lorg/lwjgl/vulkan/VkCommandBuffer;JJII)V")})
    private boolean polydium$drawIndirect(VkCommandBuffer c, long a, long b, int d, int e) { return !polydium$skipDraw; }
}
