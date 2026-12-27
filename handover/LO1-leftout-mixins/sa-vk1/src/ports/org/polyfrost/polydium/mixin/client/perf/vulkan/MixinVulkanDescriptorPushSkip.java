package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPass;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPipeline;
import it.unimi.dsi.fastutil.objects.ReferenceList;
import org.lwjgl.vulkan.VkCommandBuffer;
import org.polyfrost.polydium.client.perf.VulkanDynamicState;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/** 26.3 port: 26.2 kept descriptors in name-keyed HashMaps (uniforms, textures), so Polydium mirrored every
 *  put/remove into slot arrays (polydium$mirrorSlot / polydium$clearSlot) and compared those against the last pushed set
 *  through VulkanBindGroupLayout slot numbers. 26.3 VulkanRenderPass.setUniform(int,Object) already stores every
 *  descriptor by binding slot in ReferenceList<Object> uniforms (sized by setPipeline), so the comparison reads that list
 *  directly through the jar's own VulkanDynamicState.changesDescriptors(long,long,ReferenceList) overload. */
@Mixin(VulkanRenderPass.class)
public abstract class MixinVulkanDescriptorPushSkip {
    @Shadow protected VulkanRenderPipeline pipeline;
    @Shadow private boolean anyDescriptorDirty;
    @Shadow @Final private VkCommandBuffer commandBuffer;
    @Shadow @Final protected ReferenceList<Object> uniforms;

    @WrapWithCondition(method = {"drawIndexed(IIIII)V", "multiDrawIndexed(Ljava/nio/IntBuffer;III)V", "drawIndexedIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V", "draw(IIII)V", "multiDraw(Ljava/nio/IntBuffer;III)V", "drawIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V"},
        at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanRenderPass;pushDescriptors()V"))
    private boolean polydium$pushChangedDescriptors(VulkanRenderPass self) {
        if (!anyDescriptorDirty) return false;
        VulkanRenderPipeline p = pipeline;
        if (p != null) {
            if (VulkanDynamicState.changesDescriptors(commandBuffer.address(), p.pipelineLayout(), uniforms)) return true;
            anyDescriptorDirty = false;
            return false;
        }
        VulkanDynamicState.forgetDescriptors();
        return true;
    }
}
