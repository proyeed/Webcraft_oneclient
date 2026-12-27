import zipfile, json, base64, hashlib, sys, os
d=r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk2"
h=r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover"
names=["MixinTransientHeapPlacement","MixinVulkanBlitLayout","MixinVulkanCheckpointsOff","MixinVulkanDeferPipelineDestroy","MixinVulkanLegacyFeatures","MixinVulkanSampledAttachment"]
z=zipfile.ZipFile(r"C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar")
orig={}
for n in names:
    b=z.read("org/polyfrost/polydium/mixin/client/perf/vulkan/%s.class"%n); orig[n]=b
    open(os.path.join(d,"orig",n+".class"),"wb").write(b)
for f in ["C6-polydium-relocated.json","C6-C-entries.json","C6-D-entries-scoped.json"]:
    data=json.load(open(os.path.join(h,"C6-polydium-scoped","ports",f)))
    if isinstance(data,dict): data=[data]
    for i,e in enumerate(data):
        o=base64.b64decode(e["original"])
        for n,b in orig.items():
            if o==b:
                print(f,i,n,e["name"][:150])
                open(os.path.join(d,"reloc",n+".class"),"wb").write(base64.b64decode(e["ported"]))
