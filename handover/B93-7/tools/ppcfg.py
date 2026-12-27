import zipfile, sys
z = zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar')
s = z.read('mixins.polyplus.json').decode()
print(s[:600])
for l in s.splitlines():
    if 'Title' in l or 'MixinMinecraft' in l or 'plugin' in l:
        print('LINE', l.strip())
