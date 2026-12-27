package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.mojang.renderpearl.backend.vulkan.VulkanCommandEncoder;
import com.mojang.renderpearl.backend.vulkan.VulkanRenderPass;
import com.mojang.renderpearl.util.TextureViewAndSampler;
import org.polyfrost.polydium.client.perf.VulkanDeferral;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

// 26.2 VulkanRenderPass.bindTexture(String, GpuTextureView, GpuSampler) is gone in 26.3; textures are bound through
// setUniform(int, Object) with a com.mojang.renderpearl.util.TextureViewAndSampler value (read back in pushDescriptors).
@Mixin(VulkanRenderPass.class)
public abstract class MixinVulkanSampledAttachment {
    @Shadow @Final private VulkanCommandEncoder encoder;

    @Inject(method = "setUniform(ILjava/lang/Object;)V", at = @At("HEAD"))
    private void polydium$checkSampledAttachment(int index, Object value, CallbackInfo ci) {
        if (value instanceof TextureViewAndSampler tvs && tvs.view() != null && this.encoder instanceof VulkanDeferral.Host host) {
            host.polydium$sampled(tvs.view());
        }
    }
}
