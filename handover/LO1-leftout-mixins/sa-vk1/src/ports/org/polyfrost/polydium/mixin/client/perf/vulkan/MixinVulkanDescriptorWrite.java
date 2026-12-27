package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.mojang.renderpearl.api.buffers.GpuBufferSlice;
import com.mojang.renderpearl.api.pipeline.BindGroupLayout;
import com.mojang.renderpearl.api.pipeline.UniformType;
import com.mojang.renderpearl.backend.vulkan.VulkanCommandEncoder;
import com.mojang.renderpearl.backend.vulkan.VulkanConst;
import com.mojang.renderpearl.backend.vulkan.VulkanDevice;
import com.mojang.renderpearl.backend.vulkan.VulkanGpuSampler;
import com.mojang.renderpearl.backend.vulkan.VulkanGpuTextureView;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPass;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPipeline;
import com.mojang.renderpearl.util.TextureViewAndSampler;
import it.unimi.dsi.fastutil.objects.ReferenceList;
import java.util.List;
import net.minecraft.SharedConstants;
import org.lwjgl.system.MemoryStack;
import org.lwjgl.vulkan.VkCommandBuffer;
import org.objectweb.asm.Opcodes;
import org.polyfrost.polydium.client.perf.VulkanDescriptorWrites;
import org.polyfrost.polydium.client.perf.VulkanLegacyRendering;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/** 26.3 port: 26.2 read descriptors from HashMap uniforms/textures by VulkanBindGroupLayout.Entry name; 26.3 keeps them
 *  by binding slot in ReferenceList<Object> uniforms, described by VulkanRenderPipeline.uniforms()
 *  (UNIFORM_BUFFER / COMBINED_IMAGE_SAMPLER / TEXEL_BUFFER, texel format from UniformDescription.gpuFormat()).
 *  26.2 VulkanRenderPass.VALIDATION was SharedConstants.IS_RUNNING_IN_IDE; 26.3 dropped the field, so the flag is read
 *  at its source. */
@Mixin(VulkanRenderPass.class)
public abstract class MixinVulkanDescriptorWrite {
    @Shadow @Final private VulkanDevice device;
    @Shadow @Final private VulkanCommandEncoder encoder;
    @Shadow @Final private VkCommandBuffer commandBuffer;
    @Shadow protected VulkanRenderPipeline pipeline;
    @Shadow private boolean anyDescriptorDirty;
    @Shadow @Final protected ReferenceList<Object> uniforms;

    @ModifyExpressionValue(method = "pushDescriptors",
        at = @At(value = "FIELD", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanRenderPass;anyDescriptorDirty:Z", opcode = Opcodes.GETFIELD, ordinal = 0))
    private boolean polydium$writeDescriptors(boolean dirty) {
        return dirty && !(pipeline != null && ((VulkanLegacyRendering.Device) (Object) device).polydium$pushDescriptors() && polydium$write());
    }

    @Unique
    private boolean polydium$write() {
        VulkanRenderPipeline p = pipeline;
        if (SharedConstants.IS_RUNNING_IN_IDE) return false;
        List<BindGroupLayout.UniformDescription> entries = p.uniforms();
        int count = entries.size();
        try (MemoryStack stack = MemoryStack.stackPush()) {
            long writes = VulkanDescriptorWrites.writes(stack, count);
            for (int i = 0; i < count; i++) {
                BindGroupLayout.UniformDescription entry = entries.get(i);
                UniformType type = entry.type();
                Object value = uniforms.get(i);
                if (value == null) return false;
                long write = VulkanDescriptorWrites.write(writes, i);
                if (type == UniformType.UNIFORM_BUFFER) {
                    VulkanDescriptorWrites.uniformBuffer(stack, write, (GpuBufferSlice) value);
                } else if (type == UniformType.COMBINED_IMAGE_SAMPLER) {
                    TextureViewAndSampler texture = (TextureViewAndSampler) value;
                    VulkanDescriptorWrites.imageSampler(stack, write, ((VulkanGpuSampler) texture.sampler()).vkSampler(),
                        ((VulkanGpuTextureView) texture.view()).vkImageView());
                } else if (type == UniformType.TEXEL_BUFFER) {
                    VulkanDescriptorWrites.texelBuffer(stack, write, (GpuBufferSlice) value, VulkanConst.toVk(entry.gpuFormat()), device, encoder);
                }
            }
            VulkanDescriptorWrites.push(commandBuffer, p.pipelineLayout(), count, writes);
        }
        anyDescriptorDirty = false;
        return true;
    }
}
