package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.renderpearl.backend.api.BackendRenderPipeline;
import com.mojang.renderpearl.backend.vulkan.VulkanDevice;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPipeline;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** 26.3 port (sa-vk3). 26.2 VulkanDevice owned Map pipelineCache; clearPipelineCache() ran
 *  pipelineCache.values().forEach(VulkanRenderPipeline::destroy), Polydium wrapped that forEach so every cached pipeline
 *  went to commandEncoder.queueForDestroy instead (polydium$deferPipelineDestroy), and called clearPipelineCache() in
 *  close() before commandEncoder.destroy() drains the destroy queue.
 *  26.3 VulkanDevice has no cache: compilePipeline(CreateInfo) calls VulkanRenderPipeline.compile(this, info), and the
 *  deferred destroy is VulkanRenderPipeline.close() = "if (closed) return; closed = true;
 *  device.createCommandEncoder().queueForDestroy(this)" (createCommandEncoder() returns this.commandEncoder).
 *  polydium$deferPipelineDestroy now wraps that 26.3 compile call and records each pipeline the device compiles (the 26.3
 *  form of the 26.2 cache), and clearPipelineCache() sends every still-open one through VulkanRenderPipeline.close(), i.e.
 *  into commandEncoder.queueForDestroy, before commandEncoder.destroy() drains the queue. The closed flag makes close()
 *  queue a pipeline at most once, so a pipeline its owner already closed is not queued again. */
@Mixin(VulkanDevice.class)
public abstract class MixinVulkanDeferPipelineDestroy {
    @Unique private final Set<VulkanRenderPipeline> polydium$pipelineCache = ConcurrentHashMap.newKeySet();

    @WrapOperation(method = "compilePipeline(Lcom/mojang/renderpearl/backend/api/BackendRenderPipeline$CreateInfo;)Lcom/mojang/renderpearl/backend/api/BackendRenderPipeline$Pending;",
        at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanRenderPipeline;compile(Lcom/mojang/renderpearl/backend/vulkan/VulkanDevice;Lcom/mojang/renderpearl/backend/api/BackendRenderPipeline$CreateInfo;)Lcom/mojang/renderpearl/backend/vulkan/VulkanRenderPipeline;"))
    private VulkanRenderPipeline polydium$deferPipelineDestroy(VulkanDevice device, BackendRenderPipeline.CreateInfo info, Operation<VulkanRenderPipeline> original) {
        VulkanRenderPipeline pipeline = original.call(device, info);
        polydium$pipelineCache.removeIf(BackendRenderPipeline::isClosed); // owners closed them: already queued by 26.3
        polydium$pipelineCache.add(pipeline);
        return pipeline;
    }

    @Unique
    private void clearPipelineCache() {
        for (VulkanRenderPipeline pipeline : polydium$pipelineCache) {
            pipeline.close(); // 26.3 deferred destroy: commandEncoder.queueForDestroy(pipeline), once per pipeline
        }
        polydium$pipelineCache.clear();
    }

    @Inject(method = "close", at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanCommandEncoder;destroy()V"))
    private void polydium$clearPipelinesBeforeEncoderDestroy(CallbackInfo ci) {
        clearPipelineCache();
    }
}
