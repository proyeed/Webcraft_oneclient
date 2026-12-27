import zipfile,os
z=zipfile.ZipFile(r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\26.2\minecraft-26.2-client.jar')
for x in z.namelist():
  if x.startswith('com/mojang/blaze3d/vulkan/') and x.count('/')==4 and x.endswith('.class'):
    open(os.path.join(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\v262',x.split('/')[-1]),'wb').write(z.read(x))
