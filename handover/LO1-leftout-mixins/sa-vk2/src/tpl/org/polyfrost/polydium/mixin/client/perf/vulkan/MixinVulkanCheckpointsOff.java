package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.logging.LogUtils;
import com.mojang.renderpearl.backend.vulkan.VulkanBackend;
import com.mojang.renderpearl.backend.vulkan.VulkanFeatureSets;
import com.mojang.renderpearl.backend.vulkan.VulkanInstance;
import com.mojang.renderpearl.backend.vulkan.VulkanPhysicalDevice;
import com.mojang.renderpearl.backend.vulkan.checkpoints.CheckpointExtension;
import com.mojang.renderpearl.backend.vulkan.checkpoints.NoopCheckpointExtension;
import com.mojang.renderpearl.backend.vulkan.init.FeatureSet;
import java.util.Set;
import org.lwjgl.vulkan.VkDevice;
import org.lwjgl.vulkan.VkPhysicalDevice;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

// 26.2 picked checkpoint extensions with VulkanPhysicalDevice.hasDeviceExtension("VK_AMD_buffer_marker" /
// "VK_NV_device_diagnostic_checkpoints") inside createDevice(long, ShaderSource, GpuDebugOptions, Runnable).
// 26.3 createDevice(GpuDebugOptions) enables them as optional FeatureSets (VulkanFeatureSets.AMD_BUFFER_MARKER_FEATURESET,
// NV_DIAGNOSTIC_CHECKPOINT_FEATURESET) through FeatureSet.isSupported(VkPhysicalDevice, Set), then passes the merged
// FeatureSet (not a Set<String>) to new VulkanDevice(VulkanInstance, VulkanPhysicalDevice, FeatureSet, VkDevice, long, CheckpointExtension).
@Mixin(VulkanBackend.class)
public abstract class MixinVulkanCheckpointsOff {
    @Unique private static final boolean polydium$CHECKPOINTS = Boolean.getBoolean("polydium.vulkan.checkpoints");

    @WrapOperation(method = "createDevice(Lcom/mojang/renderpearl/api/device/GpuDebugOptions;)Lcom/mojang/renderpearl/api/device/GpuDevice;",
            at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/init/FeatureSet;isSupported(Lorg/lwjgl/vulkan/VkPhysicalDevice;Ljava/util/Set;)Z"))
    private boolean polydium$hideCheckpointExtensions(FeatureSet featureSet, VkPhysicalDevice physicalDevice, Set<String> extensions, Operation<Boolean> original) {
        if (!polydium$CHECKPOINTS && (featureSet == VulkanFeatureSets.AMD_BUFFER_MARKER_FEATURESET || featureSet == VulkanFeatureSets.NV_DIAGNOSTIC_CHECKPOINT_FEATURESET)) {
            return false;
        }
        return original.call(featureSet, physicalDevice, extensions);
    }

    @ModifyArg(method = "createDevice(Lcom/mojang/renderpearl/api/device/GpuDebugOptions;)Lcom/mojang/renderpearl/api/device/GpuDevice;",
            at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanDevice;<init>(Lcom/mojang/renderpearl/backend/vulkan/VulkanInstance;Lcom/mojang/renderpearl/backend/vulkan/VulkanPhysicalDevice;Lcom/mojang/renderpearl/backend/vulkan/init/FeatureSet;Lorg/lwjgl/vulkan/VkDevice;JLcom/mojang/renderpearl/backend/vulkan/checkpoints/CheckpointExtension;)V"),
            index = 5)
    private CheckpointExtension polydium$requireSync2(VulkanInstance instance, VulkanPhysicalDevice physicalDevice, FeatureSet enabled, VkDevice device, long vma, CheckpointExtension checkpoints) {
        if (checkpoints != NoopCheckpointExtension.INSTANCE && !enabled.extensions().contains("VK_KHR_synchronization2")) {
            LogUtils.getLogger().warn("Vulkan checkpoints need synchronization2, disabling them");
            return NoopCheckpointExtension.INSTANCE;
        }
        return checkpoints;
    }
}
