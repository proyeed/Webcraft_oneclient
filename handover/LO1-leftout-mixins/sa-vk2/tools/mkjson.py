import json, base64, os, hashlib
d = r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk2"
names = {
 "MixinTransientHeapPlacement": (47, "Polydium: MixinTransientHeapPlacement names the 26.3 renderpearl Vulkan classes (C6 scoped relocation) and polydium$forgetFreedBlock takes freeVulkanBlock's own 26.3 parameter VulkanTransientMemory$VulkanAllocation instead of Object, so the @Inject fits 26.3 freeVulkanBlock(VulkanAllocation)"),
 "MixinVulkanBlitLayout": (54, "Polydium: MixinVulkanBlitLayout names the 26.3 renderpearl Vulkan classes (C6 scoped relocation) and polydium$generalForBlit takes 26.3 blitFromTexture's parameters (renderpearl.backend.api.CommandEncoderBackend, renderpearl.api.textures.GpuTextureView; 26.2: blaze3d.systems/textures)"),
 "MixinVulkanCheckpointsOff": (57, "Polydium: MixinVulkanCheckpointsOff names the 26.3 renderpearl Vulkan classes (C6 scoped relocation); 26.3 createDevice(GpuDebugOptions) enables checkpoints as optional FeatureSets: hideCheckpointExtensions wraps FeatureSet.isSupported(VkPhysicalDevice,Set) for AMD_BUFFER_MARKER/NV_DIAGNOSTIC_CHECKPOINT, requireSync2 modifies arg 5 of new VulkanDevice(VulkanInstance,VulkanPhysicalDevice,FeatureSet,VkDevice,long,CheckpointExtension)"),
 "MixinVulkanLegacyFeatures": (77, "Polydium: MixinVulkanLegacyFeatures names the 26.3 renderpearl Vulkan classes; 26.3 keeps the required list in VulkanFeatureSets.REQUIRED_FEATURESET: relaxRequired wraps VulkanFeatureSets.requiredFeatureSets() (createDevice(GpuDebugOptions), checkBackendAvailableWithLoadedLibrary) with a copy without dynamic_rendering/push_descriptor/synchronization2, enableWhenPresent wraps optionalFeatureSets() to offer them back as optional FeatureSets"),
 "MixinVulkanSampledAttachment": (87, "Polydium: MixinVulkanSampledAttachment names the 26.3 renderpearl Vulkan classes (C6 scoped relocation); 26.2 VulkanRenderPass.bindTexture(String,GpuTextureView,GpuSampler) is 26.3 setUniform(int,Object) with a TextureViewAndSampler, so checkSampledAttachment injects there and marks the view sampled"),
}
c6 = json.load(open(os.path.join(d, r"..\..\C6-polydium-scoped\ports\C6-polydium-relocated.json")))
for n, (idx, name) in names.items():
    o = open(os.path.join(d, "orig", n + ".class"), "rb").read()
    p = open(os.path.join(d, "ported", n + ".class"), "rb").read()
    assert base64.b64decode(c6[idx]["original"]) == o
    e = {"name": name, "original": base64.b64encode(o).decode(), "ported": base64.b64encode(p).decode(), "length": len(o),
         "supersedes": "handover/C6-polydium-scoped/ports/C6-polydium-relocated.json[%d]" % idx}
    out = os.path.join(d, "ports", "vk2-" + n + ".json")
    json.dump(e, open(out, "w"))
    print(out, len(o), len(p), hashlib.sha1(o).hexdigest()[:10])
