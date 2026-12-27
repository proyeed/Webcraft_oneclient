package org.polyfrost.polydium.mixin.client.perf.vulkan;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.mojang.renderpearl.backend.vulkan.VulkanBackend;
import com.mojang.renderpearl.backend.vulkan.VulkanFeatureSets;
import com.mojang.renderpearl.backend.vulkan.init.FeatureSet;
import com.mojang.renderpearl.backend.vulkan.init.VulkanFeature;
import java.util.HashSet;
import java.util.Set;
import org.polyfrost.polydium.client.perf.VulkanLegacyRendering;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;

// 26.2: VulkanBackend.REQUIRED_DEVICE_EXTENSIONS / REQUIRED_DEVICE_FEATURES (relaxed at <clinit> TAIL) and
// createDevice(Collection, VulkanPhysicalDevice, Set) (wrapped to add the three back when present).
// 26.3: the required list is VulkanFeatureSets.REQUIRED_FEATURESET (a final FeatureSet of another class), handed out by
// VulkanFeatureSets.requiredFeatureSets() to createDevice(GpuDebugOptions) and checkBackendAvailableWithLoadedLibrary();
// "enable when present" is 26.3's own optional-FeatureSet loop over VulkanFeatureSets.optionalFeatureSets().
@Mixin(VulkanBackend.class)
public abstract class MixinVulkanLegacyFeatures {
    @Unique private static VulkanFeature polydium$dynamicRenderingFeature;
    @Unique private static VulkanFeature polydium$sync2Feature;
    @Unique private static FeatureSet polydium$relaxedRequired;

    @Unique
    private static FeatureSet polydium$relaxed() {
        if (polydium$relaxedRequired == null) {
            FeatureSet required = VulkanFeatureSets.REQUIRED_FEATURESET;
            Set<String> extensions = new HashSet<>(required.extensions());
            extensions.remove("VK_KHR_dynamic_rendering");
            extensions.remove("VK_KHR_push_descriptor");
            extensions.remove("VK_KHR_synchronization2");
            Set<VulkanFeature> features = new HashSet<>();
            for (VulkanFeature feature : required.features()) {
                if (feature.name().equals("dynamicRendering")) polydium$dynamicRenderingFeature = feature;
                else if (feature.name().equals("synchronization2")) polydium$sync2Feature = feature;
                else features.add(feature);
            }
            polydium$relaxedRequired = new FeatureSet(required.name(), Set.copyOf(extensions), Set.copyOf(features), required.condition());
        }
        return polydium$relaxedRequired;
    }

    @WrapOperation(method = {"createDevice(Lcom/mojang/renderpearl/api/device/GpuDebugOptions;)Lcom/mojang/renderpearl/api/device/GpuDevice;", "checkBackendAvailableWithLoadedLibrary"},
            at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanFeatureSets;requiredFeatureSets()Ljava/util/Set;"))
    private Set<FeatureSet> polydium$relaxRequired(Operation<Set<FeatureSet>> original) {
        Set<FeatureSet> sets = new HashSet<>(original.call());
        if (sets.remove(VulkanFeatureSets.REQUIRED_FEATURESET)) sets.add(polydium$relaxed());
        return sets;
    }

    @WrapOperation(method = "createDevice(Lcom/mojang/renderpearl/api/device/GpuDebugOptions;)Lcom/mojang/renderpearl/api/device/GpuDevice;",
            at = @At(value = "INVOKE", target = "Lcom/mojang/renderpearl/backend/vulkan/VulkanFeatureSets;optionalFeatureSets()Ljava/util/Set;"))
    private Set<FeatureSet> polydium$enableWhenPresent(Operation<Set<FeatureSet>> original) {
        Set<FeatureSet> sets = new HashSet<>(original.call());
        if (!VulkanLegacyRendering.FORCE) {
            polydium$relaxed();
            sets.add(new FeatureSet("polydium:dynamic_rendering", Set.of("VK_KHR_dynamic_rendering"),
                    polydium$dynamicRenderingFeature == null ? Set.of() : Set.of(polydium$dynamicRenderingFeature)));
            sets.add(new FeatureSet("polydium:push_descriptor", Set.of("VK_KHR_push_descriptor"), Set.of()));
            sets.add(new FeatureSet("polydium:synchronization2", Set.of("VK_KHR_synchronization2"),
                    polydium$sync2Feature == null ? Set.of() : Set.of(polydium$sync2Feature)));
        }
        return sets;
    }
}
