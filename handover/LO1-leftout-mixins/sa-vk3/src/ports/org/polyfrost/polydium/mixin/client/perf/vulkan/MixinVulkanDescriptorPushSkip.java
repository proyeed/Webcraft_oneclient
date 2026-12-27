package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPass;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPipeline;
import it.unimi.dsi.fastutil.objects.ReferenceArrayList;
import it.unimi.dsi.fastutil.objects.ReferenceList;
import java.util.Arrays;
import java.util.Objects;
import org.lwjgl.vulkan.VkCommandBuffer;
import org.polyfrost.polydium.client.perf.VulkanDynamicState;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

/** 26.3 port (sa-vk3). 26.2 kept descriptors in name-keyed HashMaps (uniforms, textures); Polydium mirrored every
 *  HashMap.put / HashMap.remove into slot arrays (polydium$mirrorSlot / polydium$clearSlot) and the skip check compared
 *  that mirror with the last pushed set. 26.3 keeps the slot state in ReferenceList<Object> uniforms: setUniform(int,Object)
 *  stores an entry with uniforms.set(index,value) and setPipeline(BackendRenderPipeline) resets all entries with
 *  uniforms.clear() before uniforms.size(n). So the mirror is updated on those two 26.3 stores, per slot index, and the
 *  skip check reads the mirror (first n slots) through the jar's VulkanDynamicState.changesDescriptors(long,long,ReferenceList). */
@Mixin(VulkanRenderPass.class)
public abstract class MixinVulkanDescriptorPushSkip {
    @Shadow protected VulkanRenderPipeline pipeline;
    @Shadow private boolean anyDescriptorDirty;
    @Shadow @Final private VkCommandBuffer commandBuffer;
    @Shadow @Final protected ReferenceList<Object> uniforms;

    /** Polydium's slot mirror: index = 26.3 binding slot (26.2: VulkanDynamicState.slot(name)). */
    @Unique private Object[] polydium$uniformSlots = VulkanDynamicState.NO_SLOTS;

    @WrapOperation(method = "setUniform(ILjava/lang/Object;)V",
        at = @At(value = "INVOKE", target = "Lit/unimi/dsi/fastutil/objects/ReferenceList;set(ILjava/lang/Object;)Ljava/lang/Object;"))
    private Object polydium$mirrorSlot(ReferenceList<Object> list, int index, Object value, Operation<Object> original) {
        Object previous = original.call(list, index, value);
        if (!Objects.equals(value, previous)) {
            Object[] slots = polydium$uniformSlots;
            if (index >= slots.length) {
                if (value == null) return previous;
                slots = Arrays.copyOf(slots, Math.max(index + 1, list.size()) + 8);
                polydium$uniformSlots = slots;
            }
            slots[index] = value;
        }
        return previous;
    }

    @WrapOperation(method = "setPipeline(Lcom/mojang/renderpearl/backend/api/BackendRenderPipeline;)V",
        at = @At(value = "INVOKE", target = "Lit/unimi/dsi/fastutil/objects/ReferenceList;clear()V"))
    private void polydium$clearSlot(ReferenceList<Object> list, Operation<Void> original) {
        original.call(list);
        Arrays.fill(polydium$uniformSlots, null);
    }

    @WrapWithCondition(method = {"drawIndexed(IIIII)V", "multiDrawIndexed(Ljava/nio/IntBuffer;III)V", "drawIndexedIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V", "draw(IIII)V", "multiDraw(Ljava/nio/IntBuffer;III)V", "drawIndirect(Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;I)V"},
        at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanRenderPass;pushDescriptors()V"))
    private boolean polydium$pushChangedDescriptors(VulkanRenderPass self) {
        if (!anyDescriptorDirty) return false;
        VulkanRenderPipeline p = pipeline;
        if (p != null) {
            int count = uniforms.size(); // = pipeline.uniforms().size(), set by setPipeline
            Object[] slots = polydium$uniformSlots;
            if (slots.length < count) { slots = Arrays.copyOf(slots, count); polydium$uniformSlots = slots; }
            if (VulkanDynamicState.changesDescriptors(commandBuffer.address(), p.pipelineLayout(), ReferenceArrayList.wrap(slots, count))) return true;
            anyDescriptorDirty = false;
            return false;
        }
        VulkanDynamicState.forgetDescriptors();
        return true;
    }
}
