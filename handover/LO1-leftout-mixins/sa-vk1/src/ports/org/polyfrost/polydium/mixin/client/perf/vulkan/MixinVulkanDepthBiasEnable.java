package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.sugar.Local;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.backend.api.BackendRenderPipeline;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPipeline;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** 26.3 port: 26.2 compile(...) took the RenderPipeline as an argument; 26.3's static
 *  compile(VulkanDevice, BackendRenderPipeline.CreateInfo) carries the depth state as CreateInfo.depthStencilState()
 *  (the depthBiasEnable call sits inside 26.3's own null check of that value). */
@Mixin(VulkanRenderPipeline.class)
public abstract class MixinVulkanDepthBiasEnable {
    @ModifyArg(method = "compile", at = @At(value = "INVOKE",
        target = "Lorg/lwjgl/vulkan/VkPipelineRasterizationStateCreateInfo;depthBiasEnable(Z)Lorg/lwjgl/vulkan/VkPipelineRasterizationStateCreateInfo;"))
    private static boolean polydium$enableForEitherFactor(boolean enable, @Local(argsOnly = true) BackendRenderPipeline.CreateInfo info) {
        DepthStencilState state = info.depthStencilState();
        return state.depthBiasConstant() != 0.0F || state.depthBiasScaleFactor() != 0.0F;
    }
}
